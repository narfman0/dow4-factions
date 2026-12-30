# Legs that match the ground

The plugin plays a model's walk clip at `unit speed / moveSpeed` (`plugin/Overlay.cs`), so that the feet stay where they are set
down. `moveSpeed` in `mapping.json` is the ground speed the clip was made for, at the model's size in the game.

## The fault (player feedback, 2026-12-30; in every release up to 0.5.0)

181 walking models had no `moveSpeed`. The plugin then takes 3 m/s, while most of their clips are runs made for 4 to 12 m/s. Infantry runs
at 5.5 m/s, so a Chaos Marine's clip (made for 9.6) was played at 1.83x instead of 0.57x: 6 steps a second instead of 2. 109 models moved
their legs more than 1.5x too fast, 35 of them more than 3x. Models with a value set by hand were right.

## The fix

- Every model with a `move` clip has a `moveSpeed`, in `mapping.json` and in the `mapping` block of `sources.json`.
  162 are measured from the built model, 19 are set by eye (flyers, robes, gallops). 50 got 3 written out, which changes nothing: clips made for
  3.3 m/s or less, whose legs would go faster with the true value, and models that drive, hover or crawl.
- The clip is slowed down to 0.45x at most (0.6x before). The longest strides, the Terminator lords of the Death Guard and World
  Eaters, need 0.36x and 0.47x.
- Local stand-in models without a value of their own take the pack's value: seven got their own (`tools/sm2.json`, `tools/battlesector.json`).
- Unit speeds and balance are untouched.

## For a new model

`tools/leg_speed.py <pack repo>` measures the speed of the planted foot and prints what to write; `BY EYE` marks what it cannot read
(`--joints` lists the lowest joints). A model that floats gets its unit's run speed. `tools/pack_check.py` (2f) names every model without the
value.

## What was checked

| What | Result |
|---|---|
| All 162 measured models, reckoned with the new values and limit at run and at charge speed | none above 1.25x (Death Guard Lord 1.24x, before 4.12x) |
| Way a planted foot slides per step, reckoned from the clips, median of the 162 | 0.16 m, before 0.47 m |
| Filmed before and after, normal speed: Chaos Marines, Berzerkers, Battle Sisters, Repentia, Dark Eldar Warriors, Incubi | the legs go at 0.6 to 0.7x (Chaos Marines 0.6x, Sisters 0.67x, before 1.8x) or 0.9 to 1.4x for the shorter strides (before 1.8 to 2x); charging Berzerkers 1.1x (before 2.2x, the limit); a planted foot no longer slides visibly. Runs `legs-before-*` and `legs-after-*`, side by side in `out/runs/legs-film/` |
| Set by eye, filmed after: Wrack, Haemonculus, Great Beast, Talos, Angron, World Eaters Prince | no racing, no feet that visibly slide |
| Custodes, Votann, Tyranids | no value of a walking model changed, and the new lower limit changes nothing at run speed; a whole match with a Custodes computer player (`legs-match-cus`), won, no plugin fault |
| Retreat | ordered as a retreat, the units go back at their run speed, so with the same legs as walking |
| The commit as merged | Tau match with 3e774a2 (`legs-match-tau`), won, no plugin fault; the films before it with 27f2bd3 and 47fd219, same leg code |

Not checked: the other by-eye models and the stand-in models in the game (reckoned only).

Left as they are: units faster than their clip allows (limit 2.2x), whose feet slide forward as before: the Dark Apostle and Confessor on
the Chaplain's bike (16 m/s), Warlock, Arco-flagellants, Juggernaut. Eldar Guardians keep their feet still while they are flat, but take 4 steps a
second; if that looks hurried, 5.5 instead of 3.8 is the value to try.
