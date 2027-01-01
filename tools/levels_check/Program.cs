// Which mesh of a model with "levels" is shown (plugin/LevelRules.cs), without the game: tools/levels_check.sh
using System;
using System.Linq;
using DoW4Factions;

static class Program
{
    static int _bad;

    static void Case(string what, float[] bounds, int start, float[] shares, string want)
    {
        int now = start;
        var got = string.Join(" ", shares.Select(s => now = LevelRules.Pick(bounds, now, s)));
        if (got != want) _bad++;
        Console.WriteLine($"{(got == want ? "ok  " : "FAIL")} {what}: {got}{(got == want ? "" : "   (wanted " + want + ")")}");
    }

    static int Main()
    {
        float[] near = { 0.08f }, three = { 0.08f, 0.02f }, five = { 0.2f, 0.08f, 0.02f, 0.01f };
        Case("far away the model's own mesh", near, 1, new[] { 0.01f, 0.05f, 0.0799f }, "1 1 1");
        Case("zooming in and out again", near, 1, new[] { 0.05f, 0.08f, 0.3f, 0.07f, 0.0679f, 0.05f }, "1 0 0 0 1 1");
        Case("trembling at the border changes once", near, 1, new[] { 0.079f, 0.081f, 0.079f, 0.081f, 0.078f, 0.082f }, "1 0 0 0 0 0");
        Case("trembling where it goes back changes once", near, 0, new[] { 0.069f, 0.067f, 0.069f, 0.067f, 0.075f }, "0 1 1 1 1");
        Case("a denser and a thinner one", three, 1, new[] { 0.5f, 0.03f, 0.018f, 0.016f, 0.019f, 0.02f, 0.09f }, "0 1 1 2 2 1 0");
        Case("a jump over several steps at once", five, 2, new[] { 0.5f, 0.001f, 0.5f, 0.05f }, "0 4 0 2");
        Case("no other levels", Array.Empty<float>(), 0, new[] { 0.5f, 0.001f }, "0 0");
        Console.WriteLine(_bad == 0 ? "all right" : _bad + " wrong");
        return _bad == 0 ? 0 : 1;
    }
}
