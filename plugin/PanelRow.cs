using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using HarmonyLib;
using KingArt.BattleLib.Data;
using KingArt.Data;
using KingArt.UI.DataBindingItems.InGameHud.Upgrades;
using KingArt.Ui.Public.MVVM;
using UnityEngine;
using UnityEngine.UI;

namespace DoW4Factions
{
    /// <summary>
    /// The WARGEAR row of the unit panel, and the row under it for a commander who has joined the squad (docs/unit-panel.md).
    /// The game makes a button for a unit's first five upgrade slots and leaves the rest out; the row is as wide as five
    /// buttons and a squad leader's slot takes two, so a fifth button can already lie over the stance buttons. No unit of the game's own
    /// skirmish gets that far, packs do: "give" adds slots. Here the game makes up to ten buttons, and a row that is
    /// too wide is drawn smaller as a whole: every button at the same scale, so that the row ends where it always did.
    /// A row of five places or fewer is not touched.
    /// </summary>
    internal static class PanelRow
    {
        const byte Stock = 5, Most = 10;   // the game has hotkeys for ten slots: F G H J K, then the same with Ctrl
        const float Pad = 10f, Gap = 10f, Button = 120f, Width = 670f;
        const string Path = "EntityContextMenu/Modules/NewActionGrid/UpgradesContainer/";

        sealed class Row
        {
            public string Name;
            public Transform T;
            public HorizontalLayoutGroup Group;
            public ListBinding List;
            public IntPtr ListAt;
            public float Scale = 1f;
        }

        static readonly List<Row> Rows = new List<Row>();
        static readonly HashSet<string> Said = new HashSet<string>(StringComparer.Ordinal);
        static float _next;
        static int _errors;

        internal static void Install(Harmony h)
        {
            try
            {
                Lift();
                h.Patch(AccessTools.Method(typeof(UpgradeSlotSection), "SetSlot"), prefix: new HarmonyMethod(typeof(PanelRow), nameof(Slot)));
                h.Patch(AccessTools.Method(typeof(ListBinding), "FinalizeLayout"), prefix: new HarmonyMethod(typeof(PanelRow), nameof(Filled)));
            }
            catch (Exception e)
            {
                Plugin.Note("unit panel: a sixth place may be missing or lie over a stance button: " + e.Message);
            }
        }

        // ---- more than five ----

        [DllImport("kernel32")]
        static extern bool VirtualProtect(IntPtr at, UIntPtr size, uint how, out uint was);

        [DllImport("kernel32")]
        static extern IntPtr GetCurrentProcess();

        [DllImport("kernel32")]
        static extern bool FlushInstructionCache(IntPtr process, IntPtr at, UIntPtr size);

        /// <summary>
        /// UpgradeSlotSection.SetUpgradeSlotsForEntity walks the unit's slots and stops when it has five buttons. That number is
        /// in the middle of a compiled method, out of reach of a hook, so it is changed in memory: "cmp dword ptr [rcx+20h], 5; jge".
        /// Only when these bytes are there exactly once, else another build of the game is running and nothing is touched.
        /// </summary>
        static unsafe void Lift()
        {
            var type = typeof(UpgradeSlotSection._SetUpgradeSlotsForEntity_d__35);
            System.Runtime.CompilerServices.RuntimeHelpers.RunClassConstructor(type.TypeHandle);
            FieldInfo field = null;
            foreach (var f in type.GetFields(BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public))
                if (f.Name.StartsWith("NativeMethodInfoPtr_MoveNext", StringComparison.Ordinal)) field = f;
            var info = field == null ? IntPtr.Zero : (IntPtr)field.GetValue(null);
            if (info == IntPtr.Zero) throw new Exception("the method that fills the row is not there");
            var code = *(byte**)info;   // the first field of a MethodInfo: where its code begins
            byte[] want = { 0x83, 0x79, 0x20, Stock, 0x0F, 0x8D };
            int hits = 0, at = 0;
            for (int i = 0; i < 0xC00; i++)
            {
                int k = 0;
                while (k < want.Length && code[i + k] == want[k]) k++;
                if (k < want.Length) continue;
                hits++;
                at = i;
            }

            if (hits != 1) throw new Exception($"the limit of {Stock} was found {hits} times: the game's code is another one");
            var number = (IntPtr)(code + at + 3);
            if (!VirtualProtect(number, (UIntPtr)1, 0x40, out var was)) throw new Exception("the game's code cannot be written");
            *(byte*)number = Most;
            VirtualProtect(number, (UIntPtr)1, was, out _);
            FlushInstructionCache(GetCurrentProcess(), number, (UIntPtr)1);
            Plugin.Note($"unit panel: the row takes {Most} slots instead of {Stock} (code + 0x{at:X})");
        }

        /// <summary>
        /// The slots of a commander who has joined count from the sixth hotkey on, whatever the squad has. So the squad's own
        /// sixth goes without one as long as he is there; the button can be clicked.
        /// </summary>
        public static void Slot(UpgradeSlotSection __instance, ref bool __2, int __5)
        {
            if (PlayerOrders.On) _filled = __instance;
            if (__5 < Stock || !__2) return;
            var module = __instance._upgradeModuleViewModel;
            if (module != null && module.HasAttachUnit && module.MainUpgradeSection?.Pointer == __instance.Pointer) __2 = false;
        }

        /// <summary>Test: the section the game filled last.</summary>
        static UpgradeSlotSection _filled;

        /// <summary>Test (the orders "shot" and "menu"): the buttons as the game lists them, and as they stand in the row: slot, left edge, lower
        /// edge above the row's, height (more than 120: its options are open above it), scale.</summary>
        internal static void Tell(string name)
        {
            var module = _filled?._upgradeModuleViewModel;
            if (module == null || Rows.Count == 0) return;
            foreach (var (row, section) in new[] { (Rows[0], module.MainUpgradeSection), (Rows[Rows.Count - 1], module.SecondaryUpgradeSection) })
            {
                var items = new List<string>();
                for (int i = 0; i < section.UpgradeSlotItems.Count; i++)
                {
                    var slot = section.UpgradeSlotItems[i].TryCast<IUpgradeSlotViewModel>()?.UpgradeSlotActor;
                    items.Add(slot == null ? "-" : $"{slot.Id}:{slot.SlotTag}={slot.SlottedUpgrade}");
                }

                var stand = new List<string>();
                var box = row.T.Cast<RectTransform>().rect;
                for (int i = 0; i < row.T.childCount; i++)
                {
                    var c = row.T.GetChild(i).Cast<RectTransform>();
                    if (!Counts(c)) continue;
                    var tag = "?";
                    foreach (var pair in row.List.Views)
                        if (pair.Value != null && pair.Value.transform.Pointer == c.Pointer)
                            tag = pair.Key.TryCast<IUpgradeSlotViewModel>()?.UpgradeSlotActor?.Id.ToString() ?? "-";
                    stand.Add($"{tag}@{c.anchoredPosition.x:0} low {c.localPosition.y + c.rect.yMin * c.localScale.y - box.yMin:0} high {c.rect.height:0} x{c.localScale.x:0.00}");
                }

                Plugin.Note($"unit panel at {name}: {row.Name}, {box.height:0} high: {string.Join(", ", items)} | {string.Join(", ", stand)}");
            }
        }

        // ---- the width ----

        /// <summary>The game has put the buttons into a list of its HUD and marks it for layout: the scale has to be right by now.</summary>
        public static void Filled(ListBinding __instance)
        {
            var p = __instance.Pointer;
            foreach (var r in Rows)
                if (r.ListAt == p) Fit(r);
        }

        /// <summary>Every frame: a button may come or go without the list being filled anew.</summary>
        internal static void Tick()
        {
            if (Lobby.CurrentGame == null || Packs.Local == null)
            {
                Rows.Clear();
                return;
            }

            if (Rows.Count > 0 && Rows[0].T == null) Rows.Clear();   // another battle, another HUD
            if (Rows.Count == 0)
            {
                if (Time.realtimeSinceStartup < _next) return;
                _next = Time.realtimeSinceStartup + 1f;
                Find();
                return;
            }

            foreach (var r in Rows)
                if (r.T.gameObject.activeInHierarchy) Fit(r);
        }

        static void Find()
        {
            var hud = GameObject.Find(Packs.Local.Hud?.Root ?? HudSkin.DefaultRoot(Packs.Local.Donor));
            if (hud == null) return;
            foreach (var name in new[] { "PRIMARY", "ATTACHED" })
            {
                var t = hud.transform.Find($"{Path}{name}_UpgradeSlotsSection_Container/{name}_UpgradeSlotsSection");
                var group = t?.GetComponent<HorizontalLayoutGroup>();
                var list = t?.GetComponent<ListBinding>();
                if (group == null || list == null)
                {
                    if (Said.Add(name)) Plugin.Note($"unit panel: {hud.name} has no row {name}");
                    continue;
                }

                Rows.Add(new Row { Name = name == "PRIMARY" ? "the unit's row" : "the commander's row", T = t, Group = group, List = list, ListAt = list.Pointer });
            }
        }

        static void Fit(Row r)
        {
            try
            {
                float sum = 0f;
                int n = 0, all = r.T.childCount;
                for (int i = 0; i < all; i++)
                {
                    var c = r.T.GetChild(i);
                    if (!Counts(c)) continue;
                    sum += c.Cast<RectTransform>().sizeDelta.x;
                    n++;
                }

                float full = sum + (n - 1) * Gap, s = n == 0 || full <= Width - 2 * Pad + 0.5f ? 1f : (Width - 2 * Pad) / full;
                if (s < 1f) Sort(r);
                if (s == 1f && r.Scale == 1f) return;
                bool changed = s != r.Scale;
                for (int i = 0; i < all; i++)
                {
                    var c = r.T.GetChild(i);
                    if (Math.Abs(c.localScale.x - s) < 0.001f) continue;
                    c.localScale = new Vector3(s, s, 1f);
                    changed = true;
                }

                if (!changed) return;
                r.Scale = s;
                // Only the width is told to the layout group. The buttons stand on the row's lower edge and grow upwards, so their scale moves
                // nothing there; told of it, Unity lets a button that is lower than the row sink by (1 - s) of the difference: with
                // the wargear menu open, all that have no options above them (HorizontalOrVerticalLayoutGroup.SetChildrenAlongAxis).
                r.Group.childScaleWidth = s < 1f;
                r.Group.spacing = Gap * s;
                int low = (int)Math.Round(Pad + Button * (1f - s) / 2f);   // smaller buttons stand in the middle of the row
                r.Group.padding.bottom = low;
                r.Group.padding.top = (int)(2 * Pad) - low;                // together as before: the row asks for the height it always had
                LayoutRebuilder.MarkLayoutForRebuild(r.T.Cast<RectTransform>());
                var line = $"unit panel: {r.Name}, {n} buttons on {Math.Round((full + Gap) / (Button + Gap))} places, drawn at {s:0.00}";
                if (Said.Add(line)) Plugin.Note(line);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("unit panel: " + e.Message);
            }
        }

        /// <summary>The buttons stand as the game's list has them. It moves them itself, one by one while others still come and go, and
        /// in a row of six the last two could end up changed over.</summary>
        static void Sort(Row r)
        {
            var items = r.List.ItemsSourceList;
            var views = r.List.Views;
            if (items == null || views == null) return;
            int n = items.Cast<Il2CppSystem.Collections.ICollection>().Count, at = 0;
            string was = null;
            for (int i = 0; i < n; i++)
            {
                var item = items[i];
                if (item == null || !views.TryGetValue(item, out var view) || view == null) continue;
                var t = view.transform;
                if (t.parent?.Pointer != r.T.Pointer) continue;
                if (t.GetSiblingIndex() != at)
                {
                    was ??= $"{i} stood at {t.GetSiblingIndex()}, not {at}, of {r.T.childCount}";
                    t.SetSiblingIndex(at);
                }

                at++;
            }

            if (was != null && _sorted++ < 20) Plugin.Note($"unit panel: {r.Name} put in order: button {was}");
        }

        static int _sorted;

        /// <summary>What the layout group itself counts.</summary>
        static bool Counts(Transform c)
        {
            if (!c.gameObject.activeSelf) return false;
            var e = c.GetComponent<LayoutElement>();
            return e == null || !e.enabled || !e.ignoreLayout;
        }

        // ---- how many a unit has ----

        /// <summary>The places a unit's slots take in the row, bought or not, as SetSlot deals them out.</summary>
        static int Places(UnitData u, out string kinds)
        {
            int n = 0;
            var list = new List<string>();
            var pairs = new HashSet<string>(StringComparer.Ordinal);
            foreach (var sys in Units.Find<UpgradeSlotsData>(u.UnitySystemData))
            {
                if (sys.UpgradeSlots?._list == null) continue;
                foreach (var slot in sys.UpgradeSlots._list)
                {
                    if (slot == null) continue;
                    list.Add(slot.SlotTag + ":" + slot.SlotType);
                    if (slot.SlotType == UpgradeSlotType.AttachBuff) continue;                 // what a commander gives his squad: no button
                    if (slot.SlotType == UpgradeSlotType.Loadout) n += 2;                      // a squad leader and what he brings
                    else if (slot.SlotType != UpgradeSlotType.Double) n++;
                    else if (pairs.Add(slot.SlotTag ?? "")) n += 2;                            // two slots of one tag share a double button
                }
            }

            kinds = string.Join(",", list);
            return n;
        }

        /// <summary>Census: debug/panel_[pack].tsv, unit / donor / places / slots, to compare with section 9 of tools/pack_check.py.</summary>
        internal static void Census(Pack pack, IEnumerable<(string donor, UnitData unit)> units)
        {
            if (!Plugin.CensusOn) return;
            try
            {
                var lines = new List<string>();
                foreach (var (donor, u) in units) lines.Add($"{u._identifier}\t{donor}\t{Places(u, out var kinds)}\t{kinds}");
                lines.Sort(StringComparer.Ordinal);
                File.WriteAllLines(System.IO.Path.Combine(Plugin.DebugDir, "panel_" + pack.Id + ".tsv"), lines);
            }
            catch (Exception e)
            {
                Plugin.Note($"unit panel {pack.Id}: slots not counted: {e.Message}");
            }
        }
    }
}
