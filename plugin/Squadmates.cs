using System;
using System.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// Different men in one squad. mapping.json, in a model's lines: "oneEach": ["chaos_marine_star", "chaos_marine_maw"]. In every squad drawn with that
    /// model one man looks like each of the models named (they have lines of their own under "models"), the others like the model itself. When such a man
    /// falls and the squad is filled up again, the next new man takes his look. Who wears what stays with the man: also when the game hands him another
    /// object (out of view and back) and for his corpse. Only drawn: the simulation knows nothing of it, two players may even see it on different men.
    /// </summary>
    internal static class Squadmates
    {
        /// <summary>Member entity -> the model it wears ("" = the squad's own).</summary>
        static readonly Dictionary<int, string> Worn = new Dictionary<int, string>();
        /// <summary>(squad entity, model) -> the man who wears it.</summary>
        static readonly Dictionary<(int squad, string model), int> Wearer = new Dictionary<(int, string), int>();
        static int _noted;

        internal static void Clear()
        {
            Worn.Clear();
            Wearer.Clear();
            _noted = 0;
        }

        /// <summary>The model this man is drawn with. One that is not built or does not load leaves him the squad's.</summary>
        internal static ModelSpec Of(Pack pack, ModelSpec spec, int entity)
        {
            if (spec == null || spec.OneEach.Length == 0 || entity < 0) return spec;
            if (!Worn.TryGetValue(entity, out var name))
            {
                if (!Squad(entity, out int squad)) return spec; // (not known to belong to a squad yet, or a corpse nobody saw alive)
                name = "";
                foreach (var m in spec.OneEach)
                {
                    if (Wearer.TryGetValue((squad, m), out int who) && who != entity && Overlay.SlotOf(who) >= 0) continue;
                    if (pack.Map.Loaded(m) == null) continue;
                    Wearer[(squad, m)] = entity;
                    name = m;
                    break;
                }

                Worn[entity] = name;
                if (Plugin.CensusOn && _noted++ < 60) Plugin.Note($"squadmates: squad {squad} man {entity} {spec.Name}: {(name.Length == 0 ? "as the squad" : name)}");
            }

            return name.Length == 0 ? spec : pack.Map.Loaded(name) ?? spec;
        }

        static bool Squad(int entity, out int squad)
        {
            squad = -1;
            try
            {
                return KingArt.Entities.PuppetFactory.Instance.EntityService.TryGetTopEntity(entity, out squad) && squad >= 0;
            }
            catch
            {
                return false;
            }
        }
    }
}
