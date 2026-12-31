using System;
using System.Collections.Generic;
using KingArt.Ui.Public.Components;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace DoW4Factions
{
    /// <summary>
    /// [Test] FactionListWalk = "8:wea,7:eld": every row's faction list is opened with the lobby scrolled up and, where it scrolls, scrolled
    /// down; the log says where each list lies and whether a mouse click reaches its last entry. Then the packs named are picked, row by
    /// row, by a click on their entry. Clicks go where the event system says the mouse would hit. Pictures: debug/walk_*.png.
    /// </summary>
    internal static class ListTest
    {
        internal static string Spec = "";
        static IEnumerator<float> _run;
        static float _at;
        static int _bad;

        public static void Tick()
        {
            if (Spec.Length == 0) return;
            float now = Time.realtimeSinceStartup;
            if (now < _at) return;
            try
            {
                _run ??= Walk();
                if (_run.MoveNext()) _at = now + _run.Current;
                else Spec = "";
            }
            catch (Exception e)
            {
                Plugin.Note("list walk: " + e);
                Spec = "";
            }
        }

        static List<SingleSelectDropdown> Lists()
        {
            var r = new List<SingleSelectDropdown>();
            foreach (var d in UnityEngine.Object.FindObjectsOfType<SingleSelectDropdown>())
                if (d.isActiveAndEnabled && d.options.Count > 0 && FactionList.IsFactionList(d)) r.Add(d);
            r.Sort((a, b) => b.transform.position.y.CompareTo(a.transform.position.y));
            return r;
        }

        static void Shot(string name) => ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"walk_{name}.png"));

        static Rect OnScreen(RectTransform t)
        {
            var canvas = t.GetComponentInParent<Canvas>().rootCanvas;
            var cam = canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
            var a = RectTransformUtility.WorldToScreenPoint(cam, t.TransformPoint(new Vector3(t.rect.xMin, t.rect.yMin, 0f)));
            var b = RectTransformUtility.WorldToScreenPoint(cam, t.TransformPoint(new Vector3(t.rect.xMax, t.rect.yMax, 0f)));
            return new Rect(a.x, a.y, b.x - a.x, b.y - a.y);
        }

        /// <summary>A left click in the middle of something, or null when the mouse would hit something else there (named in hit).</summary>
        static PointerEventData Click(RectTransform t, out string hit)
        {
            hit = "nothing";
            var ev = new PointerEventData(EventSystem.current) { position = OnScreen(t).center, button = PointerEventData.InputButton.Left };
            var found = new Il2CppSystem.Collections.Generic.List<RaycastResult>();
            EventSystem.current.RaycastAll(ev, found);
            if (found.Count == 0) return null;
            var top = found[0].gameObject;
            hit = top.name;
            return top.transform.IsChildOf(t) ? ev : null;
        }

        static IEnumerator<float> Walk()
        {
            while (Lists().Count == 0)
            {
                Lobby.Expand();
                yield return 1f;
            }

            yield return 2f;
            // the sandbox always has the game's telemetry question open, in front of everything
            var ui = KingArt.GameCore.ServiceLocator.GetService<KingArt.Ui.Public.Services.IPopUpManager>();
            for (int i = 0; i < 5 && ui != null && ui.HasOpenPopUp(); i++)
            {
                ui.Hide(true);
                yield return 1f;
            }

            Lobby.Expand();
            yield return 0.5f;
            int rows = Lists().Count, opened = 0;
            Plugin.Note($"list walk: {rows} rows, screen {Screen.width}x{Screen.height}");
            foreach (var down in new[] { false, true })
            {
                var lobby = Lists()[0].GetComponentInParent<ScrollRect>();
                bool scrolls = lobby != null && lobby.content.rect.height > lobby.viewport.rect.height + 1f;
                if (down && !scrolls)
                {
                    Plugin.Note("list walk: the lobby does not scroll");
                    break;
                }

                if (lobby != null) lobby.verticalNormalizedPosition = down ? 0f : 1f;
                yield return 0.5f;
                for (int row = 1; row <= rows; row++)
                {
                    Lobby.Expand();
                    var d = Lists()[row - 1];
                    var name = $"{(down ? "down" : "up")}_{row}";
                    FactionList.NoteNext();
                    var click = Click(d.GetComponent<RectTransform>(), out var hit);
                    if (click != null) d.OnPointerClick(click);
                    else d.Show();   // a player cannot open it here
                    yield return 0.6f;
                    var scroll = d.m_Dropdown.GetComponentInChildren<ScrollRect>();
                    var r = OnScreen(scroll.GetComponent<RectTransform>());
                    bool whole = r.xMin >= 0f && r.yMin >= 0f && r.xMax <= Screen.width && r.yMax <= Screen.height;
                    Shot(name);
                    yield return 0.4f;
                    scroll.verticalNormalizedPosition = 0f;
                    yield return 0.4f;
                    var last = d.m_Items[d.m_Items.Count - 1];
                    bool reach = Click(last.rectTransform, out var over) != null;
                    if (!whole || !reach) _bad++;
                    opened++;
                    Plugin.Note($"list walk: lobby {(down ? "scrolled down" : "not scrolled")}, row {row} {(click != null ? "clicked" : $"NOT clickable (the mouse hits {hit}), opened by code")}: " +
                                $"list from {r.yMin:0} to {r.yMax:0} of {Screen.height} px, {(whole ? "wholly on screen" : "NOT WHOLLY ON SCREEN")}; last entry '{last.text?.text}' {(reach ? "can be clicked" : $"CANNOT BE CLICKED (the mouse hits {over})")}");
                    Shot(name + "_end");
                    yield return 0.4f;
                    d.Hide();
                    yield return 0.4f;
                }
            }

            foreach (var pick in Spec.Split(','))
            {
                var kv = pick.Trim().Split(':');
                if (kv.Length != 2 || !int.TryParse(kv[0], out var row) || row > rows) continue;
                var want = Packs.ById(kv[1])?.Name ?? kv[1];
                Lobby.Expand();
                var lobby = Lists()[0].GetComponentInParent<ScrollRect>();
                if (lobby != null) lobby.verticalNormalizedPosition = row > rows / 2 ? 0f : 1f;
                yield return 0.5f;
                var d = Lists()[row - 1];
                FactionList.NoteNext();
                var click = Click(d.GetComponent<RectTransform>(), out var hit);
                if (click == null)
                {
                    _bad++;
                    Plugin.Note($"list walk: PICK FAILED, row {row} cannot be clicked, the mouse hits {hit}");
                    continue;
                }

                d.OnPointerClick(click);
                yield return 0.6f;
                bool above = OnScreen(d.m_Dropdown.GetComponentInChildren<ScrollRect>().GetComponent<RectTransform>()).yMin > OnScreen(d.GetComponent<RectTransform>()).center.y;
                PointerEventData on = null;
                SingleSelectDropdown.DropdownItem entry = null;
                foreach (var i in d.m_Items)
                    if (i.text != null && i.text.text == want) entry = i;
                for (float at = 1f; entry != null && on == null && at > -0.05f; at -= 0.1f)
                {
                    d.m_Dropdown.GetComponentInChildren<ScrollRect>().verticalNormalizedPosition = Mathf.Max(0f, at);
                    yield return 0.1f;
                    on = Click(entry.rectTransform, out hit);
                }

                if (on != null) entry.toggle.OnPointerClick(on);
                yield return 1f;
                var chosen = Lobby.FactionOf(row);
                bool right = on != null && chosen == want && d.captionText?.text == want && !d.IsExpanded;
                if (!right) _bad++;
                Plugin.Note($"list walk: row {row}, list {(above ? "above" : "below")} it, click on '{want}'{(on == null ? $" NOT POSSIBLE (the mouse hits {hit})" : "")}: the row shows '{d.captionText?.text}', the slot has '{chosen}', list {(d.IsExpanded ? "still open" : "closed")}: {(right ? "right" : "WRONG")}");
                Shot($"pick_{row}_{kv[1]}");
                yield return 0.5f;
            }

            Plugin.Note($"list walk: done, {opened} lists opened, {_bad} faults");
        }
    }
}
