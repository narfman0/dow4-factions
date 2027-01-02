using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;

namespace DoW4Factions
{
    /// <summary>
    /// What the players' plugins tell each other in a private lobby, and what follows from it. No game types in here:
    /// tools/gate_check runs these rules outside the game. Gate.cs does the sending, reading and blocking.
    ///
    /// One line per player, sent once somebody has picked a pack:
    ///
    ///   2;0.7.0;3F9A1C07;-;5D20B7E4;27=dgu.4F2A9C01,29=-;28=tau.99887766
    ///   |  |     |       |  |        |                   packs loaded by an earlier battle of this session that nobody plays now (- = none)
    ///   |  |     |       |  |        the packs picked in the lobby: lobby number = pack id and a code of its tables; - = not installed here
    ///   |  |     |       |  code of the game's own unit data as another mod may have changed it (Fingerprint.cs); 00000000 = not readable
    ///   |  |     |       code of the [Test] settings in use and of hooks that could not be set (- = neither)
    ///   |  plugin version and a code of its DLL
    ///   protocol
    ///
    /// No name, no folder, nothing about the PC. What others send is only taken apart when it has exactly this form.
    /// </summary>
    internal static class GateRules
    {
        internal const string Key = "dow4factions";   // a word: the game reads a plain number as one of its own properties
        internal const string Protocol = "2";
        internal const string NoData = "00000000";
        const int Longest = 600;

        internal sealed class Entry
        {
            public int Number;
            /// <summary>null = this pack is not installed there.</summary>
            public string Id;
            public string Code;
            public override string ToString() => Id == null ? $"{Number}=-" : $"{Number}={Id}.{Code}";
        }

        internal sealed class Line
        {
            public string Proto = Protocol, Version, Build, Settings = "-", Data = NoData;
            public readonly List<Entry> Play = new List<Entry>();
            public readonly List<Entry> Left = new List<Entry>();
            public Entry For(int number) => Play.Find(e => e.Number == number);

            public override string ToString() => string.Join(";", Proto, Version, Build, Settings, Data, Join(Play), Join(Left));

            static string Join(List<Entry> l)
            {
                l.Sort((a, b) => a.Number.CompareTo(b.Number));
                return l.Count == 0 ? "-" : string.Join(",", l);
            }
        }

        // [0-9], not \d: that takes the digits of other scripts too, and int.Parse fails on them
        const string EntryForm = @"[0-9]{1,2}=(?:-|[a-z][a-z0-9]{1,7}\.[0-9A-F]{4,16})";
        static readonly Regex Form = new Regex(
            $@"\A([0-9]{{1,3}});([0-9A-Za-z.\-]{{1,16}});([0-9A-F]{{4,16}});(-|[0-9A-F]{{4,16}});([0-9A-F]{{8}});(-|{EntryForm}(?:,{EntryForm})*);(-|{EntryForm}(?:,{EntryForm})*)\z", RegexOptions.CultureInvariant);

        /// <summary>null = not a line of ours. A newer protocol gives a line with nothing but Proto.</summary>
        internal static Line Read(string text)
        {
            if (string.IsNullOrEmpty(text) || text.Length > Longest) return null;
            var m = Form.Match(text);
            if (!m.Success)
            {
                var p = Regex.Match(text, @"\A([0-9]{1,3});");
                return p.Success && p.Groups[1].Value != Protocol ? new Line { Proto = p.Groups[1].Value } : null;
            }

            var l = new Line { Proto = m.Groups[1].Value, Version = m.Groups[2].Value, Build = m.Groups[3].Value, Settings = m.Groups[4].Value, Data = m.Groups[5].Value };
            Take(m.Groups[6].Value, l.Play);
            Take(m.Groups[7].Value, l.Left);
            return l;
        }

        static void Take(string s, List<Entry> into)
        {
            if (s == "-") return;
            foreach (var part in s.Split(','))
            {
                int eq = part.IndexOf('='), dot = part.IndexOf('.');
                var e = new Entry { Number = int.Parse(part.Substring(0, eq), System.Globalization.CultureInfo.InvariantCulture) };
                if (dot > 0)
                {
                    e.Id = part.Substring(eq + 1, dot - eq - 1);
                    e.Code = part.Substring(dot + 1);
                }

                into.Add(e);
            }
        }

        internal sealed class Peer
        {
            public string Name;
            /// <summary>What the server passed on from him; null = nothing.</summary>
            public string Text;
            /// <summary>He has had time enough to answer.</summary>
            public bool Late;
        }

        internal enum State
        {
            /// <summary>No pack is picked: none of our business.</summary>
            Idle,
            Same,
            /// <summary>Somebody's answer is still to come.</summary>
            Waiting,
            Differs,
        }

        /// <param name="mine">this PC's line, made for the packs picked now</param>
        /// <param name="nameOf">a pack's name by its lobby number and id, null when that pack is not installed here</param>
        /// <param name="ownerOf">who picked that number, null when it is not known</param>
        /// <param name="passes">the server is known to pass such lines on</param>
        internal static State Compare(Line mine, IReadOnlyList<Peer> others, Func<int, string, string> nameOf, Func<int, string> ownerOf, bool passes, List<string> problems)
        {
            problems.Clear();
            if (mine == null || mine.Play.Count == 0) return State.Idle;
            foreach (var e in mine.Play)
                if (e.Id == null)
                    problems.Add(ownerOf(e.Number) is { } who ? Say.T("You do not have the faction that {0} picked, or not under the same number.", who) : Say.T("You do not have one of the factions picked in this lobby, or not under the same number."));

            if (mine.Data == NoData) problems.Add(Say.T("This PC could not read the game's unit data, so nobody knows whether another mod changed it here."));
            var waiting = new List<string>();
            var read = new List<(string name, Line line)>();
            foreach (var o in others)
            {
                var l = Read(o.Text);
                if (l == null)
                {
                    if (!o.Late) waiting.Add(Say.T("Waiting for the answer of {0}'s plugin.", o.Name));
                    else if (passes) problems.Add(Say.T("{0} does not have the DoW4 Factions plugin, has an old version of it, or has switched it off for online games.", o.Name));
                    else problems.Add(Say.T("{0} does not have the DoW4 Factions plugin, has an old version of it, or has switched it off for online games. (If that is not so, the game's server does not pass the check on.)", o.Name));
                    continue;
                }

                if (l.Proto != mine.Proto || l.Build != mine.Build)
                {
                    problems.Add(l.Version != null && l.Version != mine.Version ? Say.T("{0} has another version of the DoW4 Factions plugin: {1}, you have {2}.", o.Name, l.Version, mine.Version)
                        : l.Version != null ? Say.T("{0} has another build of the DoW4 Factions plugin (both are called {1}).", o.Name, mine.Version)
                        : Say.T("{0} has another version of the DoW4 Factions plugin than you.", o.Name));
                    continue;
                }

                if (l.Settings != mine.Settings) problems.Add(Say.T("{0} has other settings ([General] StockTransports or [Test]) for the DoW4 Factions plugin, or a part of it could not start there or here.", o.Name));
                if (l.Data == NoData) problems.Add(Say.T("{0}'s plugin could not read the game's unit data, so nobody knows whether another mod changed it there.", o.Name));
                else if (mine.Data != NoData && l.Data != mine.Data)
                    problems.Add(Say.T("{0}'s game has other unit data than yours: one of you has another mod that changes units, another version of it, or other settings for it (a balance mod, for example).", o.Name));
                bool stale = false;
                foreach (var e in mine.Play)
                {
                    var t = l.For(e.Number);
                    if (t == null) stale = true;
                    else if (e.Id == null) continue;   // said above
                    else if (t.Id != e.Id) problems.Add(t.Id == null ? Say.T("{0} does not have {1}.", o.Name, nameOf(e.Number, e.Id) ?? e.Id) : Say.T("{0} does not have {1}, but another faction under its number.", o.Name, nameOf(e.Number, e.Id) ?? e.Id));
                    else if (t.Code != e.Code) problems.Add(Say.T("{0} has another version of {1}.", o.Name, nameOf(e.Number, e.Id) ?? e.Id));
                }

                if (stale && !o.Late) waiting.Add(Say.T("Waiting for the answer of {0}'s plugin.", o.Name));
                else if (stale) problems.Add(Say.T("{0}'s plugin has not answered for every faction picked here.", o.Name));
                read.Add((o.Name, l));
            }

            // Packs left from an earlier battle change the checksums, but not when everybody has the same ones left.
            var common = new HashSet<string>(Names(mine));
            foreach (var (_, l) in read) common.IntersectWith(Names(l));
            Restart(null, mine);
            if (waiting.Count == 0 || problems.Count > 0)
                foreach (var (name, l) in read) Restart(name, l);

            void Restart(string who, Line l)
            {
                var names = new List<string>();
                foreach (var e in l.Left)
                    if (!common.Contains(e.ToString())) names.Add(nameOf(e.Number, e.Id) ?? e.Id ?? Say.Word("another faction"));
                if (names.Count == 0) return;
                var played = string.Join(", ", names);
                problems.Add(who == null ? Say.T("You have to restart the game first: {0} was already played in this session.", played) : Say.T("{0} has to restart the game first: {1} was already played there.", who, played));
            }

            if (problems.Count > 0) return State.Differs;
            problems.AddRange(waiting);
            return waiting.Count > 0 ? State.Waiting : State.Same;
        }

        static IEnumerable<string> Names(Line l)
        {
            foreach (var e in l.Left) yield return e.ToString();
        }
    }
}
