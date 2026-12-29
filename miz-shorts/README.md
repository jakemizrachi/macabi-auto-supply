# Miz Shorts

Two ten-episode seasons of vertical stickman comedies (1080×1920, 30 fps, H.264/AAC) drawn by a small animation engine. Everything here is editable, and every frame is reproducible.

## Season 1: Every Lie Makes Him Taller

| # | File | Episode |
|---|---|---|
| 1 | `Every_Lie_Makes_Him_Taller.mp4` | Every Lie Makes Him Taller |
| 2 | `EP02_Every_Excuse_Makes_Him_Smaller.mp4` | Every Excuse Makes Him Smaller |
| 3 | `EP03_Every_Brag_Inflates_His_Head.mp4` | Every Brag Inflates His Head |
| 4 | `EP04_Everything_He_Says_Happens_Literally.mp4` | Everything He Says Happens Literally |
| 5 | `EP05_Everyone_Can_See_His_Thoughts.mp4` | Everyone Can See His Thoughts |
| 6 | `EP06_Every_Calm_Down_Makes_Her_Bigger.mp4` | Every "Calm Down" Makes Her Bigger |
| 7 | `EP07_Every_Snooze_Skips_Ten_Years.mp4` | Every Snooze Skips Ten Years |
| 8 | `EP08_Every_Chore_He_Dodges_Makes_a_Clone.mp4` | Every Chore He Dodges Makes a Clone |
| 9 | `EP09_The_Lie_Curse_Is_Contagious.mp4` | The Lie Curse Is Contagious |
| 10 | `EP10_The_Last_Lie.mp4` | The Last Lie |

## Season 2: The Elevator With Infinite Floors

Episodes are numbered 201 to 210 in the code (`episodes/ep201.py` is episode 1). Dialogue is in `episodes/scripts_elevator.py`; the elevator, doors, talking floor display, key, gold effect, security-camera look and crowds are in `engine/lift.py`.

| # | Code | File |
|---|---|---|
| 1 | 201 | `ELEVATOR_EP01_Never_Press_Floor_0.mp4` |
| 2 | 202 | `ELEVATOR_EP02_The_Floor_of_Zombies.mp4` |
| 3 | 203 | `ELEVATOR_EP03_The_Floor_of_Money.mp4` |
| 4 | 204 | `ELEVATOR_EP04_The_Floor_of_Giants.mp4` |
| 5 | 205 | `ELEVATOR_EP05_The_Backwards_World.mp4` |
| 6 | 206 | `ELEVATOR_EP06_The_Floor_of_Evil_Twins.mp4` |
| 7 | 207 | `ELEVATOR_EP07_The_Floor_of_Nightmares.mp4` |
| 8 | 208 | `ELEVATOR_EP08_The_Missing_Friend.mp4` |
| 9 | 209 | `ELEVATOR_EP09_The_Creator.mp4` |
| 10 | 210 | `ELEVATOR_EP10_Were_Finally_Home.mp4` |

The finished MP4s are not stored in git (too large). Render them with the commands below.

## What is where

| Path | What it holds |
|---|---|
| `engine/rig.py` | The character models: proportions, 34 poses, 18 expressions, 16 cast members. **Start here to reuse a character.** |
| `engine/stage.py` | Actors, camera, lip sync, walk cycles, light, shadows, captions, frame painter |
| `engine/sets.py` | Lighting, shadow direction and moving details for each background |
| `engine/props.py`, `engine/kit.py` | Cars, airplane, helicopter, height counter, lettering, thought bubbles, animals, bed, desk… |
| `engine/audio.py` | Synthesised sound effects, original music, final mix (-14 LUFS) |
| `engine/voices.py`, `engine/perform.py` | Voice cast, recording, take checking, letter-by-letter timing |
| `engine/make_plates.py`, `engine/upscale.py` | Background painter and upscaler |
| `engine/model_sheet.py` | Draws `assets/model_sheet.png` and `assets/cast_sheet.png` |
| `episodes/scripts.py` | All dialogue |
| `episodes/ep01.py` … `ep10.py` | Staging and timing of each episode |
| `assets/plates`, `assets/audio` | Finished backgrounds and voice recordings |

## Render

```bash
pip install -r requirements.txt        # ffmpeg must be on the PATH
python engine/render.py 1 --out out --name Every_Lie_Makes_Him_Taller
python engine/render.py 1 --from 3 --to 8 --out out     # just a few seconds
python engine/render.py 1 --sheet 0,70,2 --out out      # contact sheet, one frame every 2 s
```

A 60-second episode takes about 5 minutes on 4 CPU cores. No GPU, account or paid service is needed.

## Change a joke or make episode 11

1. Add the lines to `episodes/scripts.py` (`L[11] = [...]`).
2. Record them: `MIZ_AUDIO=assets/audio python engine/perform.py 11`. This needs `requirements-models.txt` and the voice models (see below).
3. Copy an episode file, e.g. `ep04.py`, to `ep11.py` and stage it:

```python
s = e.shot('street_night', cam(1.1, 540, 960))            # background, camera (zoom, x, y)
m = s.add('main', 'hips', 'smug', x=740, y=1345, yaw=-1)  # who, pose, expression, position, facing
e.say('m1', m)                                            # voice + lip sync + captions
m.grow(3, dur=.6)                                         # legs stretch to 3x, everything else stays the same size
e.sfx('boing'); s.shake(14)
```

Times are relative to where the story clock is; `e.wait(1.2)` moves it on.

## Models needed only for new voices or backgrounds

Set `MIZ_MODELS` to a folder holding them. Rendering existing episodes needs none.

| Job | Model | Licence |
|---|---|---|
| Voices | Chatterbox Turbo (ONNX) | MIT |
| Reference voices (synthetic blends, no real person) | Kokoro 82M | Apache-2.0 |
| Take checking, timing | faster-whisper small.en, wav2vec2-base-960h | MIT, Apache-2.0 |
| Backgrounds | FLUX.2 klein 4B | Apache-2.0 |
| Upscaling, depth | Real-ESRGAN animevideov3, Depth Anything V2 Small | BSD-3-Clause, Apache-2.0 |

Caption font: League Spartan, SIL Open Font License (`assets/fonts`). Sound effects and music are generated by `audio.py`; no samples or recordings are used.
