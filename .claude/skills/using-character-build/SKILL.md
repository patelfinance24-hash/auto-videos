---
name: using-character-build
description: Builds realistic 3D human characters entirely from code and makes them move - walk, talk with lip-sync, blink, gesture, show emotion - using Blender's Python module and free CC0 human parts, on a normal CPU. Use whenever the user wants to create, design, redesign, dress, pose, animate or lip-sync a realistic person or human-like character with code (for a story, reel, film, game cutscene or test), asks for characters that "look like real people, not cartoon", or says "using character build". Covers only the characters; sets, story, music, captions and editing are outside this skill.
---

# Using character build

Characters only: how a person is made, and how that person moves. If the task also needs a location, script, music or editing, do those separately and use this skill for the people in it.

**How it works.** MPFB (the MakeHuman generator inside Blender) makes an anatomically correct body with a skeleton and face shapes. Code changes its age, build and features, and adds photo skin, hair grown strand by strand, clothes and jewellery. Movement is plain functions of time: each frame sets joint angles, hand and foot targets and face shapes, and breathing, blinking and lip-sync are added automatically.

## Rules

- **New people every time.** The examples show the method. Design a fresh face, build, hair and outfit for each project unless the user asks for a returning character.
- **Get approval before animating.** Send the `face` and `full` pictures of every character and wait for a yes. Animation takes far longer than a redesign.
- Dressed adults only, nothing sexualised, and no copy of a real person's face. Decline that part and offer a tasteful version.
- **Look at the pictures you render.** Most faults (skin through cloth, odd palms, hair through a collar) are obvious to the eye and invisible in the logs.

## Steps

Paths below are relative to this skill's folder. Work in a separate project folder, not inside the skill.

1. **Set up, once per machine**: `bash scripts/setup.sh`. It downloads about 1.3 GB, uses about 2.5 GB, and prints `READY` and the Python to use. Set `CHARBUILD_HOME` to change the location. Then `PY=${CHARBUILD_HOME:-~/.cache/character-build}/venv/bin/python`.
2. **Choose parts**: `$PY scripts/library.py clothes -o sheet.jpg` makes a picture sheet you can look at (also `skins`, `eyebrows`). `$PY scripts/library.py targets nose` lists face shapes.
3. **Write a cast file**: one function per person, ending in `return h`. Start from [examples/cast_example.py](examples/cast_example.py): an older man in library clothes, a young woman with long hair, and a woman in a simulated saree. All options are in [references/build.md](references/build.md).
4. **Build and look**: `$PY scripts/build.py cast.py <name> --out chars`. About 30 seconds each. Fix and repeat until it is right, then render `--size 1080x1440 --spp 48 --shots face,full,smile,fear` for the user. **Stop and get approval.**
5. **Voices (if they talk)**: `$PY scripts/voice.py line.mp3 --text "exact words"` makes the lip-sync file. Pass `--words words.json` when the voice tool or a transcriber gives real word timings; the result is clearly tighter. Hindi (Devanagari) and Latin letters work.
6. **Write a clip file**: start from [examples/clip_example.py](examples/clip_example.py). Ready-made moves and how to write new ones are in [references/move.md](references/move.md).
7. **Test stills first**: `$PY scripts/animate.py clip.py --chars chars --size 360x640 --t 0.5,1.2,2.0`. Pick the moments where something changes. Two seconds each, so check many.
8. **Render**: the same command without `--t` and `--size`. Frames are saved one by one; run it in the background, and if it stops, run it again and it continues. The result is `out/<clip>.mp4` with the voices in place. At 1080x1920 expect roughly 15-20 s per frame on 4 cores, 12 frames per second of film.

To use a character in another Blender scene, load it with `Char('chars/<name>.blend')` from `scripts/character.py`, or append the .blend in the Blender app.

## Faults seen before, and the fix

| Fault | Fix |
|---|---|
| Looks blurry | Render at final size, never enlarge. No camera blur. `animate.py` already keeps hair about a pixel wide and strengthens skin relief |
| Looks like a doll or cartoon | Raise `wrinkle` and `pore`, lower `val`, use several small face targets of 0.2-0.6 instead of one at 1, make age and weight uneven, light from one side |
| Skin or an under-layer shows through clothes | Put lower layers on first and pass `over='pants'` for what goes on top. `build.py` separates layers and hides covered skin |
| Hair goes through clothes | Give the garments to `grow(h,[h.b,shirt],...)` |
| Grey hair turns blond | Use `hair_mat('grey',col=(.23,.22,.21))` |
| Skirt or saree ends above the floor | `C('name',ground_hem=True)` |
| Barefoot by accident | Add `clothes(h,'shoes','shoes04',weave=0,bump=0)` |
| Feet slide | Use `walk()`; do not move `place()` by hand while standing |
| Hand goes to the wrong place | Use `hand_to` / `hand_at` with a target instead of guessing arm angles |
| Stiff, robotic | Never hold everything still: overlap moves by 0.1-0.3 s, let eyes move first, then head, then body |
| Machine runs out of memory | One full-size render at a time |
