using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib.Config;
using KingArt.Ui.Public.Components;

namespace DoW4Factions
{
    /// <summary>
    /// Every pack as its own entry in the lobby's faction list (an enum value the game does not have).
    /// Only the lobby sees these values: the Game.SetupBattle prefix turns each into its donor faction + a pack slot
    /// before the battle is built. Faction helpers are answered as for the donor, except name and icon.
    /// </summary>
    internal static class FactionList
    {
        internal static int Listed, Asked;
        static Harmony _h;
        static readonly List<System.Reflection.MethodBase> Armed = new List<System.Reflection.MethodBase>();

        public static void Install(Harmony h)
        {
            _h = h;
            try
            {
                h.Patch(AccessTools.Method(typeof(BattleSlotConfig), "GetAvailableFactionsAsList"), postfix: new HarmonyMethod(typeof(FactionList), nameof(AvailableFactions)) { priority = Priority.Last });
                Plugin.Note("hooked BattleSlotConfig.GetAvailableFactionsAsList");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook GetAvailableFactionsAsList: " + e.Message);
            }

            try
            {
                h.Patch(AccessTools.Method(typeof(SingleSelectDropdown), "Show"), postfix: new HarmonyMethod(typeof(FactionList), nameof(Shown)));
                Plugin.Note("hooked SingleSelectDropdown.Show");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook SingleSelectDropdown.Show: " + e.Message);
            }

            // the faction helpers are hot and called off the main thread during battle start (patched there they crash
            // the game): patch them only while the lobby is open
            var arm = AccessTools.Method(typeof(Assets.Code.UI.com.kingart.dow.ui.Party.PlayerSlotViewModel), "AssignGameSetupSlot");
            if (arm != null) h.Patch(arm, prefix: new HarmonyMethod(typeof(FactionList), nameof(ArmRow)));
        }

        /// <summary>PlayerSlotViewModel.AssignGameSetupSlot prefix.</summary>
        public static void ArmRow(Assets.Code.UI.com.kingart.dow.ui.Party.PlayerSlotViewModel __instance)
        {
            Online.Row(__instance);
            Arm();
        }

        public static void Arm()
        {
            if (Armed.Count > 0 || _h == null) return;
            var fx = typeof(FactionExtensions);
            void P(string n, string prefix)
            {
                var m = AccessTools.Method(fx, n);
                if (m == null) return;
                try
                {
                    _h.Patch(m, prefix: new HarmonyMethod(typeof(FactionList), prefix));
                    Armed.Add(m);
                }
                catch (Exception e)
                {
                    Plugin.Note($"could not hook {n}: {e.Message}");
                }
            }

            P("AsFlag", nameof(AsFlag));
            P("FactionNameLocaKey", nameof(NameLocaKey));
            P("Icon", nameof(Icon));
            // Only these three. The other helpers are not asked for the lobby's rows, and a patch on them breaks the game:
            // GetFactionDefaultSubfaction, ...UnitCardSubfaction, GetFactionDefaultColor, HasResourceType, GetShortcutName and
            // IngameHUDAtlasIconPrefix begin with short jumps inside the bytes a patch overwrites (first jump: Space Marines),
            // and PrewarmPoolsTask asks the first of them while a battle loads: stock Labyrinth from the lobby crashed there.
            // ShowBuildButton is "return true", code that the compiler shares between about 1100 methods.
            Plugin.Note($"faction list: lobby helpers armed ({Armed.Count})");
        }

        /// <summary>Game.SetupBattle: the battle never sees a pack's faction value.</summary>
        public static void Disarm()
        {
            if (Armed.Count == 0 || _h == null) return;
            foreach (var m in Armed)
            {
                try
                {
                    _h.Unpatch(m, HarmonyPatchType.Prefix, _h.Id);
                }
                catch (Exception e)
                {
                    Plugin.Note($"could not unhook {m.Name}: {e.Message}");
                }
            }

            Plugin.Note($"faction list: lobby helpers disarmed ({Armed.Count})");
            Armed.Clear();
        }

        internal static bool ForeignNoted;
        static bool _listFailed;
        internal static readonly HashSet<int> TestForeign = new HashSet<int>();

        public static void AvailableFactions(Il2CppSystem.Collections.Generic.List<Faction> __result)
        {
            try
            {
                Online.Look();
                if (__result == null || Online.Blocked) return;
                // This postfix runs after other mods' (Priority.Last), so their factions are in the list already. A
                // value above the stock ones that this plugin did not put there itself is another mod's: a pack that
                // has the same one moves to a free value before it is offered.
                HashSet<int> foreign = null;
                for (int i = 0; i < __result.Count; i++)
                {
                    int v = (int)__result[i];
                    if (v < 6) continue;
                    bool ours = false;
                    foreach (var p in Packs.All)
                        if ((int)p.Enum == v && p.Listed) ours = true;
                    if (!ours) (foreign ??= new HashSet<int>()).Add(v);
                }

                foreach (var v in TestForeign) (foreign ??= new HashSet<int>()).Add(v);   // [Test] ForeignFactionValues

                if (foreign != null)
                {
                    bool clash = false;
                    foreach (var p in Packs.All)
                        if (foreign.Contains((int)p.Enum)) clash = true;
                    if (!ForeignNoted)
                    {
                        ForeignNoted = true;
                        Plugin.Note("faction list: values of other mods in the lobby list: " + string.Join(", ", foreign) + (clash ? " (a pack had one of them)" : ""));
                    }

                    if (clash) Packs.Assign(foreign, "another mod has its old one");
                }

                foreach (var p in Packs.All)
                {
                    if (p.Enum == Packs.NoValue || !__result.Contains(p.Donor) || !Online.Offers(p)) continue;
                    if (!__result.Contains(p.Enum))
                    {
                        __result.Add(p.Enum);
                        Listed++;
                    }

                    p.Listed = true;
                }
            }
            catch (Exception e)
            {
                if (!_listFailed) Plugin.Note("faction list: packs not added: " + e);
                _listFailed = true;
            }
        }

        /// <summary>Rows of an opened faction list. The half row at the end shows that the list goes on.</summary>
        const float Rows = 10.5f;
        static bool _sizeNoted;

        /// <summary>[Test] FactionListAbove: false = lists only grow downward, as from 0.4.5 to 0.5.0.</summary>
        internal static bool Above = true;

        /// <summary>
        /// SingleSelectDropdown.Show postfix: the lobby's faction list is as tall as the four stock factions, so packs sat
        /// out of sight below them. Makes the opened list taller, as far as the screen allows, and lets it end in half a
        /// row while there is more to scroll to. A row low on the screen (slots 7 and 8 of an 8-player map) gets its list
        /// above it when that shows more rows. Only the opened copy is changed, never the template.
        /// </summary>
        public static void Shown(SingleSelectDropdown __instance)
        {
            try
            {
                if (Packs.All.Count == 0 || __instance == null || !IsFactionList(__instance)) return;
                var list = __instance.m_Dropdown;
                var items = __instance.m_Items;
                if (list == null || items == null || items.Count == 0) return;
                var scroll = list.GetComponentInChildren<UnityEngine.UI.ScrollRect>();
                var canvas = __instance.GetComponentInParent<UnityEngine.Canvas>()?.rootCanvas;
                if (scroll == null || canvas == null) return;
                var rt = scroll.GetComponent<UnityEngine.RectTransform>();
                float row = items[0].rectTransform.rect.height;
                if (row < 10f) row = 100f;
                const float frame = 20f, margin = 8f;   // the list's padding, top and bottom; space kept to the screen's edge

                // the closed box and the screen in the list's own units (y up)
                Edges(rt, __instance.GetComponent<UnityEngine.RectTransform>(), out float boxTop, out float boxBottom);
                Edges(rt, canvas.GetComponent<UnityEngine.RectTransform>(), out float screenTop, out float screenBottom);
                float listTop = rt.rect.yMax, listBottom = rt.rect.yMin, was = rt.rect.height;
                bool wasUp = listTop + listBottom > boxTop + boxBottom;   // the game can turn its own list over as well
                float gap = wasUp ? listBottom - boxTop : boxBottom - listTop;
                float below = boxBottom - gap - screenBottom - margin - frame;
                float above = screenTop - margin - boxTop - gap - frame;

                float down = Fit(items.Count, below / row), over = Fit(items.Count, above / row);
                bool up = Above && over > down;
                float rows = up ? over : down;
                float height = rows * row + frame;
                if (rows < 1f || (up == wasUp && height <= was)) return;   // never smaller than the game's own
                var edge = rt.TransformPoint(new UnityEngine.Vector3(0f, up ? boxTop + gap : boxBottom - gap, 0f));
                rt.SetSizeWithCurrentAnchors(UnityEngine.RectTransform.Axis.Vertical, height);
                var now = rt.TransformPoint(new UnityEngine.Vector3(0f, up ? rt.rect.yMin : rt.rect.yMax, 0f));
                rt.position += edge - now;
                if (_sizeNoted) return;
                _sizeNoted = true;
                Plugin.Note($"faction list: {items.Count} entries, {rows} rows shown {(up ? "above" : "below")} (height {was} -> {height}, room below {below:0}, above {above:0}, row {row:0}, gap {gap:0}{(wasUp ? ", the game had it above" : "")})");
            }
            catch (Exception e)
            {
                if (!_sizeNoted) Plugin.Note("faction list: size not changed: " + e);
                _sizeNoted = true;
            }
        }

        /// <summary>Rows shown where <paramref name="room"/> rows have space: all of them, or a number that ends in half a row.</summary>
        static float Fit(int count, float room) =>
            count <= Rows && count <= room ? count : Math.Min(Rows, (float)Math.Floor(room - 0.5f) + 0.5f);

        /// <summary>Upper and lower edge of a rectangle, in the units of another one.</summary>
        static void Edges(UnityEngine.RectTransform units, UnityEngine.RectTransform of, out float top, out float bottom)
        {
            top = units.InverseTransformPoint(of.TransformPoint(new UnityEngine.Vector3(0f, of.rect.yMax, 0f))).y;
            bottom = units.InverseTransformPoint(of.TransformPoint(new UnityEngine.Vector3(0f, of.rect.yMin, 0f))).y;
        }

        /// <summary>For tests: the next opened list is noted in the log again.</summary>
        internal static void NoteNext() => _sizeNoted = false;

        /// <summary>[Test] FactionLists: opens every lobby row's faction list in turn, one picture each (debug/list_N.png).</summary>
        internal static bool TestLists;
        static float _testAt = -1f;
        static int _testRow;
        static SingleSelectDropdown _testOpen;

        public static void Tick()
        {
            if (!TestLists || Armed.Count == 0 || Online.PopupBusy) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (_testAt < 0f) _testAt = now + 1.5f;
            if (now < _testAt) return;
            try
            {
                if (_testOpen != null)
                {
                    UnityEngine.ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"list_{_testRow}.png"));
                    _testOpen = null;
                    _testAt = now + 0.5f;
                    return;
                }

                var lists = new List<SingleSelectDropdown>();
                foreach (var d in UnityEngine.Object.FindObjectsOfType<SingleSelectDropdown>())
                    if (d.isActiveAndEnabled && d.options.Count > 0 && IsFactionList(d)) lists.Add(d);
                lists.Sort((a, b) => b.transform.position.y.CompareTo(a.transform.position.y));
                if (_testRow > 0 && _testRow <= lists.Count) lists[_testRow - 1].Hide();
                if (_testRow >= lists.Count)
                {
                    Plugin.Note($"faction lists: {lists.Count} rows opened");
                    if (lists.Count > 0) TestLists = false;
                    _testAt = now + 2f;
                    return;
                }

                _sizeNoted = false;
                _testOpen = lists[_testRow++];
                _testOpen.Show();
                _testAt = now + 0.6f;
            }
            catch (Exception e)
            {
                Plugin.Note("faction lists: " + e);
                TestLists = false;
            }
        }

        /// <summary>A dropdown is a faction list when one of its entries is a pack.</summary>
        internal static bool IsFactionList(SingleSelectDropdown d)
        {
            var o = d.options;
            if (o == null || o.Count < 2) return false;
            for (int i = o.Count - 1; i >= 0; i--)
            {
                var text = o[i]?.text;
                if (string.IsNullOrEmpty(text)) continue;
                foreach (var p in Packs.All)
                    if (text == p.Name || text == p.Shown || text == Online.WithCode(p)) return true;
            }

            return false;
        }

        public static bool AsFlag(Faction __0, ref FactionFlags __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            __result = (FactionFlags)(1 << (int)p.Donor);
            return false;
        }

        public static bool NameLocaKey(Faction __0, ref string __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            __result = p.NameKey;
            return false;
        }

        public static bool Icon(ref Faction __0, ref string __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            // no cards/faction.png in the pack: the donor's icon rather than a missing picture
            if (!Cards.Has(p, "faction"))
            {
                __0 = p.Donor;
                return true;
            }

            __result = p.CardPrefix + "faction";
            return false;
        }
    }
}
