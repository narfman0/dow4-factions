namespace DoW4Factions
{
    /// <summary>Which mesh of a model with "levels" is shown (Levels.cs). No game types in here: tools/levels_check.sh tries it without the game.</summary>
    internal static class LevelRules
    {
        /// <summary>A coarser mesh comes only when the model has become this much smaller than where the finer one came.</summary>
        internal const float Slack = 0.85f;

        /// <summary>bounds[i] = share of the screen's height at which step i (0 = the nearest) gives way to step i + 1. now = the step shown, share = the model's.</summary>
        internal static int Pick(float[] bounds, int now, float share)
        {
            while (now > 0 && share >= bounds[now - 1]) now--;
            while (now < bounds.Length && share < bounds[now] * Slack) now++;
            return now;
        }
    }
}
