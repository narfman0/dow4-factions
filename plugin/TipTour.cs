using System;
using System.Collections.Generic;
using System.IO;
using KingArt.Ui.Public.MVVM;
using UnityEngine;
using UnityEngine.EventSystems;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] PlayerOrders verb "tips"): the mouse is said to rest on everything on the screen that has a tooltip, one after
    /// the other (the tooltips of buttons and unit cards, and the bigger ones of stratagems, build items and upgrades). What the tooltip then reads goes to the log ("tooltip ...") and, as the player sees it, to
    /// debug/tip_&lt;name&gt;_NN.png. Places an earlier tour of this battle has shown are left out unless the order names a path.
    /// </summary>
    internal static class TipTour
    {
        /// <summary>A tooltip that reads the same twice, a tenth of a second apart, is up; one that stays empty gets Stay seconds.</summary>
        const float Stay = 1.2f, Fade = 0.35f;
        static float _openedAt;
        static string _before;
        static readonly List<(Behaviour tip, string path)> Queue = new List<(Behaviour, string)>();
        static readonly HashSet<string> Seen = new HashSet<string>();
        static volatile string _name;
        /// <summary>The orders after it wait.</summary>
        internal static bool Busy => _asked || _name != null;
        static volatile bool _asked;
        /// <summary>Simulation thread: the order is on its way to Start.</summary>
        internal static void Ask() => _asked = true;
        static int _at, _errors;
        static float _next;
        static Behaviour _open;
        static string _openPath;

        static string Path(Transform t)
        {
            var s = t.name;
            for (int i = 0; i < 5 && (t = t.parent) != null; i++) s = t.name + "/" + s;
            return s;
        }

        internal static void Start(string name, string part)
        {
            Close();
            Queue.Clear();
            _name = name;
            _asked = false;
            _at = 0;
            var all = new List<Behaviour>();
            foreach (var b in UnityEngine.Object.FindObjectsOfType<TooltipBinding>()) all.Add(b);
            foreach (var b in UnityEngine.Object.FindObjectsOfType<HoverBinding>())
                if (b.MethodName == "HoverPosition") all.Add(b);
            foreach (var b in all)
            {
                if (b == null || !b.isActiveAndEnabled) continue;
                var p = Path(b.transform);
                var at = b.transform.position;
                bool fresh = Seen.Add($"{p} {at.x / 20:0} {at.y / 20:0}");
                if (part.Length > 0 ? p.IndexOf(part, StringComparison.OrdinalIgnoreCase) >= 0 : fresh) Queue.Add((b, p));
            }

            Plugin.Note($"tooltips {name}: {Queue.Count} places");
            _next = Time.unscaledTime;
        }

        static void Close()
        {
            if (_open != null) Mouse(_open, false);
            _open = null;
        }

        static void Mouse(Behaviour b, bool on)
        {
            var e = new PointerEventData(EventSystem.current) { position = RectTransformUtility.WorldToScreenPoint(null, b.transform.position) };
            var tip = b.TryCast<TooltipBinding>();
            var hover = b.TryCast<HoverBinding>();
            if (tip != null && on) tip.OnPointerEnter(e);
            else if (tip != null) tip.OnPointerExit(e);
            else if (hover != null && on)
            {
                // it asks what lies under the mouse; the big tooltip's place comes with the first move
                bool any = hover.IgnoreRaycastTarget;
                hover.IgnoreRaycastTarget = true;
                hover.OnPointerEnter(e);
                hover.OnPointerMove(e);
                hover.IgnoreRaycastTarget = any;
            }
            else if (hover != null) hover.OnPointerExit(e);
        }

        internal static void Tick()
        {
            if (_name == null || Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 0.15f;
            try
            {
                if (_open != null)
                {
                    var read = new List<string>();
                    foreach (var t in UnityEngine.Object.FindObjectsOfType<TMPro.TMP_Text>())
                    {
                        if (t == null || !t.isActiveAndEnabled || string.IsNullOrWhiteSpace(t.text)) continue;
                        for (var up = t.transform; up != null; up = up.parent)
                            if (up.name.IndexOf("tooltip", StringComparison.OrdinalIgnoreCase) >= 0)
                            {
                                read.Add(t.text.Replace("\n", " / ").Replace("\r", ""));
                                break;
                            }
                    }

                    var text = string.Join(" | ", read);
                    if (Time.unscaledTime < _openedAt + Stay && (text.Length == 0 || text != _before || Time.unscaledTime < _openedAt + Fade))
                    {
                        _before = text;
                        _next = Time.unscaledTime + 0.1f;
                        return;
                    }

                    if (read.Count > 0) ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"tip_{_name}_{_at:00}.png"));
                    Plugin.Note($"tooltip {_name} {_at:00} at {_openPath}: {(read.Count == 0 ? "nothing shown" : string.Join(" | ", read))}");
                    var was = _open;
                    _open = null;
                    _closing = was;
                    return;
                }

                if (_closing != null)
                {
                    Mouse(_closing, false);
                    _closing = null;
                    return;
                }

                while (_at < Queue.Count)
                {
                    var (tip, path) = Queue[_at++];
                    if (tip == null || !tip.isActiveAndEnabled) continue;
                    _open = tip;
                    _openPath = path;
                    Mouse(tip, true);
                    _before = null;
                    _openedAt = Time.unscaledTime;
                    _next = _openedAt + 0.15f;
                    return;
                }

                Plugin.Note($"tooltips {_name}: done");
                _name = null;
            }
            catch (Exception e)
            {
                _open = null;
                if (_errors++ < 10) Plugin.Note($"tooltip {_openPath}: {e.Message}");
            }
        }

        /// <summary>The picture is taken at the end of the frame: the tooltip goes in the next step.</summary>
        static Behaviour _closing;
    }
}
