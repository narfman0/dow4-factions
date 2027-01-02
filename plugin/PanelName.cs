using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace DoW4Factions
{
    /// <summary>
    /// The name on top of the unit panel: the unit's picture is drawn over its end. The game draws a name that is wider than the panel smaller; here the
    /// room ends where the picture begins at the name's height, so a long name gets smaller instead of covered. Stock units keep what the game does.
    /// The lines below are kept short in the language files (tools/panel_lines.py).
    /// </summary>
    internal sealed class PanelName
    {
        /// <summary>The smallest letters, against those of a short name; tools/panel_lines.py SMALLEST is the same number.</summary>
        const float Smallest = 0.55f;

        readonly TMP_Text _name;
        readonly Vector4 _margin;
        readonly bool _wraps, _fits;
        readonly float _min, _size;
        Sprite _picture;
        string _text;
        Vector3 _place;
        Vector4 _sizes;
        float _end;
        int _again;
        static readonly HashSet<string> Logged = new HashSet<string>();

        PanelName(TMP_Text t)
        {
            _name = t;
            _margin = t.margin;
            _wraps = t.enableWordWrapping;
            _fits = t.enableAutoSizing;
            _min = t.fontSizeMin;
            _size = t.fontSize;
        }

        /// <summary>The name that belongs to a picture's frame, null when the panel has none.</summary>
        internal static PanelName Find(Transform frame)
        {
            var t = frame;
            while (t != null && t.name != "InfoCardContainer") t = t.parent;
            if (t == null) return null;
            foreach (var x in t.GetComponentsInChildren<TMP_Text>(true))
                if (x != null && x.transform.name == "TitleText") return new PanelName(x);
            return null;
        }

        /// <summary>Every frame: does something only when the name or the picture is another one, or the panel has another shape (its first frames).</summary>
        internal void Tick(Image picture, Sprite sprite)
        {
            if (_name == null) return;
            if (sprite == null)
            {
                if (_picture != null) Restore();
                _picture = null;
                _text = null;
                return;
            }

            if (!_name.isActiveAndEnabled || !picture.isActiveAndEnabled) return;
            var text = _name.text;
            var place = _name.transform.InverseTransformPoint(picture.transform.position);
            Rect n = _name.rectTransform.rect, o = picture.rectTransform.rect;
            var sizes = new Vector4(n.width, n.height, o.width, o.height);
            bool same = _picture == sprite && _text == text;
            // a new panel lays itself out over some frames, and its text is written once more after that without anything here having moved
            if (same && ((place - _place).sqrMagnitude < 1f && (sizes - _sizes).sqrMagnitude < 1f && Mathf.Abs(End() - _end) < 1f || _again >= 60)) return;
            _again = same ? _again + 1 : 0;
            _place = place;
            _sizes = sizes;
            _picture = sprite;
            _text = text;
            Fit(picture, sprite, text);
            _end = End();
            if (LangTest.EveryPack) Plugin.Note(FormattableString.Invariant($"unit panel: frame {Time.frameCount}, \"{text}\" fitted for the {_again + 1}. time, ends at {_end:0}, name {n.width:0}x{n.height:0}, picture {o.width:0}x{o.height:0} at {place.x:0},{place.y:0}"));
        }

        /// <summary>Where the name ends now; another number when it has another number of lines.</summary>
        float End()
        {
            var info = _name.textInfo;
            if (info == null || info.lineCount == 0) return -1e6f;
            return info.characterInfo[info.lineInfo[0].lastVisibleCharacterIndex].topRight.x + 1e4f * info.lineCount;
        }

        void Fit(Image picture, Sprite sprite, string text)
        {
            Restore();
            if (string.IsNullOrWhiteSpace(text)) return;
            _name.ForceMeshUpdate();
            var info = _name.textInfo;
            if (info == null || info.lineCount == 0) return;
            var line = info.lineInfo[0];
            var last = info.characterInfo[line.lastVisibleCharacterIndex];
            bool broken = info.lineCount > 1;      // what does not fit at the game's smallest size goes into a second line, over the role
            float middle = (line.ascender + info.lineInfo[info.lineCount - 1].descender) / 2, half = (line.ascender - line.descender) * 0.37f, right = last.topRight.x;
            float edge = Edge(picture, sprite, middle - half, middle + half);
            if (broken) edge = float.IsNaN(edge) ? _name.rectTransform.rect.xMax - _margin.z : Mathf.Min(edge, _name.rectTransform.rect.xMax - _margin.z);
            else if (float.IsNaN(edge) || right <= edge) return;

            var m = _margin;
            m.z = _name.rectTransform.rect.xMax - edge;
            float before = _name.fontSize, full = Mathf.Max(_fits ? _name.fontSizeMax : _size, before);
            _name.enableWordWrapping = false;
            if (!_fits) _name.fontSizeMax = full;
            _name.fontSizeMin = Mathf.Min(_min, full * Smallest);
            _name.enableAutoSizing = true;
            _name.margin = m;
            _name.ForceMeshUpdate();
            if (Logged.Count < 200 && Logged.Add(text + Mathf.RoundToInt(edge)))
                Plugin.Note(FormattableString.Invariant($"unit panel: the name \"{text}\" ends at {right:0}, the picture begins at {edge:0}: letters {before:0.0} -> {_name.fontSize:0.0} of {full:0.0}"));
        }

        void Restore()
        {
            _name.margin = _margin;
            _name.enableWordWrapping = _wraps;
            _name.fontSizeMin = _min;
            _name.enableAutoSizing = _fits;
            if (!_fits) _name.fontSize = _size;
        }

        /// <summary>Where the picture begins between two heights of the name's own space, a little before it; NaN: nowhere.</summary>
        float Edge(Image picture, Sprite sprite, float low, float high)
        {
            var r = picture.rectTransform.rect;
            var tex = sprite.texture;
            int w = tex.width, h = tex.height;
            float scale = Mathf.Min(r.width / w, r.height / h);      // keeps its shape, the rest of the frame is divided by the pivot
            float left = r.x + (r.width - w * scale) * picture.rectTransform.pivot.x, bottom = r.y + (r.height - h * scale) * picture.rectTransform.pivot.y;
            var from = _name.transform;
            float Row(float y) => (picture.transform.InverseTransformPoint(from.TransformPoint(new Vector3(0f, y, 0f))).y - bottom) / scale;
            int a = Mathf.Clamp(Mathf.FloorToInt(Row(low)), 0, h), b = Mathf.Clamp(Mathf.CeilToInt(Row(high)), 0, h);
            if (b <= a) return float.NaN;
            var pixels = tex.GetPixels32();
            for (int x = 0, covered = 0; x < w; x++)
            {
                for (int y = a; y < b; y++)
                    if (pixels[y * w + x].a > 110) covered++;
                if (covered <= (b - a) * 2) continue;      // a sword's point or a few hairs may touch a letter
                return from.InverseTransformPoint(picture.transform.TransformPoint(new Vector3(left + (x - 6) * scale, 0f, 0f))).x;
            }

            return float.NaN;
        }
    }
}
