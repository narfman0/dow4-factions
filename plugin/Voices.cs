using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using HarmonyLib;
using KingArt.Audio;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Pack voices: unit shouts of a pack's slots play the pack's own speech files instead of the donor's lines.
    /// The game keeps deciding when a unit shouts (cooldowns, interruptions, range): ShoutDirector.GetNewShoutState
    /// tells us entity + shout id of each new shout state, and PlayEntityShout for a pack entity plays our clip with
    /// AudioManager.PlayAudioClip through the shout collection's own audio-source prefab (game mixer, volume, position).
    ///
    /// Per pack: audio/index.json { "speech": { voice: { event: [file.ogg, ...] } } } with the files beside it, and
    /// voices.json { "ids": { "part of a unit id": [voice, ...] }, "default": [voice], "advisor": [voice],
    /// "buildings": { "voice": name, "events": [event, ...] } }. Events are named as in the list in EventFor.
    /// An empty list ("_servitor": []) makes those units silent: neither a pack line nor the donor's.
    /// A voice name is whatever index.json calls the set; another race's set is written "race/set" there and here.
    /// audio/override/ (index.json, its files, and a voices.json of its own if there is one) stands in for all of the pack's
    /// voices: made locally from a game the player owns (tools/pack_dow2_voices.py), never part of a release.
    /// Files are Ogg Vorbis or WAV (16 bit PCM). An advisor that speaks words has "advisorExact": true: its events are the
    /// game's own notification ids ("notify_base_attacked"; "notify_killed_building" also answers for every longer id that
    /// goes on with "_"), and a notification it has no line for stays silent instead of getting a line that says something else.
    /// Files are decoded per voice on first use with NVorbis on a worker thread (Unity's own OGG loading crashed
    /// the game natively under Proton).
    /// </summary>
    internal static class Voices
    {
        struct Pending
        {
            public int Entity;
            public string Shout;
            public UnityEngine.AddressableAssets.AssetReferenceGameObject Prefab;
        }

        sealed class Set
        {
            public Pack Pack;
            public string Dir;
            public readonly Dictionary<string, Dictionary<string, List<string>>> Speech = new Dictionary<string, Dictionary<string, List<string>>>(StringComparer.Ordinal);
            public readonly List<(string part, string[] voices)> ByIdPart = new List<(string, string[])>();
            public string[] Default, Advisor, Buildings, BuildingEvents;
            public readonly Dictionary<string, AudioClip> Clips = new Dictionary<string, AudioClip>(StringComparer.Ordinal);
            public readonly HashSet<string> Requested = new HashSet<string>(StringComparer.Ordinal);
            public readonly Dictionary<string, string[]> VoiceById = new Dictionary<string, string[]>(StringComparer.Ordinal);
            public readonly Dictionary<string, int> Last = new Dictionary<string, int>(StringComparer.Ordinal);
            public int Lines;
            public bool AdvisorExact, Warmed;
            public readonly HashSet<string> Queued = new HashSet<string>(StringComparer.Ordinal);
        }

        static readonly Dictionary<string, Set> Sets = new Dictionary<string, Set>(StringComparer.Ordinal);
        static readonly Dictionary<int, Pending> States = new Dictionary<int, Pending>();
        static readonly Queue<(Set set, string rel)> Queue = new Queue<(Set, string)>();
        static readonly HashSet<string> SeenShouts = new HashSet<string>(StringComparer.Ordinal);
        static readonly System.Random Rng = new System.Random();
        internal static int Played, Silent, Failed, Loaded;
        internal static bool On = true;
        // counters for a test run's summary: lines played per "pack/voice set", and shouts that got no line per
        // "pack|shout|voice/event|reason"
        static readonly Dictionary<string, int> PlayedBy = new Dictionary<string, int>(StringComparer.Ordinal);
        static readonly Dictionary<string, int> NoClip = new Dictionary<string, int>(StringComparer.Ordinal);
        static int _reported = -1;

        static void Count(Dictionary<string, int> d, string key)
        {
            d.TryGetValue(key, out var n);
            d[key] = n + 1;
        }

        /// <summary>
        /// Census: one "voices &lt;pack&gt;: lines played ..." line per pack whenever the counters have moved: lines
        /// played per voice set, and the shouts that got no line with the reason (the voice set has no such
        /// event, its lines were still being decoded, the unit is silent by voices.json, no rule fits).
        /// </summary>
        internal static void Report()
        {
            int total = Played + Silent;
            if (total == _reported) return;
            _reported = total;
            foreach (var set in Sets.Values)
            {
                var id = set.Pack.Id;
                var played = new List<string>();
                int n = 0, m = 0;
                foreach (var kv in PlayedBy)
                {
                    if (!kv.Key.StartsWith(id + "/", StringComparison.Ordinal)) continue;
                    played.Add($"{kv.Key.Substring(id.Length + 1)} x{kv.Value}");
                    n += kv.Value;
                }

                var none = new List<string>();
                foreach (var kv in NoClip)
                {
                    if (!kv.Key.StartsWith(id + "|", StringComparison.Ordinal)) continue;
                    var a = kv.Key.Split('|');
                    none.Add($"'{a[1]}' -> {a[2]} ({a[3]}) x{kv.Value}");
                    m += kv.Value;
                }

                if (n + m == 0) continue;
                played.Sort(StringComparer.Ordinal);
                none.Sort(StringComparer.Ordinal);
                Plugin.Note($"voices {id}: lines played {n} [{string.Join(", ", played)}]; shouts without a line {m} [{string.Join("; ", none)}]");
            }
        }
        const int PerEvent = 6; // lines kept per voice and event: the clips are decompressed PCM

        public static void Load(Pack p)
        {
            var dir = Path.Combine(p.Dir, "audio");
            var rules = Path.Combine(p.Dir, "voices.json");
            var own = Path.Combine(dir, "override");
            if (File.Exists(Path.Combine(own, "index.json")))
            {
                dir = own;
                if (File.Exists(Path.Combine(own, "voices.json"))) rules = Path.Combine(own, "voices.json");
            }

            var index = Path.Combine(dir, "index.json");
            if (!File.Exists(index)) return;
            var opts = new JsonDocumentOptions { AllowTrailingCommas = true, CommentHandling = JsonCommentHandling.Skip };
            try
            {
                var set = new Set { Pack = p, Dir = dir };
                using (var doc = JsonDocument.Parse(File.ReadAllText(index), opts))
                {
                    if (!doc.RootElement.TryGetProperty("speech", out var sp)) return;
                    foreach (var u in sp.EnumerateObject())
                    {
                        var evs = new Dictionary<string, List<string>>(StringComparer.Ordinal);
                        foreach (var e in u.Value.EnumerateObject())
                        {
                            var l = new List<string>();
                            foreach (var f in e.Value.EnumerateArray()) l.Add(f.GetString());
                            evs[e.Name] = l;
                            set.Lines += l.Count;
                        }

                        set.Speech[u.Name] = evs;
                    }
                }

                if (File.Exists(rules))
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(rules), opts);
                    var r = doc.RootElement;
                    if (r.TryGetProperty("ids", out var ids))
                        foreach (var e in ids.EnumerateObject()) set.ByIdPart.Add((e.Name.ToLowerInvariant(), Arr(e.Value)));
                    set.ByIdPart.Sort((a, b) => b.part.Length.CompareTo(a.part.Length));
                    if (r.TryGetProperty("default", out var d)) set.Default = Arr(d);
                    if (r.TryGetProperty("advisor", out var a)) set.Advisor = Arr(a);
                    set.AdvisorExact = r.TryGetProperty("advisorExact", out var ax) && ax.ValueKind == JsonValueKind.True;
                    if (r.TryGetProperty("buildings", out var b))
                    {
                        if (b.TryGetProperty("voice", out var bv)) set.Buildings = bv.ValueKind == JsonValueKind.String && bv.GetString().Length > 0 ? new[] { bv.GetString() } : Arr(bv);
                        if (b.TryGetProperty("events", out var be)) set.BuildingEvents = Arr(be);
                    }
                }

                Sets[p.Id] = set;
                Plugin.Note($"voices {p.Id}: {set.Speech.Count} voice sets, {set.Lines} lines, {set.ByIdPart.Count} unit rules{(dir == own ? ", from audio/override" : "")}");
            }
            catch (Exception e)
            {
                Plugin.Note($"voices {p.Id}: not loaded: {e.Message}");
            }
        }

        /// <summary>A voice list: one name, a list of names, or nothing (null or []: silent).</summary>
        static string[] Arr(JsonElement v)
        {
            if (v.ValueKind == JsonValueKind.String) return new[] { v.GetString() };
            var l = new List<string>();
            if (v.ValueKind != JsonValueKind.Array) return l.ToArray();
            foreach (var x in v.EnumerateArray())
                if (x.ValueKind == JsonValueKind.String) l.Add(x.GetString());
            return l.ToArray();
        }

        public static void Install(Harmony h)
        {
            if (Sets.Count == 0 || !On) return;
            try
            {
                var d = typeof(ShoutDirector);
                h.Patch(AccessTools.Method(d, "GetNewShoutState"), postfix: new HarmonyMethod(typeof(Voices), nameof(NewState)));
                h.Patch(AccessTools.Method(d, "PlayEntityShout"), prefix: new HarmonyMethod(typeof(Voices), nameof(PlayPre)));
                h.Patch(AccessTools.Method(d, "PlayNotificationShout"), prefix: new HarmonyMethod(typeof(Voices), nameof(NotePlay)));
                Plugin.Note("voices: hooked ShoutDirector");
            }
            catch (Exception e)
            {
                Plugin.Note("voices: hook failed: " + e.Message);
            }
        }

        public static void Reset()
        {
            States.Clear();
            foreach (var s in Sets.Values) s.VoiceById.Clear();
        }

        public static void NewState(ShoutDatabase.Result __0, ShoutAudioStateId __result)
        {
            try
            {
                if (__0 == null || (int)__result < 0 || !Packs.AnySlots) return;
                States[(int)__result] = new Pending { Entity = __0.EntityId, Shout = __0.ShoutId, Prefab = __0.ShoutItem?.AudioCollection?.AudioSourcePrefab };
                if (States.Count > 512) States.Clear();
            }
            catch
            {
            }
        }

        /// <summary>PlayEntityShout prefix: entities of a pack with voices play the pack's line (or stay silent while it
        /// loads) and skip the donor's collection. A state without an audio handle counts as stopped, so the director
        /// cleans it up.</summary>
        public static bool PlayPre(ShoutDirector __instance, ShoutAudioStateId __0, Vector3 __1)
        {
            try
            {
                if (!States.TryGetValue((int)__0, out var st)) return true;
                States.Remove((int)__0);
                var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
                var pack = Packs.ForSlot((int)es.GetBattleSlotId(st.Entity));
                if (pack == null || !Sets.TryGetValue(pack.Id, out var set)) return true;
                var id = es.GetEntityIdentifier(st.Entity);
                var voices = VoicesFor(set, id);
                if (SeenShouts.Count < 120 && SeenShouts.Add(pack.Id + "|" + (st.Shout ?? "?")))
                    Plugin.Note($"voices {pack.Id}: shout '{st.Shout}' from {id} -> {(voices == null ? "-" : voices.Length == 0 ? "(silent)" : voices[0])}/{EventFor(st.Shout)[0]}");
                // "game": a unit with a voice of its own in the game (Native.cs) speaks its own lines
                if (voices != null && voices.Length == 1 && voices[0] == "game") return true;
                // an empty voice list is a unit that says nothing: no pack line and no donor line either
                string voice = null, why = null;
                var clip = voices == null || voices.Length == 0 ? null : Pick(set, voices, st.Shout, out voice, out why);
                if (clip != null && st.Prefab != null)
                {
                    __instance._audioManager.PlayAudioClip(clip, st.Prefab, new Il2CppSystem.Nullable<Vector3>(__1), "pack_voice", 0f);
                    Played++;
                    Count(PlayedBy, pack.Id + "/" + voice);
                }
                else
                {
                    Silent++;
                    var reason = voices == null ? "no voice rule fits and no default" : voices.Length == 0 ? "silent by voices.json"
                        : clip != null ? "the shout has no audio source" : why;
                    if (NoClip.Count < 400)
                        Count(NoClip, $"{pack.Id}|{st.Shout ?? "?"}|{(voices != null && voices.Length > 0 ? voices[0] : "-")}/{(ReferenceEquals(voices, set.Buildings) ? "building" : EventFor(st.Shout)[0])}|{reason}");
                }

                return false;
            }
            catch (Exception e)
            {
                if (Failed++ < 5) Plugin.Note("voices: " + e.Message);
                return true;
            }
        }

        /// <summary>Advisor notifications (the donor's narrator) for a local player on a pack with an advisor voice.</summary>
        public static bool NotePlay(ShoutDirector __instance, ShoutAudioStateId __0)
        {
            try
            {
                if (!States.TryGetValue((int)__0, out var st)) return true;
                States.Remove((int)__0);
                var pack = Packs.Local;
                if (pack == null || !Sets.TryGetValue(pack.Id, out var set) || set.Advisor == null) return true;
                var sid = (st.Shout ?? "").ToLowerInvariant();
                string[] ev = set.AdvisorExact ? new[] { AdvisorEvent(set, sid) }
                    : sid.Contains("attack") ? new[] { "under_fire", "damage", "attack" }
                    : sid.Contains("stratagem") || sid.Contains("ability") ? new[] { "ability", "attack" }
                    : sid.Contains("complete") || sid.Contains("research") || sid.Contains("upgrade") || sid.Contains("ready") ? new[] { "unit_complete", "selection" }
                    : sid.Contains("lost") || sid.Contains("destroy") || sid.Contains("dead") ? new[] { "die", "damage" }
                    : new[] { "selection" };
                AudioClip clip = null;
                string voice = null;
                bool found = false;
                foreach (var e in ev)
                {
                    foreach (var v in set.Advisor)
                    {
                        if (!set.Speech.TryGetValue(v, out var evs) || !evs.TryGetValue(e, out var files) || files.Count == 0) continue;
                        found = true;
                        Request(set, v);
                        set.Clips.TryGetValue(files[Rng.Next(Math.Min(files.Count, PerEvent))], out clip);
                        voice = v;
                        if (clip != null) break;
                    }

                    if (clip != null) break;
                }

                if (clip != null && st.Prefab != null)
                {
                    __instance._audioManager.PlayAudioClip(clip, st.Prefab, new Il2CppSystem.Nullable<Vector3>(), "pack_advisor", 0f);
                    Played++;
                    Count(PlayedBy, pack.Id + "/advisor:" + voice);
                }
                else
                {
                    Silent++;
                    if (NoClip.Count < 400)
                        Count(NoClip, $"{pack.Id}|{st.Shout ?? "?"}|advisor:{(set.Advisor.Length > 0 ? set.Advisor[0] : "-")}/{ev[0]}|{(clip != null ? "the notification has no audio source" : found ? "its lines are still being decoded" : "no such event in the advisor's voice sets")}");
                }

                return false;
            }
            catch (Exception e)
            {
                if (Failed++ < 5) Plugin.Note("voices note: " + e.Message);
                return true;
            }
        }

        /// <summary>The event of an exact advisor for a notification: its id, or the longest part of it that ends before a "_".</summary>
        static string AdvisorEvent(Set set, string sid)
        {
            for (var s = sid; ; s = s.Substring(0, s.LastIndexOf('_')))
            {
                foreach (var v in set.Advisor)
                    if (set.Speech.TryGetValue(v, out var evs) && evs.ContainsKey(s)) return s;
                if (s.LastIndexOf('_') <= 0) return sid;
            }
        }

        static string[] VoicesFor(Set set, string id)
        {
            if (id == null) return set.Default;
            if (id.StartsWith("bdg_", StringComparison.Ordinal)) return set.Buildings;
            if (set.VoiceById.TryGetValue(id, out var v)) return v;
            var low = id.ToLowerInvariant();
            v = set.Default;
            foreach (var (part, voices) in set.ByIdPart)
            {
                if (low.IndexOf(part, StringComparison.Ordinal) < 0) continue;
                v = voices;
                break;
            }

            set.VoiceById[id] = v;
            return v;
        }

        /// <summary>DoW4 shout id -> speech event folder (in order of preference).</summary>
        static string[] EventFor(string shout)
        {
            var s = (shout ?? "").ToLowerInvariant();
            if (s.Contains("select")) return new[] { "selection" };
            if (s.Contains("attacked") || s.Contains("under_attack") || s.Contains("underattack")) return new[] { "under_fire", "damage", "attack" };
            // "notify_kill_infantry", "notify_enemyretreat": the unit has killed something, the enemy runs. Its own death and
            // retreat are "guttural_death" and "action_retreat"
            if (s.StartsWith("notify", StringComparison.Ordinal) && (s.Contains("kill") || s.Contains("retreat"))) return new[] { "attack", "combat" };
            if (s.Contains("retreat")) return new[] { "morale", "move" };
            if (s.Contains("charge") || s.Contains("jump") || s.Contains("leap")) return new[] { "charge", "jump", "attack" };
            if (s.Contains("melee") || s.Contains("combat")) return new[] { "combat", "attack" };
            if (s.Contains("attack") || s.Contains("target") || s.Contains("fire") || s.Contains("engage")) return new[] { "attack" };
            if (s.Contains("move") || s.Contains("order") || s.Contains("go")) return new[] { "move" };
            if (s.Contains("death") || s.Contains("die") || s.Contains("dead")) return new[] { "die" };
            if (s.Contains("damage") || s.Contains("hit") || s.Contains("hurt") || s.Contains("underfire") || s.Contains("under_fire")) return new[] { "under_fire", "damage" };
            if (s.Contains("capture") || s.Contains("conquer")) return new[] { "strategic_point_capture", "capture" };
            if (s.Contains("reinforce") || s.Contains("join")) return new[] { "join", "unit_complete" };
            if (s.Contains("complete") || s.Contains("spawn") || s.Contains("produced") || s.Contains("ready") || s.Contains("recruit")) return new[] { "unit_complete" };
            if (s.Contains("build") || s.Contains("construct")) return new[] { "buildstructure", "unit_complete" };
            if (s.Contains("ability") || s.Contains("cry") || s.Contains("unleash") || s.Contains("abi")) return new[] { "ability", "attack" };
            if (s.Contains("morale") || s.Contains("flee") || s.Contains("broken")) return new[] { "morale" };
            if (s.Contains("idle") || s.Contains("spot") || s.Contains("enemy")) return new[] { "attack" };
            return new[] { "selection" };
        }

        /// <summary>A line for a shout: `voice` = the set it comes from, `why` = the reason when there is none.</summary>
        static AudioClip Pick(Set set, string[] voices, string shout, out string voice, out string why)
        {
            voice = null;
            why = null;
            var events = ReferenceEquals(voices, set.Buildings) && set.BuildingEvents != null && set.BuildingEvents.Length > 0
                ? new[] { set.BuildingEvents[Rng.Next(set.BuildingEvents.Length)] }
                : EventFor(shout);
            foreach (var ev in events)
            foreach (var v in voices)
            {
                if (!set.Speech.TryGetValue(v, out var evs) || !evs.TryGetValue(ev, out var files) || files.Count == 0) continue;
                Request(set, v);
                var key = v + "/" + ev;
                int n = Math.Min(files.Count, PerEvent);
                int i = Rng.Next(n);
                if (n > 1 && set.Last.TryGetValue(key, out var l) && l == i) i = (i + 1) % n;
                voice = v;
                // Use another loaded take of this exact event while the rest are decoding.
                for (int offset = 0; offset < n; ++offset)
                {
                    int take = (i + offset) % n;
                    if (!set.Clips.TryGetValue(files[take], out var c)) continue;
                    set.Last[key] = take;
                    return c;
                }
                why = "its lines are still being decoded";
                return null;
            }

            why = "no such event in its voice sets (" + string.Join("/", events) + ")";
            return null;
        }

        /// <summary>Queue a voice's lines for decoding.</summary>
        static void Request(Set set, string voice)
        {
            if (!set.Requested.Add(voice) || !set.Speech.TryGetValue(voice, out var evs)) return;
            foreach (var l in evs.Values)
                for (int i = 0; i < l.Count && i < PerEvent; i++)
                    if (set.Queued.Add(l[i])) Queue.Enqueue((set, l[i]));
        }

        // Only the locally converted Tyranids use this. First use is otherwise always
        // silent. Warm one clip per event, not every take of all 19 voices. The existing
        // queue still limits both decoding and Unity clip creation to four at a time.
        static void Warm(Set set)
        {
            set.Warmed = true;
            var advisor = set.Advisor ?? Array.Empty<string>();
            foreach (var v in advisor) Request(set, v);
            foreach (var events in set.Speech.Values)
                foreach (var files in events.Values)
                    if (files.Count > 0 && set.Queued.Add(files[0])) Queue.Enqueue((set, files[0]));
            Plugin.Note($"voices {set.Pack.Id}: queued {set.Queued.Count} distinct first takes and advisor clips");
        }

        // decoding runs on a worker thread (pure managed NVorbis, no Il2Cpp calls); clips are made on the main thread
        static readonly System.Collections.Concurrent.ConcurrentQueue<(Set set, string rel, float[] pcm, int rate, int ch, string err)> Decoded =
            new System.Collections.Concurrent.ConcurrentQueue<(Set, string, float[], int, int, string)>();
        static int _working;

        static void Decode(Set set, string rel)
        {
            try
            {
                if (rel.EndsWith(".wav", StringComparison.OrdinalIgnoreCase))
                {
                    var pcm = Wav(File.ReadAllBytes(Path.Combine(set.Dir, rel)), out int r, out int c);
                    Decoded.Enqueue((set, rel, pcm, r, c, null));
                    return;
                }

                using var vr = new NVorbis.VorbisReader(Path.Combine(set.Dir, rel));
                int ch = vr.Channels, rate = vr.SampleRate;
                var all = new List<float>((int)Math.Min(vr.TotalSamples * ch, 4_000_000));
                var buf = new float[4096 * ch];
                int n;
                while ((n = vr.ReadSamples(buf, 0, buf.Length)) > 0)
                    for (int i = 0; i < n; i++) all.Add(buf[i]);
                Decoded.Enqueue((set, rel, all.ToArray(), rate, ch, null));
            }
            catch (Exception e)
            {
                Decoded.Enqueue((set, rel, null, 0, 0, e.Message));
            }
        }

        /// <summary>A WAV file with 16 bit PCM -> samples.</summary>
        static float[] Wav(byte[] b, out int rate, out int channels)
        {
            rate = channels = 0;
            if (b.Length < 12 || BitConverter.ToUInt32(b, 0) != 0x46464952 || BitConverter.ToUInt32(b, 8) != 0x45564157) throw new InvalidDataException("not a WAV file");
            for (int at = 12; at + 8 <= b.Length;)
            {
                uint tag = BitConverter.ToUInt32(b, at);
                int size = BitConverter.ToInt32(b, at + 4);
                at += 8;
                if (size < 0 || size > b.Length - at) size = b.Length - at;
                if (tag == 0x20746d66 && size >= 16) // "fmt "
                {
                    if (BitConverter.ToInt16(b, at) != 1 || BitConverter.ToInt16(b, at + 14) != 16) throw new InvalidDataException("only 16 bit PCM");
                    channels = BitConverter.ToInt16(b, at + 2);
                    rate = BitConverter.ToInt32(b, at + 4);
                }
                else if (tag == 0x61746164) // "data"
                {
                    if (channels < 1 || rate < 1) throw new InvalidDataException("no format");
                    var x = new float[size / 2 / channels * channels];
                    for (int i = 0; i < x.Length; i++) x[i] = BitConverter.ToInt16(b, at + 2 * i) / 32768f;
                    return x;
                }

                at += size + (size & 1);
            }

            throw new InvalidDataException("no sound in it");
        }

        public static void Tick()
        {
            if (Sets.Count == 0) return;
            if (On && Sets.TryGetValue("tyr", out var tyr) && !tyr.Warmed && tyr.Pack.Slots.Count > 0 && tyr.AdvisorExact)
                Warm(tyr);
            // the local player's advisor voice is wanted from the first notification on
            var local = Packs.Local;
            if (local != null && Sets.TryGetValue(local.Id, out var ls) && ls.Advisor != null)
                foreach (var v in ls.Advisor) Request(ls, v);

            int made = 0;
            while (made < 4 && Decoded.TryDequeue(out var d))
            {
                System.Threading.Interlocked.Decrement(ref _working);
                if (d.pcm == null || d.pcm.Length == 0)
                {
                    if (Failed++ < 5) Plugin.Note($"voices: {d.rel}: {d.err ?? "empty"}");
                    continue;
                }

                try
                {
                    var clip = AudioClip.Create(d.set.Pack.Id + "_" + d.rel, d.pcm.Length / d.ch, d.ch, d.rate, false);
                    clip.SetData(d.pcm, 0);
                    clip.hideFlags = HideFlags.DontUnloadUnusedAsset;
                    d.set.Clips[d.rel] = clip;
                    Loaded++;
                    made++;
                }
                catch (Exception e)
                {
                    if (Failed++ < 5) Plugin.Note($"voices: clip {d.rel}: {e.Message}");
                }
            }

            while (_working < 4 && Queue.Count > 0)
            {
                var (set, rel) = Queue.Dequeue();
                if (set.Clips.ContainsKey(rel)) continue;
                System.Threading.Interlocked.Increment(ref _working);
                System.Threading.ThreadPool.QueueUserWorkItem(_ => Decode(set, rel));
            }
        }

        internal static string Status() => $"voices {Played} played/{Silent} silent/{Loaded} clips";
    }
}
