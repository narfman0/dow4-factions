using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Text.RegularExpressions;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Messages.Public;
using KingArt.Dow.Pool;
using KingArt.GameConfig.Public.Types;
using KingArt.VFX;
using UnityEngine.AddressableAssets;

namespace DoW4Factions
{
    /// <summary>One line of effects.json "marks".</summary>
    internal sealed class MarkRule
    {
        /// <summary>The abilities, * and ? allowed.</summary>
        public Regex[] For;
        /// <summary>The sign the game hangs on whom the ability hits: Debuff (red spikes), IngrainedSuperiority (thin red arrows over the head).</summary>
        public StatusEffectType Status;
        public EffectColour.Tone Colour;
        public EffectColour.Form Form;
        /// <summary>The model (mapping.json) of the one who uses it, when he wears the sign himself: it is on him in the same moment, often before word of the ability is here.</summary>
        public string By;
        /// <summary>How far from the one who uses it (metres), and how long after it has begun such a sign is counted as his.</summary>
        public float Radius = 45f, Seconds = 11f;

        internal static List<MarkRule> Load(JsonElement l)
        {
            var r = new List<MarkRule>();
            foreach (var x in l.EnumerateArray())
            {
                var m = new MarkRule();
                foreach (var p in x.EnumerateObject())
                    switch (p.Name)
                    {
                        case "for": m.For = p.Value.EnumerateArray().Select(y => Shots.Glob(y.GetString())).ToArray(); break;
                        case "status": m.Status = Enum.Parse<StatusEffectType>(p.Value.GetString()); break;
                        case "colour": m.Colour = EffectColour.Parse(p.Value.GetString()); break;
                        case "form": m.Form = EffectColour.Form.Parse(p.Value.GetString()); break;
                        case "by": m.By = p.Value.GetString(); break;
                        case "radius": m.Radius = p.Value.GetSingle(); break;
                        case "seconds": m.Seconds = p.Value.GetSingle(); break;
                        case "note": break;
                        default: throw new Exception("marks: not known: " + p.Name);
                    }

                if (m.For == null || m.Status == StatusEffectType.None || (m.Colour == null && m.Form == null)) throw new Exception("marks: a line needs \"for\", \"status\" and \"colour\" or \"form\"");
                r.Add(m);
            }

            return r;
        }
    }

    /// <summary>
    /// The sign an ability of a pack's leaves on those it hits, and on the one who uses it, in the pack's colour (effects.json "marks"). The sign belongs to the one
    /// who is hit: an entry in the effect list of his own model, the same for everybody's abilities. So at the moment the game shows it, the entry names the effect in the
    /// colour when such an ability runs near by, and the game's own when none does. Which ability runs and where its owner is, is read from the simulation;
    /// nothing in it is changed.
    /// </summary>
    internal static class Marks
    {
        sealed class Cast
        {
            public MarkRule Rule;
            public int Unit, Slot, Until;
            public float X, Y;
            public Cast At(float x, float y) => new Cast { Rule = Rule, Unit = Unit, Slot = Slot, Until = Until, X = x, Y = y };
        }

        static volatile Cast[] _now = Array.Empty<Cast>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        /// <summary>The game's entries we have touched, with what stood there.</summary>
        static readonly Dictionary<IntPtr, (VisualEffectConfiguration entry, AssetReferenceGameObject was)> Changed = new Dictionary<IntPtr, (VisualEffectConfiguration, AssetReferenceGameObject)>();
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static readonly HashSet<StatusEffectType> Statuses = new HashSet<StatusEffectType>();
        static int _errors, _marked;

        public static void Install(Harmony h)
        {
            foreach (var p in Packs.All)
                foreach (var m in p.Effects.Marks) Statuses.Add(m.Status);
            if (!Shots.On || Statuses.Count == 0) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Public.Abilities.AutoAbilitySystem), "HandleAbilityStartedMessage"), postfix: new HarmonyMethod(typeof(Marks), nameof(Started)));
                h.Patch(AccessTools.Method(typeof(ModelInstanceVfxController), "IsEffectVisible"), prefix: new HarmonyMethod(typeof(Marks), nameof(Showing)));
                Plugin.Note($"marks: hooked ModelInstanceVfxController.IsEffectVisible for {Statuses.Count} signs");
            }
            catch (Exception e)
            {
                Plugin.Note("marks: the game's own colours: " + e.Message);
            }
        }

        // ---- simulation thread ----

        public static void Started(AbilityStartedMessage __0)
        {
            try
            {
                var pack = Packs.ForSlot(SimRead.Slot(__0.EntityId));
                if (pack == null || pack.Effects.Marks.Count == 0) return;
                var rule = pack.Effects.Marks.Find(r => r.For.Any(f => f.IsMatch(__0.AbilityIdentifier)));
                if (rule == null || !SimRead.At(__0.EntityId, out float x, out float y)) return;
                int now = Battle.Instance.CurrentTick;
                var l = new List<Cast>(_now);
                l.RemoveAll(c => c.Until < now || (c.Unit == __0.EntityId && c.Rule == rule));
                l.Add(new Cast
                {
                    Rule = rule, Unit = __0.EntityId, Slot = SimRead.Slot(__0.EntityId), Until = now + (int)(rule.Seconds * 16f), X = x, Y = y,
                });
                _now = l.ToArray();
                if (Plugin.CensusOn) Notes.Enqueue($"marks, tick {now}: {SimRead.Name(__0.EntityId)} uses {__0.AbilityIdentifier}: {rule.Status} within {rule.Radius:0} m is his for {rule.Seconds:0.#} s");
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Notes.Enqueue("marks: " + e);
            }
        }

        /// <summary>Each tick (Combat.Tick): he walks on while it lasts.</summary>
        internal static void Read()
        {
            var l = _now;
            int now;
            if (l.Length == 0 || (now = Battle.Instance.CurrentTick) % 4 != 0) return;
            try
            {
                _now = l.Where(c => c.Until >= now).Select(c => SimRead.At(c.Unit, out float x, out float y) ? c.At(x, y) : c).ToArray();
            }
            catch (Exception e)
            {
                _now = Array.Empty<Cast>();
                if (_errors++ < 5) Notes.Enqueue("marks: " + e);
            }
        }

        // ---- main thread ----

        /// <summary>
        /// ModelInstanceVfxController.IsEffectVisible prefix: the last thing the game asks about an entry before it makes the effect (what comes before and after is built into
        /// its callers or takes a struct, neither can be hooked). The entry is the game's, one for all models, so it is set anew every time.
        /// </summary>
        public static void Showing(ModelInstanceVfxController __instance, VisualEffectConfiguration __0)
        {
            var casts = _now;
            if (__0 == null || !Packs.AnySlots) return;
            try
            {
                if (__0.EffectType != EffectType.Status || !Statuses.Contains(__0.StatusEffectType)) return;
                var rule = Whose(__instance, __0.StatusEffectType, casts);
                bool had = Changed.TryGetValue(__0.Pointer, out var c);
                if (rule == null)
                {
                    if (had) __0.VisualEffect = c.was;
                    return;
                }

                if (!had)
                {
                    if (!(__0.VisualEffect?.m_AssetGUID is { Length: > 0 })) return;
                    Changed[__0.Pointer] = c = (__0, __0.VisualEffect);
                }

                __0.VisualEffect = EffectColour.Of(c.was, rule.Colour, rule.Form);
                _marked++;
                var id = __instance._identifier;
                if (Plugin.CensusOn && Told.Add(id + rule.Status)) Plugin.Note($"marks: {rule.Status} on {id} (slot {__instance._battleSlotId}) in {rule.Colour?.Key}");
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Plugin.Note("marks: " + x);
            }
        }

        static MarkRule Whose(ModelInstanceVfxController c, StatusEffectType status, Cast[] casts)
        {
            int slot = c._battleSlotId;
            var body = c._model == null ? null : c._model.transform;
            var at = body == null ? default : body.position;
            // a model that is being put away has no place, no side or no name left: then the sign is the last one's who used such an ability
            if (body == null || slot <= 0 || string.IsNullOrEmpty(c._identifier))
            {
                var last = Array.FindLast(casts, k => k.Rule.Status == status);
                if (Plugin.CensusOn && Told.Add("gone" + status)) Plugin.Note($"marks: {status} on one who is gone ({c._identifier}, slot {slot}, body {body != null}): {last?.Rule.Colour?.Key ?? "the game's"}");
                return last?.Rule;
            }

            MarkRule best = null;
            float near = float.MaxValue;
            foreach (var k in casts)
            {
                if (k.Rule.Status != status) continue;
                float dx = at.x - k.X, dy = -at.z - k.Y, d = dx * dx + dy * dy;
                if (d > k.Rule.Radius * k.Rule.Radius || d >= near) continue;
                if (slot == k.Slot) continue;     // his own side is not hit
                near = d;
                best = k.Rule;
            }

            if (best != null) return best;
            if (Plugin.CensusOn && casts.Length > 0 && Told.Count < 60 && Told.Add($"far{c._identifier}{status}")) Plugin.Note(FormattableString.Invariant($"marks: {status} on {c._identifier} (slot {slot}) at {at.x:0.0},{-at.z:0.0} is nobody's; known: {string.Join(", ", casts.Select(k => $"{k.Rule.Status} {k.X:0.0},{k.Y:0.0}"))}"));
            var pack = Packs.ForSlot(slot);
            if (pack == null || pack.Effects.Marks.Count == 0) return null;
            var name = pack.Map.ModelNameFor(c._identifier);
            return name == null ? null : pack.Effects.Marks.Find(r => r.Status == status && r.By == name);
        }

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
        }

        internal static void Reset()
        {
            if (_marked > 0) Plugin.Note($"marks: {_marked} signs in a pack's colour, errors {_errors}");
            _marked = 0;
            _now = Array.Empty<Cast>();
            foreach (var (entry, was) in Changed.Values) entry.VisualEffect = was;
            Changed.Clear();
        }
    }
}
