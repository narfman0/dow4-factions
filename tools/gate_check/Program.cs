// The rules of the lobby gate (plugin/GateRules.cs) with made-up players, without the game: tools/gate_check.sh
using System;
using System.Collections.Generic;
using DoW4Factions;
using State = DoW4Factions.GateRules.State;

static class Program
{
    // Death Guard and Dark Eldar are picked; Tau is a pack played earlier
    const string Mine = "2;0.5.0;3F9A1C07;-;5D20B7E4;17=dgu.4F2A9C01,29=dke.11223344;-";
    static readonly Dictionary<int, (string Id, string Name)> Installed = new() { [17] = ("dgu", "Death Guard"), [29] = ("dke", "Dark Eldar"), [28] = ("tau", "Tau") };
    static int _run, _bad;

    static void Case(string what, string mine, string[] others, State want, string says = null, string not = null, bool late = true, bool passes = true)
    {
        var peers = new List<GateRules.Peer>();
        for (int i = 0; i < others.Length; i++) peers.Add(new GateRules.Peer { Name = i == 0 ? "Alex" : "Kim", Text = others[i], Late = late });
        var problems = new List<string>();
        var line = GateRules.Read(mine) ?? throw new Exception("own line not readable: " + mine);
        var got = GateRules.Compare(line, peers, (n, id) => Installed.TryGetValue(n, out var s) && s.Id == id ? s.Name : null, n => n == 27 ? "Alex" : null, passes, problems);
        var text = string.Join(" / ", problems);
        bool ok = got == want && (says == null ? problems.Count == 0 : text.Contains(says)) && (not == null || !text.Contains(not));
        _run++;
        if (!ok) _bad++;
        Console.WriteLine($"{(ok ? "ok  " : "FAIL")} {what}: {got}{(text.Length > 0 ? " | " + text : "")}{(ok ? "" : $"   (wanted {want}, \"{says}\")")}");
    }

    static void Reads(string what, string text, bool want)
    {
        bool got = GateRules.Read(text) is { Build: not null };
        _run++;
        if (got != want) _bad++;
        Console.WriteLine($"{(got == want ? "ok  " : "FAIL")} read {what}: {got}");
    }

    static string With(string from, string to) => Mine.Replace(from, to);

    static int Main()
    {
        Case("both the same", Mine, new[] { Mine }, State.Same);
        Case("alone in the lobby", Mine, new string[0], State.Same);
        Case("nobody picked a pack", "2;0.5.0;3F9A1C07;-;5D20B7E4;-;-", new string[] { null }, State.Idle);
        Case("another version of a pack", Mine, new[] { With("4F2A9C01", "00000000") }, State.Differs, "Alex has another version of Death Guard.", "Dark Eldar");
        Case("a pack missing there", Mine, new[] { With("29=dke.11223344", "29=-") }, State.Differs, "Alex does not have Dark Eldar.");
        Case("another pack under the number", Mine, new[] { With("29=dke.11223344", "29=xyz.11223344") }, State.Differs, "Alex does not have Dark Eldar, but another faction under its number.");
        Case("a pack missing here", "2;0.5.0;3F9A1C07;-;5D20B7E4;27=-;-", new[] { "2;0.5.0;3F9A1C07;-;5D20B7E4;27=sob.AABBCCDD;-" }, State.Differs, "You do not have the faction that Alex picked");
        Case("older plugin", Mine, new[] { With("0.5.0;3F9A1C07", "0.4.6;00000000") }, State.Differs, "another version of the DoW4 Factions plugin: 0.4.6, you have 0.5.0", "Death Guard");
        Case("another build of the same version", Mine, new[] { With("3F9A1C07", "00000000") }, State.Differs, "another build");
        Case("a newer protocol", Mine, new[] { "3;something;else" }, State.Differs, "another version of the DoW4 Factions plugin than you");
        Case("other test settings", Mine, new[] { With(";-;5D20", ";ABCD1234;5D20") }, State.Differs, "other settings (");
        Case("other unit data", Mine, new[] { With("5D20B7E4", "5D20B7E5") }, State.Differs, "Alex's game has other unit data than yours", "another version of Death Guard");
        Case("other unit data and another version of a pack", Mine, new[] { With("5D20B7E4;17=dgu.4F2A9C01", "5D20B7E5;17=dgu.00000000") }, State.Differs, "other settings for it (a balance mod, for example). / Alex has another version of Death Guard.");
        Case("unit data not readable there", Mine, new[] { With("5D20B7E4", "00000000") }, State.Differs, "Alex's plugin could not read the game's unit data", "than yours");
        Case("unit data not readable here", With("5D20B7E4", "00000000"), new[] { Mine }, State.Differs, "This PC could not read the game's unit data", "Alex");
        Case("the line of 0.6.0", Mine, new[] { "1;0.6.0;2CAFE539;-;17=dgu.4F2A9C01,29=dke.11223344;-" }, State.Differs, "Alex has another version of the DoW4 Factions plugin than you");
        Case("no plugin, just joined", Mine, new string[] { null }, State.Waiting, "Waiting for the answer of Alex's plugin.", late: false);
        Case("no plugin", Mine, new string[] { null }, State.Differs, "Alex does not have the DoW4 Factions plugin", "does not pass");
        Case("no plugin, or a server that keeps the line", Mine, new string[] { null }, State.Differs, "the game's server does not pass the check on", passes: false);
        Case("rubbish instead of a line", Mine, new[] { "<size=900>hello" }, State.Differs, "Alex does not have the DoW4 Factions plugin", "<size");
        Case("the line taken back", Mine, new[] { "-" }, State.Differs, "Alex does not have the DoW4 Factions plugin");
        Case("not answered yet for a new pick", Mine, new[] { With(",29=dke.11223344", "") }, State.Waiting, "Waiting", late: false);
        Case("never answered for a new pick", Mine, new[] { With(",29=dke.11223344", "") }, State.Differs, "has not answered");
        Case("played another pack before", Mine, new[] { Mine[..^1] + "28=tau.99887766" }, State.Differs, "Alex has to restart the game first: Tau was already played there.", "You have");
        Case("I played another pack before", Mine[..^1] + "28=tau.99887766", new[] { Mine }, State.Differs, "You have to restart the game first: Tau was already played in this session.", "Alex");
        Case("played a pack before that is not installed here", Mine, new[] { Mine[..^1] + "28=xyz.99887766" }, State.Differs, "restart the game first: xyz", "Tau");
        Case("all played the same before", Mine[..^1] + "28=tau.99887766", new[] { Mine[..^1] + "28=tau.99887766" }, State.Same);
        Case("the same pack before, another version", Mine[..^1] + "28=tau.99887766", new[] { Mine[..^1] + "28=tau.00000000" }, State.Differs, "restart");
        Case("three players, two of them wrong", Mine, new[] { With("4F2A9C01", "00000000"), null }, State.Differs, "Alex has another version of Death Guard. / Kim does not have");
        Case("three players, one still to answer", Mine, new[] { Mine, null }, State.Waiting, "Kim", late: false);
        Case("a difference counts before the last answer", Mine, new[] { With("4F2A9C01", "00000000"), null }, State.Differs, "Alex has another version", late: false);

        Reads("a full line", Mine[..^1] + "28=tau.99887766", true);
        Reads("a line without the unit data", With("5D20B7E4;", ""), false);
        Reads("nothing", null, false);
        Reads("an empty line", "", false);
        Reads("a line with a line break", Mine + "\n", false);
        Reads("a line that is far too long", "2;0.5.0;3F9A1C07;-;5D20B7E4;" + string.Join(",", System.Linq.Enumerable.Repeat("17=dgu.4F2A9C01", 60)) + ";-", false);
        Reads("a number of three digits", With("17=", "170="), false);
        Reads("a pack id with a sign", With("dgu", "d<u"), false);

        Reads("a number in other digits", With("17=", "1\u0667="), false);
        Reads("a protocol in other digits", "\u0662" + Mine[1..], false);
        Case("other digits instead of a number", Mine, new[] { With("17=", "1\u0667=") }, State.Differs, "Alex does not have the DoW4 Factions plugin");

        // written and read again, sorted by number
        var l = GateRules.Read("2;0.5.0;3F9A1C07;-;5D20B7E4;29=dke.11223344,17=dgu.4F2A9C01;-");
        _run++;
        if (l.ToString() != Mine) _bad++;
        Console.WriteLine($"{(l.ToString() == Mine ? "ok  " : "FAIL")} write: {l}");
        Console.WriteLine($"{_run} checks, {_bad} failed");
        return _bad == 0 ? 0 : 1;
    }
}
