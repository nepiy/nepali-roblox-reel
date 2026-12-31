# Nepali Roblox-style story reel

A skill for [Claude Code](https://claude.com/claude-code) that makes vertical 3D animated story reels in Nepali, from script to finished video and cover. It includes the Blender tools and a setup script that downloads the programs they need.

## Install

```bash
git clone https://github.com/nepiy/nepali-roblox-reel.git ~/.claude/skills/nepali-roblox-reel
```

On Windows, run this in PowerShell instead (it needs [Git for Windows](https://git-scm.com/download/win)):

```powershell
git clone https://github.com/nepiy/nepali-roblox-reel.git "$env:USERPROFILE\.claude\skills\nepali-roblox-reel"
```

Restart Claude Code, then say: "Set up the nepali-roblox-reel skill and make a new reel."

## What you need

| What | Why | Cost |
| --- | --- | --- |
| Claude Code with a Claude plan that includes it (Pro or higher), or an API account | writes the script with you and runs every step | paid; the free Claude plan does not include Claude Code |
| An ElevenLabs account, connected in the Claude app | the voices | the free plan is for non-commercial use and asks you to credit ElevenLabs; a paid plan is needed for commercial use. Check their current terms |
| A Mac with Apple silicon (M1 or newer), or Windows 10/11 with an Intel or AMD processor and an up-to-date graphics driver. 16 GB memory recommended | makes the 3D pictures | |
| 5 GB free space and internet | downloads and the finished pictures | |

It works on Mac and Windows. Every step was tested on a Windows machine, from setup to a short finished draft with 3D pictures. That machine had no graphics card, so the render time on a normal Windows PC has not been measured. Computers with an ARM processor (Snapdragon) are not supported.

## What gets downloaded

The setup script downloads these free programs (about 0.6 GB) into `~/.nepali-reel` (on Windows, `.nepali-reel` in your user folder). If Blender is already installed, it uses that one.

- **Blender** builds the characters and places and makes every picture.
- **Python** runs the tools: painted faces and clothes, music, sound and checks.
- **ffmpeg** joins pictures, voices and music into one video.

## How a reel is made

1. Script: you agree on the story and the lines.
2. Looks and places: you see pictures of the characters and sets.
3. Voices: each line is recorded with ElevenLabs. This uses your credits.
4. Stills: one picture of every shot, to fix mistakes early.
5. Render: 30 pictures for every second of video. Expect roughly one to three hours for a 60 to 90 second reel on a 16 GB Mac.
6. Music, sound, captions and cover.

Claude stops to show you the result at each stage. The two characters and the lane in `engine/` are only a small example. Ask for your own characters, places and story.

The bundled Poppins font is under the SIL Open Font License (`engine/fonts/OFL.txt`).
