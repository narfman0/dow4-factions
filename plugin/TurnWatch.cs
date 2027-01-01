using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test (PlayerOrders "turns name seconds [pictures]"): does a building of ours stand still? For that long every frame writes a line for each pack building
    /// that is shown, after all of the game's updates and right before it is drawn: debug/turns_[name].tsv. The film's picture of that frame is named. With
    /// pictures also the player's own screen in so many frames, one after the other: debug/player_[name]_[frame].png. tools/still_check.py reads it all.
    /// </summary>
    internal static class TurnWatch
    {
        static string _name;
        static float _until;
        static int _pictures, _errors;
        static StreamWriter _file;

        internal static bool Busy => _name != null;

        internal static void Start(string name, float seconds, int pictures)
        {
            Close();
            _name = name;
            _until = Time.time + seconds;
            _pictures = pictures;
            _file = new StreamWriter(Path.Combine(Plugin.DebugDir, $"turns_{name}.tsv"));
            _file.WriteLine("frame\tms\tentity\tid\tmodel\troot\troot at\tholder\tholder at\tfirst joint\tfirst joint turned\tlast joint\tlast joint turned\tfilm picture");
        }

        static void Close()
        {
            _file?.Dispose();
            _file = null;
            _name = null;
        }

        static string V(Vector3 v) => string.Create(CultureInfo.InvariantCulture, $"{v.x:0.000} {v.y:0.000} {v.z:0.000}");
        static string Q(Quaternion q) => V(q.eulerAngles);

        /// <summary>ApplicationUpdateBehaviour.LateUpdate postfix: everything has moved.</summary>
        public static void Late()
        {
            if (_name == null) return;
            try
            {
                int f = Time.frameCount;
                string film = UnitFilm.LastPictureFrame == f ? UnitFilm.LastPicture : "";
                foreach (var i in Overlay.All)
                {
                    if (!i.Shown || i.Holder == null || i.Root == null || i.Smr == null || !i.Id.StartsWith("bdg_", StringComparison.Ordinal)) continue;
                    var h = i.Holder.transform;
                    Transform a = i.Joints[0], b = i.Joints[i.Joints.Length - 1];
                    _file.WriteLine(string.Create(CultureInfo.InvariantCulture,
                        $"{f}\t{Time.unscaledDeltaTime * 1000f:0.0}\t{i.Entity}\t{i.Id}\t{i.Spec.Name}\t{Q(i.Root.rotation)}\t{V(i.Root.position)}\t{Q(h.rotation)}\t{V(h.position)}\t{a.name}\t{Q(a.localRotation)}\t{b.name}\t{Q(b.localRotation)}\t{film}"));
                }

                if (_pictures-- > 0) ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"player_{_name}_{f:000000}.png"));
                if (Time.time < _until) return;
                Plugin.Note($"turns {_name}: written");
                Close();
            }
            catch (Exception e)
            {
                if (_errors++ < 3) Plugin.Note("turns FAILED: " + e);
                Close();
            }
        }
    }
}
