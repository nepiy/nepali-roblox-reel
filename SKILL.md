---
name: nepali-roblox-reel
description: Make or change a vertical Roblox-style 3D animated story reel in Nepali, from script to finished video and cover, with Blender, ElevenLabs voices, original music and one-word captions. Use for any new reel or episode in this style, its script, character looks, places, voices, render or cover, or a change to a finished one, even if the skill isn't named. Not for flat cartoon shorts (use cartoon-3d-short).
---

# Nepali Roblox-style story reel

Produces a 1080x1920, 30 fps story reel: Roblox-style characters in colourful Nepali places, Nepali dialogue, quiet original music, soft effects, romanised one-word captions, and a cover image.

This skill holds the method, a setup script and the tools. It contains no story or jokes, and none should be added: every episode gets a new story, and old ones stay private to their own folders. Take the story from the user, or write a fresh one when they ask.

## Work in stages, with the user's yes between them

Looks usually change once the user sees them, voices cost credits, and a full render takes hours. Settling each stage first avoids paying twice.

| # | Stage | Show the user | Wait for a yes? |
|---|---|---|---|
| 1 | Script | full script | yes |
| 2 | Character looks | line-up, heads side by side, one sheet each | yes |
| 3 | Places | contact sheet of every place and light | yes |
| 4 | Voices | one joined voice track | yes, **before recording** and again after |
| 5 | Shot stills | contact sheet of every shot | yes, before the full render |
| 6 | Render, sound, captions, cover | finished MP4 and cover | no |

A clear instruction such as "start the animation" covers the stages it names. Script approval alone does not allow voice recording.

If the user asks for render status, reply with frames done, percent and time left. Do not build preview clips; they slow the render down.

## Skills, connectors and programs

Everything the tools need is installed by one script in this skill. It uses Blender if a recent one is already there and otherwise downloads it from blender.org, checks it, and adds Python, its packages and ffmpeg. It needs no password and no Homebrew, and keeps everything in `~/.nepali-reel`.

On a new computer, look first, tell the user what will be downloaded (about 0.6 GB when nothing is there), and run it once they agree. On a Mac:

```bash
bash ~/.claude/skills/nepali-roblox-reel/setup/setup.sh --check
```

```bash
bash ~/.claude/skills/nepali-roblox-reel/setup/setup.sh
```

On Windows (the same two steps, from PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\nepali-roblox-reel\setup\setup.ps1" -Check
```

```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\nepali-roblox-reel\setup\setup.ps1"
```

- Mac: needs Apple silicon (M1 or newer), 5 GB free and ideally 16 GB of memory. Blender 5 does not run on Intel Macs.
- Windows: 10 or 11, 64-bit, with an Intel or AMD processor (not ARM), 5 GB free, ideally 16 GB of memory and an up-to-date graphics driver. The whole path was tested on a Windows machine, also with a Nepali user name: setup, characters, a place, voices, stills, a draft video and the cover. That machine had no graphics card, so how fast a normal PC renders is not known; time one still before promising an hour. If Blender itself stops, update the graphics driver first, then try `$env:BLENDER_ARGS = "--gpu-backend opengl"` (or `vulkan`) before the step. Put paths in quotes, because Windows user names often have a space.
- Voices: the user adds the ElevenLabs connector in the Claude app's connector settings and signs in themselves. It needs their own ElevenLabs account and spends its credits. No script can do this part. Everything except recorded voices works without it.

### Skills used alongside this one

None of these is required for a reel. Load one only when its job comes up.

| Skill | Use it for | Install |
|---|---|---|
| `cartoon-3d-short` | flat cartoon shorts in a 3D world (three.js and Remotion); its script and checking advice also helps here | `git clone https://github.com/mromidev/claude-animated-shorts.git ~/.claude/skills/cartoon-3d-short` |
| `hyperframes` (with `hyperframes-cli`, `hyperframes-registry`) | 2D, hand-drawn and motion-graphics videos made from web pages | `npx hyperframes skills update` (large download, allow several minutes) |
| `ponytail` | small, simple code fixes | `npx skills add DietrichGebert/ponytail --skill ponytail -g -a claude-code -y` |
| `skill-creator` | making or improving skills like this one | `npx skills add anthropics/skills --skill skill-creator -g -a claude-code -y` |

### Optional: live control of Blender

The reels run Blender from scripts, so this is only for trying things by hand in an open Blender window. The first line installs `uv`, the second adds the connector, the third adds its Blender add-on.

```bash
brew install uv   # Windows: winget install astral-sh.uv
claude mcp add blender --scope user -e DISABLE_TELEMETRY=true -- uvx mcp-for-blender
uvx mcp-for-blender install-addon
```

### Installing this skill on another computer

Copy the whole `nepali-roblox-reel` folder (`SKILL.md`, `setup`, `engine`) to `~/.claude/skills/`, restart Claude Code, then run the setup above.

## Starting point: the tools

Look in saved memory, or ask, whether the user already has a reel project with its own tools and characters. If so, copy its newest episode instead and use its file names. Otherwise start from the bundled engine:

```bash
~/.nepali-reel/bin/reel new ~/my-reel
```

This copies the engine into a new folder, one folder per episode. Run every later step inside that folder with `~/.nepali-reel/bin/reel <step>`; with no step it lists them all. On Windows the same command works in Git Bash, and in PowerShell it is `& "$env:USERPROFILE\.nepali-reel\bin\reel.cmd" <step>`.

| File | Job | For a new reel |
|---|---|---|
| `story.py` | lines, captions, shot list, music, effects, cover words | replace everything |
| `looks.py` | faces, clothes, fabrics and signs to paint | replace everything |
| `cast.py` | one function per character | replace everything |
| `places.py` | one function per place, and its cameras | replace everything |
| `animate.py` | one function per shot | replace everything |
| `score.py` | the song | new `PROG` and `TUNE` |
| `shapes.py`, `hair.py`, `paint.py`, `faces.py`, `words.py`, `scenery.py` | building blocks for bodies, hair, clothes, faces, lettering and sets | reuse, add to them |
| `stage.py`, `gait.py`, `hairmove.py`, `clock.py` | posing, planted feet and walking, camera, render loop, moving hair, blinks, timing | reuse |
| `voice.py`, `faster.py`, `mix.py`, `captions.py`, `check.py`, `reel.py` | voices, sound, captions, checks, the step runner | reuse |

The boy, girl, lane and two greeting lines in the engine are plain examples that show how the parts fit together. Never ship them as they are: design new characters and places for the user.

## 1. Script

- Plan about 55–90 seconds. Longer works only if the voice hardly ever stops: aim for speech in about 80% of the reel and no silence over about 1 second, except a beat that needs it.
- Open on the problem or hook. Cut every beat that does not move the story.
- Every joke must make sense to a first-time viewer. Name the thing in the spoken line and set up the situation before the punchline. Do not rely on labels on props.
- If the series has a lead character, keep them leading. Ask before adding or dropping a spoken self-introduction.
- Write natural spoken Nepali and check the grammar (byakaran) and spelling word by word. Give the user the Nepali lines, who speaks, what is seen, and the place and light of each scene.
- Use real Nepali places with correct local detail, and new places each episode.
- Number the lines by speaker (`k01`, `g01`, …). Everything later hangs on these ids.

## 2. Character looks

Keep from episode to episode: Roblox style, and the big coloured anime irises. Change for everyone, the lead included: outfit, hairstyle and skin tone.

- **Never human-like.** Simple Roblox bodies, rounded heads, painted faces, matte skin, realistic painted fabric. Modern, unique clothes.
- **Everyone distinct.** Different face, hair outline, build, clothes and one accessory each, extras included. Compare the heads from the front; a ponytail that only shows from behind does not count as a difference.
- **Hair** is one full mass of broad, layered, pointed locks over a solid `shell`. No tubes, no thousands of thin strands, no gaps. Check it from above as well.
- **Girls** are slim and smooth, never blocky: gentle shoulders, natural waist, slender tapered arms, rounded C-shaped hands, smooth oval head, soft swept fringe. Each girl gets her own hairstyle.
- **Legs** have a thick thigh, a square knee, a narrow ankle and cloth folds. Even tubes read as pipes, and beige cloth reads as bare skin in warm light. Build them with `trouser()` (`baggy()` uses it): the knee folds into a square corner by itself. It needs two pictures from `looks.py`, `<name>` and `<name>_cuff` for the turned-up hem.
- **Skirts and long shirts** go through `coattail()`, so they swing with the legs and drape over the lap when someone sits.
- **Expressions** per face: neutral, happy, laugh, smile, sad, shock, annoyed, smug, soft, talking versions, `blink` and `half` (half-closed lids), with sad and tearful blinks so a sad face stays sad.
- Pillow puts the Nepali short-i sign (ि) in the wrong place. Draw Devanagari with `words.py` and read every painted word at full size.

Render with `reel looks`, `reel looks heads` and `reel looks <name>`; pictures land in `pictures/`. Look at front, three-quarter and side views, and seated legs if anyone sits.

## 3. Places

- Build new places every time; viewers notice repeats.
- Every camera direction needs a background: houses, trees, hills, walls, painted clouds. Match the region (no hills in the plains).
- Houses are clearly taller than people and streets are wide.
- Use a colourful, warm palette and several times of day. No all-blue night; use sunset, lamps and coloured lights.
- Build scenery from merged low-polygon pieces, using a quarter of the polygons for small objects.
- Keep see-through surfaces separate from the joined scenery. Joining them made each frame over ten times slower.
- Many small lamps can overflow shadow memory. Turn off shadows on the weak ones.

Render with `reel place <name>:<view> <light>`, for example `reel place lane:0 day`. The lights are `day`, `gold` and `sunset`.

## 4. Voices

Ask first, then record **one take per line** (`generations_count: 1`). Re-record a line only when the user says it is bad. Report the credits used.

Pick one voice per role and note its name, id, model and delivery in the project, not in this file.

- For a new role, listen through existing free samples and propose one voice. Ask which voices the user dislikes, and never use anyone's personal voice clone unless asked.
- `eleven_v4` suits a lively lead with delivery tags such as `[cheerful]`; `eleven_v3` works for calmer roles at natural speed.
- Keep one steady tag on a lively voice even in soft lines; `[softly]` or `[warm]` alone can drop it an octave. Avoid `[shouting]`, `[excited]` and `[angry]`: they can sound harsh and buzzy.
- Clean gently: trim the ends and shorten only real silences (38 dB under the voice). Never cut quiet syllables. Do not boost around 3 kHz.
- If a voice needs to be quicker, speed up only that one, to 1.4x at most, with the bundled pitch-keeping stretcher, never ffmpeg `atempo`. Get the rest of the pace from tight gaps between lines, about 0.1–0.4 s, with longer ones at scene changes.
- Save raw takes, cleaned takes and word times, so everything can be rebuilt without spending credits.

Order: write `LINES` in `story.py` → record, using exactly the text in `LINES` → save the finished results (the prompt, url and word times of each take) in a text or JSON file → `reel voices <file>` → send `audio/voices_all.mp3`. MP3 files named after their line id work too. Set `speed` per line in `story.py`.

## 5. Timing

`clock.py` is the single source of time. Shots, mouths, effects, music and captions all read from it, so a changed line moves everything together.

- `AT[line]` is when a line starts, `W(line, n)` when its nth word starts, `Z(line)` when it ends.
- `SHOTS` in `story.py` lists `(name, light, start)`, with starts written relative to words, such as `c.W("k01",1)-.05`, never as fixed seconds.
- Keep every shot over half a second. Cut on the word or action that matters.
- `say` holds the captions: one romanised word per spoken word, with `/Y /R /G /O /B /P` for colour on key words. The counts must match the recording.

Until voices exist, the times are estimated from syllables, so shots can be planned first. Run `reel clock` and read the list of shots and words before animating.

## 6. Animation

Each shot is a function `s<name>(t, d)`: `t` is seconds into the shot, `d` its length. It places people, poses them, sets expressions and moves the camera. Useful helpers in `stage.py`: `place`, `sit_`, `walk` (real steps along a path: `walk("A", lambda s: (x, y, yaw), t)`), `arms`, `sign` (timed gestures), `head`, `nod`, `expr`, `hold` (a prop in the hands), `vis`, `toward`, `rise`, `bump`, `add`, `cam`, `push` (slow camera move).

- People face whoever they speak to, with body and head, never the camera. Use `toward(x, y, tx, ty)` for the angle.
- Nobody crosses in front of a face, and no prop or passer-by comes close to the lens.
- Vary camera height, distance and side. Keep some movement in every shot.
- Blinks go half → closed → closed → half, and each person has their own rhythm.
- Ease between poses. No change of pose, such as kneeling to walking, may happen in one frame; ease with `rise` and `mix`.
- Feet stay on the ground: `walk` plants every step, and `gait.plants(J, {"L": .3, "R": -.2})` sets a wide stance. Hands really touch what they hold, and nothing sinks into a seat.
- Keep faces and important action clear of the caption line (y ≈ 1390).

Check in rounds: `reel stills` makes a numbered contact sheet in `stills/`, fix, repeat. `reel stills <shot,shot> .1,.5,.9` shows chosen moments of chosen shots. Then show the stills and wait for the go-ahead.

## 7. Full render

1. Run `reel frames 0,30 test`, note the time per frame, and look at the pictures at full size.
2. `reel render` runs one to three Blenders depending on the computer's memory. If it starts to swap, use fewer: `WORKERS=1`.
3. Give the user an estimate from the measured speed.
4. Start `reel render` in the background; `reel status` gives frames done and percent. Settings are 24 samples, JPEG quality 95. Each Blender restarts after 110 frames to free memory, and finished frames are skipped, so an interrupted render can simply be started again.
5. Meanwhile, prepare the music, mix and cover, but nothing heavy.

Because finished frames are skipped, a changed shot needs its frames rendered to another folder: `reel frames 120,121,122 fix`. Look at the result, back up the old frames, then copy the new ones into `frames/`.

## 8. Sound

- Write original music in code (`score.py`), with instruments that suit the place. It stops dead on shocks and punchlines and returns softly.
- Set music about 18 dB under the voices, lower while someone speaks.
- Use soft, short effects tied to story moments in the clock. No place sounds (water, birds, traffic) unless asked, and no sliding whistles.
- Finish at −14 LUFS with peaks at or below about −1 dB. Run `reel sound`; it prints how far each line sits above music and effects; raise any line that is close.

## 9. Captions, video and cover

- `reel finish <episode>.mp4` checks the frames, adds the captions and encodes H.264 (CRF 17) with AAC. `reel cover <cover>.jpg` makes the cover.
- Captions are bold capitals (Futura on a Mac, the bundled Poppins elsewhere) with a black outline, one spoken word at a time, no stray commas. Check the romanised spelling against the Nepali.
- The cover is its own high-quality render of the leads in a clear, curious moment, with a short title. Keep all words between y 240 and 1680, the part Instagram shows on the profile grid. Hands and props must not cover faces.

## 10. Check before sending

- The check inside `reel finish`: no missing, damaged, dark or flickering frames. Look at every entry under "jumps": it is either an intended camera change or a pose that snaps.
- Contact sheets of the full frames (`check.py sheet frames 30`): look at faces, hands, signs, backgrounds and strange objects in view.
- Finished file: 1080x1920, 30 fps, sound and picture the same length, no black sections, loudness as above.
- Look at captioned stills from every scene.
- You cannot hear the result. Say that sound was measured, not listened to, and ask the user to play it once.

Send the MP4 and cover together with the length and anything you could not check. Then record in memory what was approved, what was rejected and why, so the next episode starts from there. Keep the episode folder's code, voices and mix even if the frames are deleted later.

## When the user wants a change

Ask for or find the moment, map it to a shot with `clock.shot_at(seconds)`, change only that shot, and render only its frames. Then run the check and the captions step again. Only a changed line needs new credits, and it shifts every later frame, so say that before recording.
