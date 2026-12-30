using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Production;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] TwoHeroes = "unit id=model|unit id=model"): two commanders of one slot in one match (docs/avatars-plan.md, step 1).
    /// The first is the one chosen in the lobby. The game registers a slot's heroes from BattleSetup.Slot.ChosenHeroIdentifiers
    /// (HeroSystem.RegisterFactionHeroes, limit one each) and its condition IsHeroUnspawned answers no for any other, so the
    /// second is put on that list as well (TwoHeroesListed=false leaves him off, for comparison).
    /// Both are then BOUGHT from the headquarters like a player buys them (Game.StartProduction), walk to TwoHeroesAt, fight
    /// TwoHeroesFoes side by side while pictures of both are taken (debug/two_*.png), the second is brought down, and is bought
    /// again while he lies there. Every step says in the log what the simulation holds. The spawn slot's skirmish AI does not plan
    /// (NoPlan), so nobody else gives them orders; switched off altogether the slot would get no headquarters.
    /// Questions and orders to the simulation run in front of its tick, as in UnitFilm.
    /// </summary>
    internal static class TwoHeroes
    {
        internal static string Spec = "";
        internal static bool Listed = true;
        internal static string[] Foes = Array.Empty<string>();
        internal static float X, Y;
        internal static bool On => Spec.Length > 0;

        sealed class H
        {
            public string Id, Model;
            // written by the simulation thread, read by the display thread
            public volatile int Unit = -1, Downed = -1, Option = -1, Producer = -1;
            public volatile string Book = "", Health = "-", Order = "-";
            public float PosX, PosY;
            public bool Seen;
        }

        static H[] _h = Array.Empty<H>();
        static readonly ConcurrentQueue<Action> Jobs = new ConcurrentQueue<Action>();
        static readonly ConcurrentQueue<string> Lines = new ConcurrentQueue<string>();
        static volatile Dictionary<int, (float x, float y, string health)> _foes = new Dictionary<int, (float, float, string)>();
        static volatile string _money = "";
        static float _t, _at, _ask, _next, _order, _wave;
        static int _phase, _shots, _both, _hooked0;
        static readonly string[] Said = new string[8];

        internal static void Install(Harmony h)
        {
            if (!On) return;
            h.Patch(AccessTools.Method(typeof(Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(TwoHeroes), nameof(BeforeTick)));
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.AI.SkirmishAIPlanner), "Plan"), prefix: new HarmonyMethod(typeof(TwoHeroes), nameof(NoPlan)));
            Plugin.Note("two heroes: hooked Battle.ComputeTick and SkirmishAIPlanner.Plan");
        }

        public static bool NoPlan(KingArt.BattleLib.AI.SkirmishAIPlanner __instance)
        {
            var bb = __instance._blackboard;
            return bb == null || (int)bb.BattleSlotId != SpawnTest.Slot;
        }

        public static void BeforeTick()
        {
            while (Jobs.TryDequeue(out var j))
            {
                try { j(); }
                catch (Exception e) { Lines.Enqueue("two heroes: the simulation refused: " + e.Message); }
            }
        }

        internal static void Reset()
        {
            _t = _at = _ask = _next = _order = _wave = 0f;
            _phase = _shots = _both = 0;
            _hooked0 = Overlay.Hooked;
            Array.Clear(Said, 0, Said.Length);
            var l = new List<H>();
            foreach (var part in Spec.Split('|'))
            {
                var p = part.Split('=');
                if (p.Length == 2) l.Add(new H { Id = p[0].Trim(), Model = p[1].Trim() });
            }

            _h = l.ToArray();
        }

        /// <summary>Game.SetupBattle prefix: who the slot's commanders are.</summary>
        internal static void Choose(Il2CppSystem.Collections.Generic.List<string> heroes)
        {
            if (heroes == null || _h.Length != 2) return;
            heroes.Clear();
            heroes.Add(_h[0].Id);
            if (Listed) heroes.Add(_h[1].Id);
            Plugin.Note($"two heroes: {_h[0].Id} is the lobby's choice; {_h[1].Id} {(Listed ? "is on the slot's hero list too" : "is NOT on the slot's hero list")}");
        }

        static BattleSlotId Slot => (BattleSlotId)SpawnTest.Slot;

        // ---- simulation thread ----

        internal static string Book(BattleSlotId slot, string id, out int unit)
        {
            unit = -1;
            var lim = Battle.LimitedUnitSystem;
            if (!lim.TryGetLimitedUnitId(slot, id, out var lid)) return "not registered as a hero of the slot";
            if (!lim.TryGetLimitedUnit(lid, out var lu) || lu == null) return "registered, no entry";
            if (lu.SpawnedEntityIds.Count > 0) unit = lu.SpawnedEntityIds[0];
            return $"limit {lu.Limit}, on the field {lu.SpawnedEntityIds.Count}, in production {lu.InProductionCount}, downed {Battle.HeroSystem.IsHeroDowned(slot, id)}";
        }

        /// <summary>The build option of a unit on the slot's buildings: is it there, and does its condition hold?</summary>
        internal static string Option(BattleSlotId slot, string id, out int option, out int producer)
        {
            option = producer = -1;
            var ps = Battle.ProductionSystem;
            string text = "no building offers him";
            foreach (var kv in ps._entityIdToProducerId)
            {
                var p = ps.GetProductionProvider(kv.Value);
                if (p == null || p._battleSlotId != slot) continue;
                var l = new Il2CppSystem.Collections.Generic.List<ProductionOptionId>();
                ps.GetAvailableProductionOptionsFill(kv.Value, l);
                for (int i = 0; i < l.Count; i++)
                {
                    var m = ps.GetProductionOption(l[i]);
                    if (m == null || m.Identifier != id) continue;
                    // an option without conditions has no entry there, and asking for it throws
                    bool any = (int)m.ConditionsModelId >= 0, ok = !any || Battle.ConditionSystem.IsConditionValid(m.ConditionsModelId);
                    var parts = new List<string>();
                    var cm = any ? Battle.ConditionSystem.GetConditionsModel(m.ConditionsModelId) : null;
                    for (int c = 0; cm?.Conditions != null && c < cm.Conditions.Length; c++)
                        parts.Add($"{cm.Conditions[c].Condition.GetIl2CppType().Name} {(cm.Conditions[c].IsValid ? "ok" : "FAILS")}");
                    text = $"option of building #{kv.Key}: {m.Status}, population {m.PopulationCost}, can be bought {ok} ({(any ? string.Join(", ", parts) : "no conditions")})";
                    option = (int)l[i];
                    producer = kv.Key;
                }
            }

            return text;
        }

        static void Ask()
        {
            var hs = _h;
            var slot = Slot;
            var enemy = (BattleSlotId)SpawnTest.EnemySlot;
            Jobs.Enqueue(() =>
            {
                foreach (var h in hs)
                {
                    var book = Book(slot, h.Id, out int unit);
                    var opt = Option(slot, h.Id, out int option, out int producer);
                    h.Option = option;
                    h.Producer = producer;
                    h.Book = book + "; " + opt;
                    h.Downed = Battle.HeroSystem.TryGetDownedHeroEntityId(slot, h.Id, out int body) ? body : -1;
                    if (unit >= 0)
                    {
                        if (Battle.SpatialSystem.TryGetPosition(unit, out var at)) { h.PosX = at.X; h.PosY = at.Y; }
                        h.Health = SpawnTest.Health(unit);
                        h.Order = Battle.BehaviourSystem.TryGetActiveOrder(unit, out var o) ? o.ToString() : "none";
                    }

                    h.Unit = unit;
                }

                var rs = Battle.ResourceSystem;
                _money = $"{rs.GetResource(slot, KingArt.BattleLib.Resources.ResourceType.Requisition):0} requisition, {rs.GetResource(slot, KingArt.BattleLib.Resources.ResourceType.Power):0} power";
            });
            if (_phase < 3) return;
            // squads are not listed under their unit id (GetEntitiesOfIdentifier finds none): all units of the enemy slot near the place
            var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
            var all = es.GetBattleSlotEntities(enemy, new Il2CppSystem.Nullable<EntityType>(EntityType.Unit));
            var ids = new List<int>();
            for (int i = 0; all != null && i < all.Count; i++) ids.Add(all[i]);
            Jobs.Enqueue(() =>
            {
                var r = new Dictionary<int, (float, float, string)>();
                foreach (var id in ids)
                    if (Battle.SpatialSystem.TryGetPosition(id, out var at) && Math.Abs(at.X - X) < 60f && Math.Abs(at.Y - Y) < 60f) r[id] = (at.X, at.Y, SpawnTest.Health(id));
                _foes = r;
            });
        }

        // ---- display thread ----

        static void Say(int key, string text)
        {
            if (Said[key] == text) return;
            Said[key] = text;
            Plugin.Note(text);
        }

        static void To(int phase, string why)
        {
            _phase = phase;
            _at = _t;
            _next = _order = 0f;
            Plugin.Note($"two heroes {_t:0.0}s: {why}");
        }

        static Instance Find(H h)
        {
            foreach (var i in Overlay.All)
                if (i.Slot == SpawnTest.Slot && i.Holder != null && i.Shown && !i.Ghost && !i.Downed && i.Spec.Name == h.Model) return i;
            return null;
        }

        static void Buy(H h)
        {
            if (h.Option < 0) { Plugin.Note($"two heroes: {h.Id} cannot be bought: {h.Book}"); return; }
            Lobby.CurrentGame.StartProduction(h.Producer, Slot, (ProductionOptionId)h.Option);
            Plugin.Note($"two heroes {_t:0.0}s: bought {h.Id} from building #{h.Producer} (option {h.Option}); before it: {_money}");
        }

        static float Near(H h)
        {
            float best = 1e9f;
            foreach (var f in _foes.Values) best = Math.Min(best, (f.x - h.PosX) * (f.x - h.PosX) + (f.y - h.PosY) * (f.y - h.PosY));
            return best > 1e8f ? -1f : (float)Math.Sqrt(best);
        }

        static void Attack(H h)
        {
            int unit = h.Unit, best = -1;
            if (unit < 0) return;
            float bd = 1e9f;
            // the enemy nearest to the middle between the two, so that they fight side by side
            float mx = (_h[0].PosX + _h[1].PosX) / 2f, my = (_h[0].PosY + _h[1].PosY) / 2f;
            foreach (var f in _foes)
            {
                float d = (f.Value.x - mx) * (f.Value.x - mx) + (f.Value.y - my) * (f.Value.y - my);
                if (d < bd) { bd = d; best = f.Key; }
            }

            if (best < 0) return;
            Jobs.Enqueue(() => Battle.BehaviourSystem.OrderAttack(unit, best));
        }

        static void SpawnFoes(float x, float y)
        {
            int k = 0;
            foreach (var f in Foes)
                Lobby.CurrentGame.SpawnUnit(f, (BattleSlotId)SpawnTest.EnemySlot, 0, new Vectrics.Vector2D(x - (k / 3) * 7f, y + (k++ % 3 - 1) * 8f), (float)Math.PI / 2f, 1f,
                    KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
            Plugin.Note($"two heroes {_t:0.0}s: {Foes.Length} enemy squads at {x:0},{y:0}");
        }

        static string Row(H h)
        {
            var i = Find(h);
            var play = i == null ? null : CodiMoves.For(i);
            string doing = play == null ? "" : $" ({play.Action}{(play.Strike ? " STRIKE" : "")})";
            return $"{h.Model} unit #{h.Unit} at {h.PosX:0.0},{h.PosY:0.0} health {h.Health} order {h.Order}, model {(i == null ? "not drawn" : $"e{i.Entity} {i.State}{doing}")}, nearest enemy {Near(h):0.0} m";
        }

        internal static void Tick(float dt)
        {
            if (!On || _h.Length != 2 || Lobby.CurrentGame == null) return;
            while (Lines.TryDequeue(out var l)) Plugin.Note(l);
            if (_t == 0f && Overlay.Hooked == _hooked0) return; // the battle is not running yet
            _t += dt;
            try
            {
                Run();
            }
            catch (Exception e)
            {
                Plugin.Note("two heroes failed: " + e);
                _phase = 99;
            }
        }

        static void Run()
        {
            if (_phase >= 9 || _t < 4f) return;
            if (_t >= _ask)
            {
                _ask = _t + 0.25f;
                Ask();
            }

            var a = _h[0];
            var b = _h[1];
            float s = _t - _at;
            for (int i = 0; i < 2; i++)
            {
                if (_h[i].Book.Length > 0) Say(i, $"two heroes {_h[i].Id}: {_h[i].Book}");
                if (_h[i].Unit < 0 || _h[i].Seen) continue;
                _h[i].Seen = true;
                Plugin.Note($"two heroes {_t:0.0}s: {_h[i].Id} is on the field: unit #{_h[i].Unit}, health {_h[i].Health}");
            }

            switch (_phase)
            {
                case 0:
                    if (_t < 7f) return;
                    SpawnTest.Look(X, Y);
                    var slot = Slot;
                    Jobs.Enqueue(() =>
                    {
                        Battle.ResourceSystem.GrantResource(slot, KingArt.BattleLib.Resources.ResourceType.Requisition, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, 3000f, false, -1, default);
                        Battle.ResourceSystem.GrantResource(slot, KingArt.BattleLib.Resources.ResourceType.Power, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, 500f, false, -1, default);
                    });
                    To(1, "test money granted; " + _money);
                    return;
                case 1:
                    if (s < 1.5f) return;
                    Buy(a);
                    Buy(b);
                    To(2, "waiting for both");
                    return;
                case 2:
                    if (a.Unit < 0 || b.Unit < 0)
                    {
                        if (s > 150f) To(9, $"END: not both on the field after 150 s: {a.Id} {a.Book} | {b.Id} {b.Book}");
                        return;
                    }

                    To(3, $"BOTH ON THE FIELD: {Row(a)} | {Row(b)}");
                    return;
                case 3:
                    if (s >= _order)
                    {
                        _order = s + 5f;
                        SpawnTest.Look(X, Y);
                        for (int i = 0; i < 2; i++)
                        {
                            int unit = _h[i].Unit;
                            var to = new Vectrics.Vector2D(X, Y + (i == 0 ? -5f : 5f));
                            if (unit >= 0) Jobs.Enqueue(() => Battle.BehaviourSystem.OrderMoveTo(unit, to, new Vectrics.Vector2D(-1f, 0f)));
                        }
                    }

                    bool there = Math.Abs(a.PosX - X) + Math.Abs(a.PosY - Y) < 12f && Math.Abs(b.PosX - X) + Math.Abs(b.PosY - Y) < 12f;
                    if (!there && s < 60f) return;
                    SpawnFoes(X - 16f, Y);
                    To(4, $"at the place ({(there ? "both" : "time is up")}): {Row(a)} | {Row(b)}");
                    return;
                case 4:
                    if (s >= _order)
                    {
                        _order = s + 1.5f;
                        foreach (var h in _h)
                            if (!Fights(Find(h))) Attack(h);
                    }

                    // a picture whenever both strike close to each other, else one every 4 s
                    float apart = (float)Math.Sqrt((a.PosX - b.PosX) * (a.PosX - b.PosX) + (a.PosY - b.PosY) * (a.PosY - b.PosY));
                    if (s > 1f && (s >= _next + 3f || (s >= _next && apart < 16f && Fights(Find(a)) && Fights(Find(b)))))
                    {
                        _next = s + 0.8f;
                        Picture(a, b);
                    }

                    if (s > _wave + 10f && _foes.Count < 3)
                    {
                        _wave = s;
                        SpawnFoes((a.PosX + b.PosX) / 2f - 14f, (a.PosY + b.PosY) / 2f);
                    }

                    if (_both < 20 && s < 60f && a.Unit >= 0 && b.Unit >= 0) return;
                    int victim = b.Unit;
                    SpawnFoes(b.PosX - 12f, b.PosY);
                    To(5, $"{_shots} pictures, {_both} with both fighting; now {b.Id} #{victim} is brought down");
                    return;
                case 5:
                    if (s >= _order)
                    {
                        // he heals fast: a little health again and again until a blow lands; after 25 s the game's own kill order
                        _order = s + 1f;
                        Attack(b);
                        int low = b.Unit;
                        if (low >= 0 && s < 25f)
                            Jobs.Enqueue(() =>
                            {
                                if (Battle.CombatSystem.TryGetDamageModelId(low, out var dm)) Battle.CombatSystem.SetHealthRatio(dm, 0.002f);
                            });
                        else if (low >= 0)
                        {
                            Plugin.Note($"two heroes {_t:0.0}s: kill order for #{low}");
                            Lobby.CurrentGame.RequestKillEntity(EntityType.Unit, low);
                        }
                    }

                    if (b.Downed < 0)
                    {
                        if (s > 40f) To(9, "END: he did not go down in 40 s: " + Row(b));
                        return;
                    }

                    To(6, $"DOWN: {b.Id} lies as entity #{b.Downed}; {b.Book} | {a.Id} #{a.Unit}: {a.Book}");
                    return;
                case 6:
                    if (s < 8f) return;
                    Plugin.Note($"two heroes {_t:0.0}s: after 8 s on the ground: {b.Book}");
                    b.Seen = false;
                    Buy(b);
                    To(7, "bought again while he lies there");
                    return;
                case 7:
                    if (b.Unit < 0 && s < 90f) return;
                    To(9, $"END: {(b.Unit < 0 ? "he did not come back in 90 s" : $"HE IS BACK as unit #{b.Unit}, health {b.Health}")}, body {(b.Downed < 0 ? "gone" : "#" + b.Downed)}; {b.Book} | {a.Id} #{a.Unit}: {a.Book}");
                    return;
            }
        }

        /// <summary>He strikes or shoots right now. "Sync" alone is no proof: the Combat Director also turns and moves him in it.</summary>
        static bool Fights(Instance i) => i != null && (i.State == Anim.Melee || i.State == Anim.Fire || (i.State == Anim.Sync && CodiMoves.For(i)?.Strike == true));

        static void Picture(H a, H b)
        {
            Instance ia = Find(a), ib = Find(b);
            bool both = Fights(ia) && Fights(ib);
            string file = ia == null || ib == null ? "no picture" : GroupShot.Take(new List<Instance> { ia, ib }, 45f * (_shots % 8), 1.5f, 22f, $"two_{_shots:00}");
            _shots++;
            if (both) _both++;
            Plugin.Note($"two heroes {_t:0.0}s {file}: {(both ? "BOTH FIGHTING: " : "")}{Row(a)} | {Row(b)}; {_foes.Count} enemy units near");
        }
    }
}
