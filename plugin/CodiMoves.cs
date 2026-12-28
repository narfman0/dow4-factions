using System;
using System.Collections.Generic;
using Assets.Code.Gameplay.CombatDirector;
using KingArt.combatdirectordata;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>What the Combat Director has one pack model do right now.</summary>
    internal sealed class CodiPlay
    {
        public Instance Inst;
        public int Frame = -1;      // Time.frameCount of the last update
        public int UId = -1;        // one number per action
        public string Action = "";
        public ActionType Type;
        public float Duration;
        public bool Strike;         // the model hits somebody in it
        public bool Fresh => Time.frameCount - Frame <= 2;
    }

    /// <summary>
    /// Close combat is staged by the game's Combat Director: while a unit is in it, neither its animation layer nor its
    /// weapons' states say that it strikes (the overlay saw a unit that stands or shuffles). This reads the action the director
    /// plays on the donor, so the overlay can show one of the model's own melee clips for as long as that action takes.
    /// Coarser than the donor's own choreography, but it works on every skeleton: beasts, walkers, vehicles with arms.
    /// It serves where SyncMoves has nothing to show: models that are no humanoids, and with [General] SyncMoves off.
    /// </summary>
    internal static unsafe class CodiMoves
    {
        internal static bool On = true;

        // SyncPuppet: _model 0x28, _sharedState 0x48, in it PlayingAction +0x100 (ActionId: id 0, bucket 8, uid 16; Duration 0xA4)
        const int OModel = 0x28, OAction = 0x48 + 0x100, ODuration = OAction + 0xA4;

        sealed class Puppet
        {
            public IntPtr Model;
            public GameObject Go;
        }

        static readonly Dictionary<IntPtr, Puppet> Puppets = new Dictionary<IntPtr, Puppet>();
        static readonly Dictionary<IntPtr, CodiPlay> Plays = new Dictionary<IntPtr, CodiPlay>(); // by donor GameObject
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static int _errors;
        internal static int Actions, Strikes;

        internal static void Clear()
        {
            Puppets.Clear();
            Plays.Clear();
        }

        /// <summary>SyncPuppet.UpdateFrame postfix (main thread; every model in close combat, stock ones too).</summary>
        public static void Frame(SyncPuppet __instance)
        {
            if (!On) return;
            try
            {
                Look(__instance.Pointer, __instance);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("close combat: " + e.Message);
                if (_errors > 200) On = false;
            }
        }

        static void Look(IntPtr self, SyncPuppet p)
        {
            byte* o = (byte*)self;
            var model = *(IntPtr*)(o + OModel);
            if (!Puppets.TryGetValue(self, out var u)) Puppets[self] = u = new Puppet();
            if (model == IntPtr.Zero)
            {
                u.Model = IntPtr.Zero;
                u.Go = null;
                return;
            }

            if (model != u.Model)
            {
                u.Model = model;
                var t = p._model.transform;
                u.Go = t == null ? null : t.gameObject;
            }

            if (u.Go == null) return;
            var key = u.Go.Pointer;
            var inst = Overlay.Of(key);
            if (inst == null) return;
            if (!Plays.TryGetValue(key, out var play) || !ReferenceEquals(play.Inst, inst)) Plays[key] = play = new CodiPlay { Inst = inst };
            play.Frame = Time.frameCount;
            int uid = *(int*)(o + OAction + 16);
            if (uid == play.UId) return;
            play.UId = uid;
            play.Action = "";
            play.Type = 0;
            play.Strike = false;
            play.Duration = *(float*)(o + ODuration);
            int id = *(int*)(o + OAction);
            var bucket = *(IntPtr*)(o + OAction + 8);
            if (bucket == IntPtr.Zero || id < 0) return;
            var b = new ActionDataBucket(bucket);
            play.Type = b.Type;
            play.Action = b.Name[id] ?? "";
            play.Strike = IsStrike(play.Type, play.Action, b.CanDie[id]);
            Actions++;
            if (play.Strike) Strikes++;
            if (Plugin.CensusOn && Told.Count < 120 && Told.Add(inst.Spec.Name + "/" + play.Action))
                Plugin.Note($"close combat {inst.Spec.Name} e{inst.Entity}: {play.Action} ({play.Type}, {play.Duration:0.00} s){(play.Strike ? " STRIKE" : "")}");
        }

        /// <summary>
        /// oppA starts an exchange, oppB takes it (docs/sync-kills.md). A clash between two that are already
        /// locked together is a blow from both sides unless this one goes down in it.
        /// </summary>
        static bool IsStrike(ActionType type, string name, CanDieType die)
        {
            if (die == CanDieType.Dying) return false;
            if (die == CanDieType.Killing) return true;
            if ((type & (ActionType.GenericAttack | ActionType.SyncParent | ActionType.SyncOptional)) != 0) return true;
            if ((type & ActionType.Coupled) != 0) return name.IndexOf("oppB", StringComparison.Ordinal) < 0 || name.IndexOf("KD", StringComparison.Ordinal) < 0;
            return false;
        }

        /// <summary>The action this model is in, null when it is in none.</summary>
        internal static CodiPlay For(Instance inst) =>
            On && Plays.TryGetValue(inst.Ptr, out var p) && ReferenceEquals(p.Inst, inst) && p.Fresh ? p : null;
    }
}
