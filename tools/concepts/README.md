# Concept review

A small web app that keeps drawing concept pictures for a pack's units on a GPU box and lets you say yes or no to each one.
Approved pictures get four turnaround views (front, back, left, right), which are the input for a 3D generator.

```
/usr/bin/python3 tools/concepts/server.py --pack ~/workspace/dow4-chaos --pack ~/workspace/dow4-votann \
    --start-cmd <script that starts ComfyUI on the GPU box> --busy-cmd <script that exits 0 while a game runs there>
```

Then open `http://<this machine>:8790`. Needs Python 3 with Pillow and a ComfyUI that answers at `--comfy`
(default `http://127.0.0.1:18188`, a tunnel to the GPU box). No login: keep it on the home network.

Several packs can be given; the list in the header chooses the one that is drawn and reviewed. Only that one uses the GPU.

The GPU box is somebody's desk machine, so the app never takes it by itself:

- It never starts the image server. When that is off, the header shows **Start the GPU box**; the click is refused while a game runs.
- While `--busy-cmd` reports a game, the running job is interrupted, the models are unloaded and drawing waits. It goes on afterwards.
- **Pause and free the GPU** does the same by hand.

## What it does

- Each unit has a **brief**: our own description of the unit in plain words. The brief, the pack's colour line and a fixed style
  ending make the prompt. Edit a brief in the app; the next pictures use it.
- For every unit that is ticked it keeps a few pictures waiting (`waiting per unit`), and draws a new one whenever you vote.
  A unit stops by itself after its first yes; tick it again for more.
- **Yes** keeps the picture and orders its four views. **No** deletes the full picture (a small one stays under Rejected).
  **More** orders two variants of that picture.
- Under **Approved**, look at the four views and press **Views good**, or **Redraw views**. `GET /api/export` lists the
  approved pictures with accepted views: that list is what goes on to the 3D step.
- With nothing to draw for five minutes the models are unloaded.

## Where a picture comes from

Every picture records what it was drawn from, and the card shows it:

| Drawn from | How | Speed | Credit |
|---|---|---|---|
| brief over our dummy figure | the fast model draws over a plain grey figure (builds: human, marine, stocky, heavy) that only gives build, pose and framing | about 6 s | ours |
| brief only | the fast model from the text alone (vehicles, or figures in a free pose) | about 6 s | ours |
| the current model, redrawn fast | the fast model draws over the pack's present model at 0.55 to 0.68 strength: shape, pose and colours stay | about 9 s | stays with the maker of that model |
| the current model, redrawn by the slow model | the edit model redraws the pack's present model (`out/portraits/<model>.png`) with more detail | about 90 s | stays with the maker of that model (`reference_credit` in the brief file) |

"Both in turn" draws one of ours, then one redrawn fast, so the two lie side by side for the choice.
`setting` in the brief file (for example the game world's name) is put with the unit's title before the brief: the fast model knows
many settings by name, which helps figures more than vehicles.
A variant, and the views of a picture, inherit its origin. The point of the record: a unit whose concept was redrawn from somebody
else's model is still "after" that model, and its credit line has to stay. Only units drawn from our own words can drop it.

## Antigravity as the source

A pack with `"engine": "antigravity"` in its brief file gets its first pictures from the Antigravity CLI (`--agy-cmd`), which draws far
better than the local models and needs no GPU box. Pictures have a quota of their own, which `agy usage` does
not show; on the free plan it was used up after 6 pictures and comes back after a week. So:

- every ticked unit gets **one** waiting picture at a time, and the header shows what is left of the week;
- **No** asks what is wrong, and the next try is told; **Change** asks what to change and draws an edited version of that picture;
- when the pictures are used up the header says when they are back, and nothing is tried until then;
- drawing stops at `--agy-reserve` of the general allowance (10% by default), and waits ten minutes after any other failure.

**Copy prompt** gives a unit's full text for another picture generator; **Add a picture** (or paste, or drop) brings the result in, marked "added by hand".

`look` in the brief file is the style text every unit shares; it can be edited in the app under "All units".
The four views of an approved picture still come from the slow local model. Run the CLI unmodified; its sign-in is not for other software.

## Gemini API as the source

The same image model, paid by the picture (about $0.13). With `--gemini-key <file>` the app uses it as soon as that file holds a key, without a
restart, and goes back to Antigravity when the file is gone. It counts its own spending and stops at `--gemini-limit` dollars a month (10 by default).
Keep the key file outside every repository and readable by you alone.

## Files

- `<pack>/art/concepts.json`: pack id, colour line, `reference_credit`, and the units (`id`, `title`, `kind` figure or object,
  `build` stocky, human or heavy, `model` = model key for the current picture, `brief`, `source`, `active`). New units in this file
  appear on the next start; a unit already known keeps the brief edited in the app.
- `--data` (default `~/.cache/dow4-build/concepts`), one folder per pack: `state.json` (votes, briefs as edited), `img/`, `thumb/`.
  Art: never commit it.
- `antigravity.py`: the calls to the Antigravity CLI and its allowance.
- `gemini.py`: the calls to the Gemini API, its spending count, and the choice between the two.
- `engines.py`: the ComfyUI graphs and model file names (`MODELS`), the dummy figure, the view prompts.

## Models

Fast model: an SDXL checkpoint (image-to-image over the dummy at 0.84 to 0.92 strength, or text only), followed by a detail pass
(the picture enlarged 1.5 times and sampled again at 0.4). If the server refuses the detail pass the app goes on without it and says so. Slow model:
Qwen-Image-Edit 2509, for variants, views and redraws. Both must already be in the ComfyUI on the GPU box.
