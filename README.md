# Nepali Roblox-style story reel

A skill for [Claude Code](https://claude.com/claude-code) that makes vertical 3D animated story reels in Nepali, from script to finished video and cover. It includes the Blender tools and a setup script that downloads the programs they need.

## Install

```bash
git clone https://github.com/nepiy/nepali-roblox-reel.git ~/.claude/skills/nepali-roblox-reel
```

Restart Claude Code, then say: "Set up the nepali-roblox-reel skill and make a new reel."

## Needs

- A Mac with Apple silicon (M1 or newer) and 5 GB free. There is a Windows setup script too: setup, voices, sound, captions and the final video were tested on Windows, but not the 3D pictures.
- Your own ElevenLabs account for the voices, connected in the Claude app.

The setup downloads Blender, Python and ffmpeg (about 0.6 GB) into `~/.nepali-reel`. The bundled Poppins font is under the SIL Open Font License (`engine/fonts/OFL.txt`).
