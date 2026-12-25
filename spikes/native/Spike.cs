using System;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.Injection;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.HypEcs;
using KingArt.BattleLib.Messages.Public;
using KingArt.BattleLib.Public;
using KingArt.BattleLib.Public.Resources.FactionResourceBrokers;
using KingArt.BattleLib.Public.Stats;
using KingArt.BattleLib.Resources;
using KingArt.Serialization;

namespace DoW4NativeSpike
{
    /// <summary>
    /// Probe: can the game run classes of ours as if they were its own?
    ///  broker=1  a resource broker class of ours (subclass of the game's abstract broker) replaces slot N's broker
    ///  res8=1    that broker stores a resource under a ResourceType value the game does not know (8)
    ///  tag=1     a component type of ours is registered in the sim's type table and handed out as a faction tag
    /// Flags come from BepInEx/nativespike/flags.txt (key=value lines); without that file the plugin does nothing.
    /// </summary>
    [BepInPlugin("narfman0.dow4.nativespike", "DoW4 Native Spike", "0.0.1")]
    public sealed class Plugin : BasePlugin
    {
        internal static string Dir, LogPath;
        internal static readonly Dictionary<string, string> Flags = new Dictionary<string, string>();
        static readonly object Gate = new object();

        internal static bool On(string k) => Flags.TryGetValue(k, out var v) && v == "1";
        internal static int Int(string k, int d) => Flags.TryGetValue(k, out var v) && int.TryParse(v, out var i) ? i : d;

        internal static void Note(string s)
        {
            lock (Gate)
            {
                try { File.AppendAllText(LogPath, $"{DateTime.Now:HH:mm:ss.fff} [t{Environment.CurrentManagedThreadId}] {s}\n"); } catch { }
            }
        }

        public override void Load()
        {
            Dir = Path.Combine(Paths.BepInExRootPath, "nativespike");
            LogPath = Path.Combine(Dir, "spike.log");
            var flags = Path.Combine(Dir, "flags.txt");
            if (!File.Exists(flags)) return;
            foreach (var line in File.ReadAllLines(flags))
            {
                var i = line.IndexOf('=');
                if (i > 0) Flags[line.Substring(0, i).Trim()] = line.Substring(i + 1).Trim();
            }
            try { File.Delete(LogPath); } catch { }
            Note("flags: " + string.Join(" ", Flags));
            var h = new Harmony("narfman0.dow4.nativespike");
            if (On("broker"))
            {
                try
                {
                    ClassInjector.RegisterTypeInIl2Cpp<SpikeBroker>();
                    Note("injected SpikeBroker: " + Il2CppType.Of<SpikeBroker>().AssemblyQualifiedName);
                    h.Patch(AccessTools.Method(typeof(ResourceSystem), "CreateFactionBroker"), postfix: new HarmonyMethod(typeof(Plugin), nameof(Broker)));
                    Note("hooked ResourceSystem.CreateFactionBroker");
                }
                catch (Exception e) { Note("broker setup failed: " + e); }
            }
            if (On("tag"))
            {
                try
                {
                    ClassInjector.RegisterTypeInIl2Cpp<Faction_Spike>(new RegisterTypeOptions
                    {
                        Interfaces = new Il2CppInterfaceCollection(new[] { typeof(IComponent), typeof(IGameTag), typeof(IGameplayTag) })
                    });
                    Note("injected Faction_Spike: " + Il2CppType.Of<Faction_Spike>().AssemblyQualifiedName);
                    h.Patch(AccessTools.Method(typeof(StatsSystem), "ResolveFactionTagType"), postfix: new HarmonyMethod(typeof(Plugin), nameof(Tag)));
                    Note("hooked StatsSystem.ResolveFactionTagType");
                }
                catch (Exception e) { Note("tag setup failed: " + e); }
            }
        }

        public static void Broker(Faction faction, BattleSlotId battleSlotId, ref AbstractFactionResourceBroker __result)
        {
            try
            {
                Note($"CreateFactionBroker({faction}, slot {(int)battleSlotId}) -> {__result?.GetIl2CppType()?.Name}");
                if ((int)battleSlotId != Int("slot", 2)) return;
                __result = new SpikeBroker(battleSlotId, faction);
                Note($"  slot {(int)battleSlotId}: replaced with {__result.GetIl2CppType().FullName}");
            }
            catch (Exception e) { Note("broker swap failed: " + e); }
        }

        static bool _tagRegistered;
        static int _tagCalls;
        static Il2CppSystem.Type _tagType;

        public static void Tag(Faction faction, ref Il2CppSystem.Type __result)
        {
            try
            {
                if ((int)faction != Int("tagFaction", 2)) return;
                if (!_tagRegistered)
                {
                    _tagRegistered = true;
                    _tagType = Il2CppType.Of<Faction_Spike>();
                    var map = TypeIdConverter.TypeIdAssigner._typeToIdMap;
                    ushort max = 0;
                    foreach (var kv in map) if (kv.Value > max) max = kv.Value;
                    Note($"type table: {map.Count} types, highest id {max}, registrationComplete {TypeIdConverter.TypeIdAssigner._registrationComplete}; stock tag for {faction} = {__result?.FullName} id {TypeIdConverter.TypeIdAssigner.GetId(__result)}");
                    bool was = TypeIdConverter.TypeIdAssigner._registrationComplete;
                    try
                    {
                        TypeIdConverter.TypeIdAssigner.Register(_tagType, (ushort)(max + 1));
                    }
                    catch (Exception e)
                    {
                        Note("Register refused (" + e.Message + "); reopening registration");
                        TypeIdConverter.TypeIdAssigner._registrationComplete = false;
                        TypeIdConverter.TypeIdAssigner.Register(_tagType, (ushort)(max + 1));
                        TypeIdConverter.TypeIdAssigner._registrationComplete = was;
                    }
                    Note($"registered Faction_Spike as id {TypeIdConverter.TypeIdAssigner.GetId(_tagType)}; table now {map.Count}");
                }
                __result = _tagType;
                if (_tagCalls++ < 5) Note($"ResolveFactionTagType({faction}) -> Faction_Spike");
            }
            catch (Exception e) { Note("tag hook failed: " + e); _tagType = null; }
        }

        internal static int TagCalls => _tagCalls;
    }

    /// <summary>Our own resource broker: a real IL2CPP class deriving from the game's abstract broker.</summary>
    public class SpikeBroker : AbstractFactionResourceBroker
    {
        public SpikeBroker(IntPtr ptr) : base(ptr) { }

        public SpikeBroker(BattleSlotId slot, Faction faction) : base(ClassInjector.DerivedConstructorPointer<SpikeBroker>())
        {
            ClassInjector.DerivedConstructorBody(this);
            BattleSlotId = slot;
            _faction = faction;
        }

        Faction _faction;
        int _plan, _messages, _finalize, _errors;
        DateTime _first;

        public override void Plan()
        {
            try
            {
                if (_plan++ == 0) { _first = DateTime.Now; Plugin.Note($"SpikeBroker.Plan first call, slot {(int)BattleSlotId} faction {_faction}, tick {TickNo()}"); }
                if (_plan % 100 != 0) return;
                var rs = Battle.ResourceSystem;
                var slot = BattleSlotId;
                string s = $"SpikeBroker slot {(int)slot}: Plan x{_plan} HandleMessages x{_messages} FinalizeTick x{_finalize} in {(DateTime.Now - _first).TotalSeconds:0.0}s tick {TickNo()} (tag calls {Plugin.TagCalls})";
                // our own income rule on a stock resource slot
                rs.GrantResource(slot, ResourceType.Waaagh, ResourceChangeReason.Kill, 0.5f, false, -1, default);
                s += $" | Waaagh {rs.GetResource(slot, ResourceType.Waaagh):0.0}";
                if (Plugin.On("res8"))
                {
                    try
                    {
                        var t = (ResourceType)8;
                        rs.GrantResource(slot, t, ResourceChangeReason.Kill, 2.5f, false, -1, default);
                        s += $" | type8 {rs.GetResource(slot, t):0.0} limit {rs.GetResourceLimit(slot, t):0.0}";
                        if (_plan % 300 == 0)
                        {
                            bool can = rs.CanPayResource(slot, new ResourceCost { TypeOfResource = t, Amount = 1f }, default);
                            rs.PayResource(slot, t, ResourceChangeReason.Kill, 1f, false, -1, default);
                            s += $" canPay {can} afterPay {rs.GetResource(slot, t):0.0}";
                        }
                    }
                    catch (Exception e) { if (_errors++ < 4) s += " | type8 FAILED: " + e.Message.Split('\n')[0]; }
                }
                Plugin.Note(s);
            }
            catch (Exception e) { if (_errors++ < 4) Plugin.Note("Plan failed: " + e); }
        }

        static int TickNo()
        {
            try { return Battle.Instance != null ? Battle.Instance.CurrentTick : -1; } catch { return -2; }
        }

        public override void HandleMessages() { _messages++; }
        public override void FinalizeTick() { _finalize++; }
        public override void Serialize(ISavegameWriter writer) { Plugin.Note("SpikeBroker.Serialize"); }
        public override void Deserialize(ISavegameReader reader) { Plugin.Note("SpikeBroker.Deserialize"); }
    }

    /// <summary>Our own faction tag (the game's are empty structs; injection only makes classes).</summary>
    public class Faction_Spike : Il2CppSystem.Object
    {
        public Faction_Spike(IntPtr ptr) : base(ptr) { }
        public Faction_Spike() : base(ClassInjector.DerivedConstructorPointer<Faction_Spike>()) { ClassInjector.DerivedConstructorBody(this); }
    }
}
