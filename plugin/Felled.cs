using System;
using System.Collections.Generic;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// How a killed soldier goes, outside a paired move. The game takes his object away and shows a corpse object (`cha_*_corpse*`)
    /// for about a second, thrown by the blow and hung with the donor's armour in pieces (ReactionVisualPuppet, type Killed); his
    /// entity stays in the simulation as long, sometimes longer. Here stands which objects those are, and which loose pieces are
    /// ours and must not be drawn. Overlay.Fall lets the model fall on the object.
    /// </summary>
    internal static unsafe class Felled
    {
        const int OState = 0x50, OType = OState + 0x48, OSlot = OState + 0x90, OEntity = 0x60; // ReactionVisualPuppet
        const int Killed = 1;

        /// <summary>[Test] FallAtOnce: false = as up to 0.8.0, the model stands on the corpse object until that is gone.</summary>
        internal static bool On = true;
        /// <summary>[Test] HidePieces: false = as up to 0.8.0, only the renderers of loose pieces are switched off.</summary>
        internal static bool Pieces = true;

        /// <summary>[Test] EntityStays: a dead soldier's entity is taken to be there for 5 s, as it once was for five of six.</summary>
        internal static bool Stays;

        /// <summary>
        /// [Test] BodiesKeepColour: false = as up to 0.9.0, a pack model gets the rendering layer of its donor object's first part, whatever that is, and a fallen one
        /// that of the game's corpse object. Both are often layer 1, the ground's: bullet holes, craters and scorch marks are painted on everything in it. The bodies
        /// of the game's living soldiers and vehicles are in layer 512, which those marks leave alone.
        /// </summary>
        internal static bool KeepColour = true;
        const uint Soldiers = 512, Outline = 0xFFFF0000; // (the upper half says how the outline is drawn: FlatOutline.ApplyRenderingLayerMask)
        internal static int Relayered;
        static readonly HashSet<string> LayersSeen = new HashSet<string>();

        /// <summary>The rendering layers for a pack model on this unit's object, whose first part has these.</summary>
        internal static uint Layers(GameObject donor, Renderer[] parts, uint first)
        {
            bool soldier = false;
            foreach (var r in parts) soldier |= (r.renderingLayerMask & ~Outline) == Soldiers;
            if (Plugin.CensusOn && LayersSeen.Count < 80 && LayersSeen.Add(donor.name))
            {
                var all = new List<string>();
                foreach (var r in parts) all.Add($"{r.name} {r.renderingLayerMask}");
                Plugin.Note($"layers of {donor.name}: {string.Join(", ", all)}");
            }

            return soldier ? Body(first) : first;
        }

        /// <summary>The same for one who falls, whatever he falls on: some donors have an empty object (Debug_VFX_Empty) in place of a corpse.</summary>
        internal static uint Body(uint layers)
        {
            if (!KeepColour || (layers & ~Outline) == Soldiers) return layers;
            Relayered++;
            return (layers & Outline) | Soldiers;
        }

        static readonly Dictionary<IntPtr, (int entity, int slot)> Corpses = new Dictionary<IntPtr, (int, int)>();
        static readonly HashSet<int> Hidden = new HashSet<int>();
        /// <summary>Early: bodies whose entity was still there when the corpse object went (up to 0.8.0 these left none).</summary>
        internal static int Fell, Early, Bodies, Bodiless, Unseen, Downed, PieceCount, KeptOut;
        /// <summary>While SpawnDebris runs: 1 = a piece of one of ours, -1 = of somebody else, 0 = it does not run.</summary>
        internal static int Piece;

        internal static void Clear()
        {
            Corpses.Clear();
            Hidden.Clear();
            Piece = 0;
        }

        internal static void Took(Assets.Code.Gameplay.Puppet.ReactionVisualPuppet p)
        {
            var o = (byte*)p.Pointer;
            if (!On || *(int*)(o + OType) != Killed) return;
            var t = p._model?.transform;
            if (t == null) return;
            Corpses[t.gameObject.Pointer] = (*(int*)(o + OEntity), *(int*)(o + OSlot));
        }

        /// <summary>A pooled model was handed out: what it was before does not count any more.</summary>
        internal static void Reused(GameObject go)
        {
            if (Corpses.Count > 0) Corpses.Remove(go.Pointer);
        }

        internal static bool Corpse(IntPtr go) => Corpses.ContainsKey(go);

        /// <summary>Is this the corpse object of that killed soldier? His slot is known here even when his entity has just gone.</summary>
        internal static bool Corpse(IntPtr go, int entity, ref int slot)
        {
            if (!Corpses.TryGetValue(go, out var c) || c.entity != entity) return false;
            if (slot < 0) slot = c.slot;
            return true;
        }

        /// <summary>
        /// Does this loose piece of a soldier (armour, weapon, limb) stay out of the picture? Asked when the game hands it to the
        /// entity renderer. Decided while the piece is made; it holds until the pool takes the piece back or gives it to another.
        /// </summary>
        internal static bool PieceHidden(GameObject go, bool visible)
        {
            if (!Pieces) return false;
            int id = go.GetInstanceID();
            if (!visible)
            {
                if (Piece == 0) Hidden.Remove(id);
                return false;
            }

            int whose = Piece != 0 ? Piece : SyncMoves.Scoped;
            if (whose > 0)
            {
                if (Hidden.Add(id)) PieceCount++;
                KeptOut++;
                return true;
            }

            if (whose < 0) Hidden.Remove(id);
            return whose == 0 && Hidden.Contains(id);
        }

        static readonly HashSet<int> Off = new HashSet<int>();

        /// <summary>The same for a piece's own renderers; false = they are as they should be.</summary>
        internal static bool Mark(GameObject go, bool ours)
        {
            int id = go.GetInstanceID();
            if (!ours) return Off.Remove(id);
            Off.Add(id);
            return true;
        }
    }
}
