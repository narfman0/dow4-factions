using System;
using System.Collections.Generic;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// The jump of jump troops (Seraphim, Raptors, Scourges, ...). The game moves the squad's objects over the ground and leaves the height to the donor's
    /// clip, where the hips rise to 14-16 m and come down again in two seconds. A pack's model hangs on the object and slid along below, running. Here it
    /// gets the hips' height, and plays its own clips for the jump when mapping.json names some:
    ///
    ///   "jump": [off the ground, up, down, landing]     or one clip for all of it
    ///
    /// Without any it keeps the pose it left the ground in. Only what is drawn changes; the simulation has no height.
    /// </summary>
    internal sealed class Jump
    {
        /// <summary>[Test] JumpHeight: false = as up to 0.8.0, the models slide along the ground.</summary>
        internal static bool On = true;
        internal static int Jumps, Landed;

        const string Hips = "root_JNT";      // one of the few joints the game leaves as an object of its own
        /// <summary>The donors that jump, and how high their hips are when they stand or run (the clips of both, tools: dow4-assets).</summary>
        static readonly (string donor, float hips)[] Donors = { ("asintjumppack", 1.42f), ("stormboy", 0.9f) };
        // no other clip of theirs lifts the hips further than 0.45 m, but for the paired moves, which are left out
        const float Off = 0.8f, Slack = 0.35f, Settle = 0.1f, Near = 0.22f;
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static int _told;

        readonly Transform _hips;
        readonly float _stand;
        readonly Clip[] _clips;
        float _was, _since, _top, _landed = -9f;
        bool _up, _down;
        string _path;

        /// <summary>Metres above the ground the model is drawn at now.</summary>
        public float Lift { get; private set; }
        public Clip Clip { get; private set; }
        public bool Loops { get; private set; }

        Jump(Transform hips, float stand, Clip[] clips)
        {
            _hips = hips;
            _stand = _was = stand;
            _clips = clips;
        }

        /// <summary>For a member of a squad whose donor can jump, else null.</summary>
        public static Jump For(Instance inst)
        {
            if (!On || inst.Vpc == null || inst.Id == null) return null;
            // a squad of its own made from a jumping donor (units.json "extra") does not carry the donor's name
            var of = Units.ModelAlias.TryGetValue(inst.Id, out var d) || Units.ModelAlias.TryGetValue("md_" + inst.Id, out d) ? d : inst.Id;
            foreach (var (donor, hips) in Donors)
            {
                if (inst.Id.IndexOf(donor, StringComparison.Ordinal) < 0 && of.IndexOf(donor, StringComparison.Ordinal) < 0) continue;
                Transform joint = null;
                foreach (var t in inst.Donor.GetComponentsInChildren<Transform>(true))
                    if (t.name == Hips) { joint = t; break; }
                var clips = new List<Clip>();
                foreach (var n in inst.Spec.Jump)
                    if (inst.M.Clips.TryGetValue(n, out var c) && c != null) clips.Add(c);
                bool whole = clips.Count == inst.Spec.Jump.Length && (clips.Count == 1 || clips.Count == 4);
                if (Told.Add(inst.Spec.Name + "|" + donor))
                    Plugin.Note($"jump {inst.Spec.Name} on {inst.Id}: {(joint == null ? "the donor has no " + Hips + ", it stays on the ground" : whole ? "clips " + string.Join(" ", inst.Spec.Jump) : inst.Spec.Jump.Length == 0 ? "the height alone" : $"the height alone, {clips.Count} of {inst.Spec.Jump.Length} clips are in the file")}");
                return joint == null ? null : new Jump(joint, hips, whole ? clips.ToArray() : null);
            }

            return null;
        }

        /// <summary>Once a frame: sets the height. True while the model is to be shown jumping or landing.</summary>
        public bool Update(Instance inst, float dt, bool other)
        {
            float y = other || dt <= 0f ? _stand : _hips.position.y - inst.Root.position.y, over = y - _stand, speed = dt > 1e-4f ? (y - _was) / dt : 0f;
            _was = y;
            if (!_up)
            {
                // a close combat move can throw it up, too: that is no jump
                if (over > Off && !other && CodiMoves.For(inst) == null)
                {
                    _up = true;
                    _down = false;
                    _since = _top = 0f;
                    _path = "";
                    Jumps++;
                }
                else
                {
                    Put(inst, 0f);
                    // the landing is played to its end unless the squad walks or fights on
                    return Overlay.Now - _landed < (Clip?.Length ?? 0f) && inst.Speed < 1.2f && Overlay.Now - inst.LastAttack > 0.3f && !other;
                }
            }

            _since += dt;
            if (over <= Slack || other)
            {
                _up = false;
                Put(inst, 0f);
                Landed++;
                _landed = Overlay.Now;
                Show(3, false);
                if (_clips == null || _clips.Length == 1 || other) _landed = -9f;
                if (_told++ < 24) Plugin.Note($"jump {inst.Spec.Name} e{inst.Entity}: {_since:0.00} s in the air, {_top:0.0} m high, {_path}down at {inst.Holder.transform.position.y - inst.Root.position.y - inst.Spec.Lift:0.00} m above the ground{(other ? " (cut short)" : "")}");
                return _landed > 0f;
            }

            // the last hand's breadth is left out at both ends; the first moments close the gap to the height it has already
            float lift = (over - Slack) * Mathf.Clamp01(_since / Settle);
            _top = Math.Max(_top, lift);
            Put(inst, lift);
            if (speed < -0.5f) _down = true;
            if (_clips != null)
            {
                if (_clips.Length == 1) Show(0, true);
                else if (!_down) Show(_since < Math.Min(_clips[0].Length, 0.4f) ? 0 : 1, _since >= Math.Min(_clips[0].Length, 0.4f));
                else if (speed < 0f && lift < -speed * Near) Show(3, false);
                else if (!ReferenceEquals(Clip, _clips[3])) Show(2, true);
            }

            return true;
        }

        void Show(int k, bool loops)
        {
            if (_clips == null) return;
            var c = _clips.Length == 1 ? _clips[0] : _clips[k];
            Loops = loops || _clips.Length == 1;
            if (ReferenceEquals(c, Clip) && _path.Length > 0) return;
            Clip = c;
            _path += c.Name + " ";
        }

        /// <summary>Without clips of its own the legs all but stop; a flyer's wings go on.</summary>
        public float Rate(Instance inst) => _clips != null ? 1f : inst.Spec.Lift > 0f ? 1f : 0.1f;

        void Put(Instance inst, float lift)
        {
            if (lift == Lift) return;
            Lift = lift;
            inst.Holder.transform.localPosition = new Vector3(0f, inst.Spec.Lift + lift, 0f);
            Extras.Lift(inst, lift);
        }

        internal static string Status() => Jumps == 0 ? "" : $", jumps {Landed} of {Jumps} landed";
    }
}
