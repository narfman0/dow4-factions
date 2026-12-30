using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib.Util;

namespace DoW4Factions
{
    /// <summary>
    /// units.json "spacing": where the escort of a commander stands when the squad appears. A unit that is a vehicle with models beside it
    /// (the Skitarii Marshal, the only one) puts the models in a ring around the middle and the vehicle into the middle, without a look
    /// at the vehicle's size: 1.2 m, right for a man, inside a battlesuit. On the first steps they fall back to 2.9 m or more by
    /// themselves and stay there, so only the ring is widened. The squad's own spacing (BodyToSpacing) stays the donor's: a larger one
    /// was tried and trails the escort 5 to 7 m behind him, slows him down and keeps him out of narrow corners (docs/requests.md).
    /// </summary>
    internal static class Escort
    {
        /// <summary>Escort model id -> how many times wider its ring is. Filled while the units are copied, read by the simulation.</summary>
        static readonly Dictionary<string, float> Ring = new Dictionary<string, float>(StringComparer.Ordinal);

        internal static void Add(string model, float times, List<string> log)
        {
            Ring[model] = times;
            log.Add($"{model} appears x{times:0.##} farther from him");
        }

        internal static void Install(Harmony h)
        {
            try
            {
                h.Patch(AccessTools.Method(typeof(SpawnUtil), "GetAverageModelSpawnParameters"), postfix: new HarmonyMethod(typeof(Escort), nameof(Widen)));
                Plugin.Note("hooked SpawnUtil.GetAverageModelSpawnParameters (escorts)");
            }
            catch (Exception e)
            {
                Plugin.Note("escort: could not hook SpawnUtil.GetAverageModelSpawnParameters, escorts appear inside their commander: " + e.Message);
            }
        }

        /// <summary>Simulation: the average spacing of the models about to appear.</summary>
        public static void Widen(Il2CppSystem.Collections.Generic.List<string> __0, ref float __2)
        {
            if (Ring.Count > 0 && __0 != null && __0.Count > 0 && Ring.TryGetValue(__0[0], out float times)) __2 *= times;
        }
    }
}
