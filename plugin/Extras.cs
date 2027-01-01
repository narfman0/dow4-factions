using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Text.Json;
using System.Text.RegularExpressions;
using HarmonyLib;
using KingArt.BattleLib.Messages.Public;
using KingArt.Dow.Pool;
using KingArt.VFX;
using KingArt.VFX.Pooling;
using UnityEngine;
using UnityEngine.AddressableAssets;

namespace DoW4Factions
{
    /// <summary>One line of effects.json "aura", "glow", "damage", "engine" or "work".</summary>
    internal sealed class ExtraRule
    {
        /// <summary>The order in which they are left out when it gets crowded: the last first.</summary>
        internal enum Kinds { Aura = -1, Glow, Damage, Engine, Work }

        /// <summary>Work: while it is being built, makes a unit, is upgraded or researches, lifts something up behind its shut door, has its door open.</summary>
        internal enum Whens { None, Build, Make, Study, Lift, Door }

        public Whens When;
        /// <summary>Work, "build": "at": "set" = where a piece is set down at the moment (Stages.Landing), at most Count at once.</summary>
        public bool Set;
        public int Count = 3;
        /// <summary>A real light in place of an effect: colour, candela, metres.</summary>
        public Color Lamp;
        public float Power, Range;

        public Kinds Kind;
        public AssetReferenceGameObject What;
        public EffectColour.Tone Colour;
        public EffectColour.Form Form;
        /// <summary>Glow: the abilities (of the pack or the donor); the others: the pack's models (mapping.json names) or bdg_ ids.</summary>
        public Regex[] For;
        public float Size = 1f, Below = 1f, Seconds = 8f, Pitch;
        /// <summary>Aura of an altar: only once it stands and its meter (0 to 1) is so full. Below 0 = always.</summary>
        public float Filled = -1f;
        /// <summary>Aura: this joint of our model carries it, and "at" counts in metres from there, along the unit's own axes.</summary>
        public string Joint;
        /// <summary>Places on the model: metres to the right, share of its height, metres forward. Damage counts the height from the lowest point of the model (a skimmer's hull hangs in the air), the others from its ground.</summary>
        public Vector3[] At = { Vector3.zero };
        AssetReferenceGameObject _made;
        public AssetReferenceGameObject Made => _made ??= EffectColour.Of(What, Colour, Form);

        internal static List<ExtraRule> Load(JsonElement l, Kinds kind)
        {
            var r = new List<ExtraRule>();
            foreach (var x in l.EnumerateArray())
            {
                var e = new ExtraRule { Kind = kind };
                foreach (var p in x.EnumerateObject())
                    switch (p.Name)
                    {
                        case "for": e.For = p.Value.EnumerateArray().Select(y => Shots.Glob(y.GetString())).ToArray(); break;
                        case "effect": e.What = new AssetReferenceGameObject(p.Value.GetString()); break;
                        case "colour": e.Colour = EffectColour.Parse(p.Value.GetString()); break;
                        case "form": e.Form = EffectColour.Form.Parse(p.Value.GetString()); break;
                        case "size": e.Size = p.Value.GetSingle(); break;
                        case "joint": e.Joint = p.Value.GetString(); break;
                        case "filled": e.Filled = p.Value.GetSingle(); break;
                        case "below": e.Below = p.Value.GetSingle(); break;
                        case "seconds": e.Seconds = p.Value.GetSingle(); break;
                        case "pitch": e.Pitch = p.Value.GetSingle(); break;
                        case "when": e.When = Enum.Parse<Whens>(p.Value.GetString(), true); break;
                        case "count": e.Count = p.Value.GetInt32(); break;
                        case "lamp":
                            if (!ColorUtility.TryParseHtmlString(p.Value.GetProperty("colour").GetString(), out e.Lamp)) throw new Exception("lamp: not a colour");
                            e.Power = p.Value.GetProperty("power").GetSingle();
                            e.Range = p.Value.GetProperty("range").GetSingle();
                            break;
                        case "at" when p.Value.ValueKind == JsonValueKind.String: e.Set = p.Value.GetString() == "set" ? true : throw new Exception("at: only places or \"set\""); break;
                        case "at": e.At = p.Value.EnumerateArray().Select(y => new Vector3(y[0].GetSingle(), y[1].GetSingle(), y[2].GetSingle())).ToArray(); break;
                        case "note": break;
                        default: throw new Exception($"{kind}: not known: {p.Name}");
                    }

                if (e.What == null && e.Power <= 0f || e.For == null) throw new Exception($"{kind}: needs \"effect\" and \"for\"");
                if (kind == Kinds.Work != (e.When != Whens.None)) throw new Exception($"{kind}: \"when\" belongs to \"work\", and only there");
                if (kind != Kinds.Work && (e.Power > 0f || e.Set)) throw new Exception($"{kind}: \"lamp\" and \"set\" belong to \"work\"");
                r.Add(e);
            }

            return r;
        }

        public bool Fits(string s) => s != null && For.Any(f => f.IsMatch(s));
    }

    /// <summary>
    /// What a pack's models show besides their shots (effects.json, docs/effects-plan.md): a glow at the feet while an ability runs, smoke and fire on
    /// what is badly damaged, a glow under what hovers, and what somebody always has about him (the plague fog of the Death Guard's avatar). Effects the game ships, from its own pool, hung on an empty object under the donor.
    ///
    /// Four times a second a list is made of what could be shown and only the first few of it are (Most): near before far, nothing off the screen,
    /// and aura before glow before damage before engines before buildings at work. Those last ones also give way to shots: a place less for every unit that
    /// fires on the screen. The simulation is only read: an ability's start and end are heard from its messages.
    /// </summary>
    internal static class Extras
    {
        internal static bool On = true;
        /// <summary>At most so many at once, over all packs; and how far from the camera, metres.</summary>
        internal static int Most = 40;
        const float Far = 130f, Every = 0.25f;

        /// <summary>By this name Smoke.Is knows it, and the overlay does not hide it with the donor.</summary>
        internal const string Name = Smoke.Name + "_fx";

        sealed class Live
        {
            public ExtraRule Rule;
            public Transform Anchor;
            public AbstractPooledVFX Now;
            public int Seen;
            public float Next;
            /// <summary>An aura goes beside its owner and does not hang on him: the game switches his model off the moment he dies, and the fog would be gone in one picture.</summary>
            public Transform Owner, Joint;
            public Vector3 Place;
            /// <summary>Of Place's height, what a jump adds just now (metres), and the local length of a metre.</summary>
            public float Lifted, Scale = 1f;
            public Light Lamp;
            public float Bright;
        }

        static readonly List<Live> Lamps = new List<Live>();
        static readonly List<int> Landing = new List<int>();

        /// <summary>A light of ours comes and goes within half a second, in the frame's own steps.</summary>
        static void Shine(float dt)
        {
            for (int i = Lamps.Count - 1; i >= 0; i--)
            {
                var l = Lamps[i];
                bool on = l.Seen >= 0;
                if (l.Lamp == null) { Lamps.RemoveAt(i); continue; }
                l.Bright = Mathf.MoveTowards(l.Bright, on ? 1f : 0f, dt * 2f);
                l.Lamp.intensity = l.Rule.Power * l.Bright * l.Bright;
                l.Lamp.enabled = l.Bright > 0f && !_dark;
                if (on || l.Bright > 0f) continue;
                Lamps.RemoveAt(i);
                if (l.Anchor != null) UnityEngine.Object.Destroy(l.Anchor.gameObject);
            }
        }

        struct Wish
        {
            public Instance Inst;
            public ExtraRule Rule;
            public int Place;
            public float Rank;
        }

        static readonly ConcurrentQueue<(bool on, int unit, string ability, int[] members)> Heard = new ConcurrentQueue<(bool, int, string, int[])>();
        static readonly Dictionary<int, (string ability, int unit, float until)> Running = new Dictionary<int, (string, int, float)>();
        static readonly Dictionary<(IntPtr, ExtraRule, int), Live> Lives = new Dictionary<(IntPtr, ExtraRule, int), Live>();
        static readonly List<Live> Beside = new List<Live>();
        static readonly List<Wish> Wishes = new List<Wish>();
        static readonly List<(IntPtr, ExtraRule, int)> Gone = new List<(IntPtr, ExtraRule, int)>();
        static readonly Dictionary<(Pack, string), ExtraRule[]> ByModel = new Dictionary<(Pack, string), ExtraRule[]>();
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static float _next;
        static int _stamp, _errors, _started, _left, _mostAtOnce;
        static double _ms;
        static int _looks;
        static bool _low;

        public static void Install(Harmony h)
        {
            if (!On || !Packs.All.Exists(p => p.Effects.Extras.Count > 0)) return;
            foreach (var (name, by) in new[] { ("HandleAbilityStartedMessage", nameof(Started)), ("HandleAbilityFinishedMessage", nameof(Finished)), ("HandleAbilityCanceledMessage", nameof(Canceled)) })
                try
                {
                    h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Public.Abilities.AutoAbilitySystem), name), postfix: new HarmonyMethod(typeof(Extras), by));
                    Plugin.Note($"hooked AutoAbilitySystem.{name} (glow)");
                }
                catch (Exception e)
                {
                    Plugin.Note($"effects: AutoAbilitySystem.{name}: {e.Message}");
                }
        }

        // ---- on the simulation thread: only read, only told on ----

        public static void Started(AbilityStartedMessage __0)
        {
            // the hidden ones are the game's own housekeeping: healing out of a fight, repairs, reinforcements
            if (__0.AbilityExecutionType != KingArt.BattleLib.Abilities.AbilityExecution.Hidden) Hear(true, __0.EntityId, __0.AbilityIdentifier);
        }

        public static void Finished(AbilityFinishedMessage __0) => Hear(false, __0.EntityId, __0.AbilityIdentifier);
        public static void Canceled(AbilityCanceledMessage __0) => Hear(false, __0.EntityId, __0.AbilityIdentifier);

        static void Hear(bool on, int unit, string ability)
        {
            try
            {
                if (Heard.Count > 200) return;
                var pack = Packs.ForSlot(SimRead.Slot(unit));
                if (pack == null || pack.Effects.Extras.Count == 0) return;
                Heard.Enqueue((on, unit, ability, on ? SimRead.Members(unit).ConvertAll(m => m.id).ToArray() : null));
            }
            catch
            {
                // a glow less
            }
        }

        // ---- on the main thread ----

        internal static void Tick()
        {
            if (Lives.Count == 0 && Lamps.Count == 0 && (!On || Heard.IsEmpty && Overlay.Drawn.Count == 0)) return;       // (switched off by a test order: what is there ends)
            foreach (var l in Beside)
                if (l.Anchor != null && l.Owner != null && l.Owner.gameObject.activeInHierarchy) Follow(l);
            if (Lamps.Count > 0) Shine(Time.deltaTime);
            if (_blink != null) Blinking();
            float t = Time.time;
            if (t < _next && t > _next - 5f) return;
            _next = t + Every;
            var w = Stopwatch.StartNew();
            try
            {
                Look(t);
            }
            catch (Exception e)
            {
                if (_errors++ < 8) Plugin.Note("effects: " + e);
            }

            _ms += w.Elapsed.TotalMilliseconds;
            _looks++;
        }

        // ---- test (PlayerOrders "blink"): what they cost a frame. Seconds or minutes apart a frame swings by more than that, a third of a second apart it does not

        static string _blink;
        static bool _dark;
        static float _blinkFrom, _blinkUntil;
        static int _phase, _sincePhase, _most;
        static readonly List<(List<double> frame, List<double> gpu)> Phases = new List<(List<double>, List<double>)>();
        static Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppStructArray<FrameTiming> _timing;

        /// <summary>For so long everything of ours is drawn and not drawn by turns, 0.3 s each; the first frames after each change do not count.</summary>
        internal static void Blink(string name, float seconds)
        {
            Smoke.Frames(name, seconds);        // normal speed, and "measured" waits for it
            _blink = name;
            _blinkFrom = Time.unscaledTime + 3f;
            _blinkUntil = _blinkFrom + seconds - 0.05f;
            _phase = -1;
            _most = 0;
            Phases.Clear();
        }

        static void Blinking()
        {
            float now = Time.unscaledTime;
            if (now < _blinkFrom) return;
            bool over = now >= _blinkUntil;
            int phase = over ? 0 : (int)((now - _blinkFrom) / 0.3f);
            _most = Math.Max(_most, Lives.Count);
            if (phase != _phase || over)
            {
                _phase = phase;
                _sincePhase = 0;
                _dark = phase % 2 == 1;
                foreach (var l in Lives.Values)
                    if (l.Lamp == null && l.Anchor != null)
                        foreach (var r in l.Anchor.GetComponentsInChildren<Renderer>(true)) r.forceRenderingOff = _dark;
                if (!over) Phases.Add((new List<double>(), new List<double>()));
            }

            if (over)
            {
                double Mid(List<double> v) { v.Sort(); return v.Count == 0 ? double.NaN : v[v.Count / 2]; }
                string Say(Func<(List<double> frame, List<double> gpu), List<double>> of)
                {
                    var mid = Phases.Select(p => Mid(of(p))).ToArray();
                    var more = new List<double>();
                    for (int i = 2; i < mid.Length - 1; i += 2) more.Add(mid[i] - (mid[i - 1] + mid[i + 1]) / 2);     // drawn, against not drawn right before and behind it
                    more.RemoveAll(double.IsNaN);
                    double m = Mid(more), lo = more.Count == 0 ? 0 : more[more.Count / 4], hi = more.Count == 0 ? 0 : more[more.Count * 3 / 4];
                    return FormattableString.Invariant($"{m:+0.00;-0.00} ms (half of them {lo:+0.00;-0.00} to {hi:+0.00;-0.00}) on {Mid(mid.Where((_, i) => i % 2 == 1).ToList()):0.00}");
                }

                Plugin.Note($"blink {_blink}: {Phases.Count} turns, up to {_most} effects; a frame {Say(p => p.frame)}, graphics card {Say(p => p.gpu)}");
                _blink = null;
                _dark = false;
                return;
            }

            if (++_sincePhase < 6) return;
            Phases[^1].frame.Add(Time.unscaledDeltaTime * 1000.0);
            try
            {
                _timing ??= new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppStructArray<FrameTiming>(1);
                FrameTimingManager.CaptureFrameTimings();
                if (FrameTimingManager.GetLatestTimings(1, _timing) > 0) Phases[^1].gpu.Add(_timing[0].gpuFrameTime);
            }
            catch
            {
                // the frame alone, then
            }
        }

        static void Follow(Live l) => l.Anchor.SetPositionAndRotation(l.Joint != null ? l.Joint.position + l.Owner.rotation * l.Place : l.Owner.TransformPoint(l.Place), l.Owner.rotation * Quaternion.Euler(l.Rule.Pitch, 0f, 0f));

        static void Look(float t)
        {
            while (Heard.TryDequeue(out var m))
                if (m.on)
                    foreach (int id in m.members) Running[id] = (m.ability, m.unit, t + 12f);
                else
                    foreach (var id in Running.Where(x => x.Value.unit == m.unit && x.Value.ability == m.ability).Select(x => x.Key).ToList()) Running.Remove(id);

            var cam = Camera.main;
            _stamp++;
            int firing = 0;
            Wishes.Clear();
            Asking.Clear();
            if (_stamp % 20 == 1) _low = IsLow();
            if (cam != null && !_low && On)
                foreach (var inst in Overlay.Drawn)
                {
                    if (inst.Ghost || inst.Parked || !inst.Shown || inst.Root == null || inst.Collapse != null) continue;
                    if (inst.State == Anim.Fire && inst.Smr != null && inst.Smr.isVisible) firing++;
                    var pack = Packs.ForSlot(inst.Slot);
                    if (pack == null || pack.Effects.Extras.Count == 0) continue;
                    bool runs = Running.TryGetValue(inst.Entity, out var run);
                    var rules = RulesFor(pack, inst);
                    if (rules.Length == 0 && !runs) continue;
                    var at = cam.WorldToViewportPoint(inst.Root.position);
                    if (at.z <= 0f || at.z > Far || at.x < -0.08f || at.x > 1.08f || at.y < -0.12f || at.y > 1.08f)
                    {
                        // an aura takes seconds to gather: it is there already when the camera jumps to him. Last in line, behind all that is on the screen
                        foreach (var r in rules)
                            if (r.Kind == ExtraRule.Kinds.Aura && !(r.Filled >= 0f && Stages.Filled(inst) < r.Filled))
                                for (int i = 0; i < r.At.Length; i++) Wishes.Add(new Wish { Inst = inst, Rule = r, Place = i, Rank = 1e6f + 40f * i + Math.Abs(at.z) });
                        continue;
                    }

                    if (runs)
                    {
                        var rule = pack.Effects.Extras.Find(r => r.Kind == ExtraRule.Kinds.Glow && r.Fits(run.ability));
                        if (rule == null || t > run.until - 12f + rule.Seconds) Running.Remove(inst.Entity);
                        else Wishes.Add(new Wish { Inst = inst, Rule = rule, Rank = at.z });
                    }

                    float health = -1f;
                    foreach (var r in rules)
                    {
                        if (r.Kind == ExtraRule.Kinds.Damage)
                        {
                            if (health < 0f) health = Health(inst);
                            if (health <= 0f || health > r.Below) continue;
                        }

                        if (r.Filled >= 0f && Stages.Filled(inst) < r.Filled) continue;
                        if (r.Kind == ExtraRule.Kinds.Work)
                        {
                            if (!At(inst, r)) continue;
                            if (r.Set)
                            {
                                int set = 0;
                                foreach (int j in Landing)
                                    if (set++ < r.Count) Wishes.Add(new Wish { Inst = inst, Rule = r, Place = 1000 + j, Rank = 1000f * (int)r.Kind + 40f * set + at.z });
                                continue;
                            }
                        }

                        for (int i = 0; i < r.At.Length; i++) Wishes.Add(new Wish { Inst = inst, Rule = r, Place = i, Rank = 1000f * (int)r.Kind + 40f * i + at.z });
                    }
                }

            _ask = Asking.Count == 0 ? Array.Empty<int>() : Asking.ToArray();
            Wishes.Sort((a, b) => a.Rank.CompareTo(b.Rank));
            int n = 0, room = Math.Max(0, Most - firing);
            while (n < Wishes.Count && n < (Wishes[n].Rule.Kind == ExtraRule.Kinds.Work ? room : Most)) n++;
            _left += Wishes.Count - n;
            _mostAtOnce = Math.Max(_mostAtOnce, n);
            for (int i = 0; i < n; i++) Show(Wishes[i], t);

            Gone.Clear();
            foreach (var kv in Lives) if (kv.Value.Seen != _stamp) Gone.Add(kv.Key);
            foreach (var k in Gone)
            {
                End(Lives[k]);
                Lives.Remove(k);
            }
        }

        /// <summary>Is the building doing what this line of "work" goes with? For "set" Landing then has the joints.</summary>
        static bool At(Instance inst, ExtraRule r)
        {
            if (inst.Entity < 0) return false;
            if (r.When == ExtraRule.Whens.Build)
            {
                float built = Stages.Built(inst);
                if (built <= 0.005f || built >= 1f) return false;
                if (r.Set) Stages.Landing(inst, built, 0.006f, 0.022f, Landing);
                return !r.Set || Landing.Count > 0;
            }

            if (inst.BuildStart >= 0f) return false;
            if (r.When == ExtraRule.Whens.Lift) return Doors.Lifting(inst.Entity);
            if (r.When != ExtraRule.Whens.Door) return Work.Is(inst.Entity, r.When);
            float open = Doors.OpenFor(inst.Entity);
            return open >= 0f && open < r.Seconds;
        }

        /// <summary>The game's effects quality at its lowest: none of ours.</summary>
        static bool IsLow()
        {
            try
            {
                return ModelInstanceVfxController.EffectManager.Cast<EffectManagerBase>()._qualityLevel == VfxQualityFlags.Low;
            }
            catch
            {
                return false;
            }
        }

        static ExtraRule[] RulesFor(Pack pack, Instance inst)
        {
            var name = inst.Id != null && inst.Id.StartsWith("bdg_", StringComparison.Ordinal) ? inst.Id : inst.Spec?.Name;
            if (name == null) return Array.Empty<ExtraRule>();
            if (!ByModel.TryGetValue((pack, name), out var l)) ByModel[(pack, name)] = l = pack.Effects.Extras.Where(r => r.Kind != ExtraRule.Kinds.Glow && r.Fits(name)).ToArray();
            return l;
        }

        /// <summary>Whose health is wanted (display thread), and what it was when last looked at (simulation thread).</summary>
        static volatile int[] _ask = Array.Empty<int>();
        static readonly List<int> Asking = new List<int>();
        static readonly ConcurrentDictionary<int, float> Healths = new ConcurrentDictionary<int, float>();
        static int _simTick, _healthNotes;

        static float Health(Instance inst)
        {
            Asking.Add(inst.Entity);
            if (!Healths.TryGetValue(inst.Entity, out var now)) return 1f;
            if (now < 0.95f && _healthNotes < 12 && Told.Add(inst.Key + (int)(now * 4f)))
            {
                _healthNotes++;
                Plugin.Note(FormattableString.Invariant($"effects: {inst.Key} is at {now:0.00} of its health"));
            }

            return now;
        }

        /// <summary>Simulation thread (Combat.Tick), four times a second: reads the health of what the display asked for.</summary>
        internal static void Read(KingArt.BattleLib.Combat.CombatSystem cs)
        {
            var ask = _ask;
            if (ask.Length == 0 || ++_simTick % 4 != 0) return;
            try
            {
                foreach (int e in ask)
                {
                    KingArt.BattleLib.Combat.DamageModelId dm;
                    if (cs.TryGetDamageModelMemberId(e, out var member)) dm = cs.GetDamageModelIdForMemberId(member);
                    else if (!cs.TryGetDamageModelId(e, out dm)) continue;
                    Healths[e] = cs.GetHealthRatio(dm);
                }
            }
            catch
            {
                _ask = Array.Empty<int>();
            }
        }

        /// <summary>A jump (Jumps.cs) has taken the model to this height: what hangs on it goes along.</summary>
        internal static void Lift(Instance inst, float lift)
        {
            if (Lives.Count == 0) return;
            foreach (var kv in Lives)
            {
                var l = kv.Value;
                if (kv.Key.Item1 != inst.Ptr || l.Joint != null || l.Anchor == null) continue;
                l.Place.y += (lift - l.Lifted) * l.Scale;
                l.Lifted = lift;
                if (l.Owner == null) l.Anchor.localPosition = l.Place;      // the others are put in their place every frame (Follow)
            }
        }

        static void Show(Wish w, float t)
        {
            var key = (w.Inst.Ptr, w.Rule, w.Place);
            if (!Lives.TryGetValue(key, out var l))
            {
                l = new Live { Rule = w.Rule };
                var a = new GameObject(Name).transform;
                bool beside = w.Rule.Kind == ExtraRule.Kinds.Aura;
                if (!beside) a.SetParent(w.Inst.Root, false);
                var p = w.Place < 1000 ? w.Rule.At[w.Place] : Vector3.zero;
                if (w.Inst.Spec.FrontToCamera) p = Quaternion.Euler(0f, Stages.Yaw(w.Inst), 0f) * p;      // such a building counts from its own front
                var m = w.Inst.M;
                float hull = w.Rule.Kind == ExtraRule.Kinds.Damage && m != null ? Math.Max(0f, m.BMin.y * w.Inst.Height / Math.Max(0.01f, m.Height)) : 0f;
                var s = w.Inst.Root.lossyScale;
                float k = s.x > 0.01f ? 1f / s.x : 1f;
                l.Place = new Vector3(p.x, w.Inst.Spec.Lift + hull + p.y * w.Inst.Height, p.z) * k;
                l.Scale = k;
                l.Lifted = l.Joint == null ? w.Inst.Jump?.Lift ?? 0f : 0f;
                l.Place.y += l.Lifted * k;
                l.Anchor = a;
                if (beside)
                {
                    l.Owner = w.Inst.Root;
                    int j = w.Rule.Joint == null || m == null || w.Inst.Joints == null ? -1 : Array.IndexOf(m.JointNames, w.Rule.Joint);
                    if (j >= 0 && w.Inst.Joints[j] != null) { l.Joint = w.Inst.Joints[j]; l.Place = p; }
                    else if (w.Rule.Joint != null && Told.Add(w.Inst.Key + w.Rule.Joint)) Plugin.Note($"effects: {w.Inst.Key} has no joint {w.Rule.Joint}");
                    a.localScale = Vector3.one * w.Rule.Size;
                    Follow(l);
                    Beside.Add(l);
                }
                else
                {
                    a.localPosition = l.Place;
                    if (w.Place >= 1000 && w.Inst.Joints != null) a.position = w.Inst.Joints[w.Place - 1000].position + Vector3.up * 0.4f;
                    a.localRotation = Quaternion.Euler(w.Rule.Pitch, 0f, 0f);
                    a.localScale = Vector3.one * (w.Rule.Size * k);
                }

                Lives[key] = l;
            }

            l.Seen = _stamp;
            if (w.Rule.Power > 0f)
            {
                if (l.Lamp == null && l.Anchor != null) Light(l, w);
                return;
            }

            if (l.Anchor == null || t < l.Next || Ours(l)) return;
            l.Next = t + 1f;
            l.Now = ModelInstanceVfxController.EffectManager.SpawnVisualEffect(w.Rule.Made, l.Anchor);
            _started++;
            if (Told.Add(w.Inst.Key + w.Rule.Kind)) Plugin.Note($"effects: {w.Rule.Kind} on {w.Inst.Key}: {(l.Now == null ? "nothing came" : l.Now.gameObject.name)}");
        }

        static void Light(Live l, Wish w)
        {
            var g = l.Anchor.gameObject;
            l.Lamp = g.AddComponent<Light>();
            l.Lamp.enabled = false;         // until Shine has set its strength: it would flash in its first frame
            var h = g.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalLightData>();
            UnityEngine.Rendering.HighDefinition.HDAdditionalLightData.InitDefaultHDAdditionalLightData(h);
            l.Lamp.type = LightType.Point;
            l.Lamp.lightUnit = UnityEngine.Rendering.LightUnit.Candela;
            l.Lamp.useColorTemperature = false;
            l.Lamp.color = w.Rule.Lamp;
            l.Lamp.range = w.Rule.Range;
            l.Lamp.shadows = LightShadows.None;
            l.Lamp.enabled = false;
            h.affectsVolumetric = false;
            h.fadeDistance = 2000f;
            Lamps.Add(l);
            _started++;
            if (Told.Add(w.Inst.Key + "lamp")) Plugin.Note($"effects: light on {w.Inst.Key}, {w.Rule.Power} over {w.Rule.Range} m");
        }

        /// <summary>Still hanging where we put it (one that has run out goes back to the game's pool, and may be somebody else's by now).</summary>
        static bool Ours(Live l) => l.Now != null && l.Anchor != null && l.Now.gameObject.activeInHierarchy && l.Now.transform.parent != null && l.Now.transform.parent.Pointer == l.Anchor.Pointer;

        static void End(Live l)
        {
            Beside.Remove(l);
            if (l.Lamp != null)
            {
                l.Seen = -1;         // Shine dims it and takes it away
                return;
            }

            try
            {
                bool thin = l.Rule.Kind == ExtraRule.Kinds.Aura && Ours(l);
                if (thin)
                {
                    // the game's Stop takes an effect off the screen in one picture: here only no new particles come, and those there are fade as they would have
                    foreach (var ps in l.Now.GetComponentsInChildren<ParticleSystem>(true)) ps?.Stop(false, ParticleSystemStopBehavior.StopEmitting);
                }
                else if (Ours(l)) l.Now.Stop();

                if (l.Anchor == null) return;
                // the effect fades out on its place first, then the game takes it back; the empty place goes later
                if (l.Anchor.childCount == 0) UnityEngine.Object.Destroy(l.Anchor.gameObject);
                else Ending.Add((Time.time + Fades, l.Anchor, thin ? l : null));
            }
            catch (Exception e)
            {
                if (_errors++ < 8) Plugin.Note("effects: " + e);
            }
        }

        /// <summary>Seconds an aura has for its last particles before the game gets it back.</summary>
        const float Fades = 6f;
        static readonly List<(float until, Transform anchor, Live thin)> Ending = new List<(float, Transform, Live)>();

        internal static void Sweep()
        {
            for (int i = Ending.Count - 1; i >= 0; i--)
            {
                var a = Ending[i].anchor;
                if (a != null && a.childCount > 0)
                {
                    var thin = Ending[i].thin;
                    if (thin == null || Time.time < Ending[i].until) continue;
                    Ending[i] = (0f, a, null);
                    if (Ours(thin)) thin.Now.Stop();
                    continue;
                }

                if (a != null) UnityEngine.Object.Destroy(a.gameObject);
                Ending.RemoveAt(i);
            }
        }

        /// <summary>The overlay lets go of this donor: nothing of ours may stay on it.</summary>
        internal static void Leave(Instance inst)
        {
            if (Lives.Count == 0) return;
            Gone.Clear();
            foreach (var k in Lives.Keys) if (k.Item1 == inst.Ptr) Gone.Add(k);
            foreach (var k in Gone)
            {
                End(Lives[k]);
                Lives.Remove(k);
            }
        }

        /// <summary>Test order "own table x": effects_x.json in place of effects.json; glows, damage and engines at once, shots for models made from now on.</summary>
        internal static void Table(string name)
        {
            foreach (var p in Packs.All)
                if (System.IO.File.Exists(System.IO.Path.Combine(p.Dir, $"effects_{name}.json")))
                {
                    p.Effects = Effects.Load(p.Dir, $"effects_{name}.json");
                    Plugin.Note($"effects {p.Id}: table {name}, {p.Effects.Extras.Count} lines besides the shots");
                }

            ByModel.Clear();
            Shots.Clear();
            Blasts.Clear();
        }

        internal static void Clear()
        {
            if (_started > 0) Plugin.Note(Status());
            Running.Clear();
            Healths.Clear();
            _ask = Array.Empty<int>();
            Lives.Clear();
            Beside.Clear();
            foreach (var l in Lamps)             // it hangs on an object that goes back to the game's pool: after "load" it shone on before a shut gate
                if (l.Anchor != null) UnityEngine.Object.Destroy(l.Anchor.gameObject);
            Lamps.Clear();
            Ending.Clear();
            while (Heard.TryDequeue(out _)) { }
        }

        internal static string Status() => _started == 0 ? "effects -" : FormattableString.Invariant($"effects: {_started} started, {Lives.Count} now, most at once {_mostAtOnce} of {Most}, left out {_left}, {_ms / Math.Max(1, _looks):0.00} ms a look (4 a second), errors {_errors}{(_low ? ", none at low effects quality" : "")}");
    }
}
