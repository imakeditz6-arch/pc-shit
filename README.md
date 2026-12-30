# Claude + Blender on my PC

Claude controls Blender on the PC. It builds 3D models, uses 611 ready models and makes pictures and videos.

![Characters](roblox_assets/00_Pictures/Characters.jpg)

## 1. Set up the PC (only once, about 10 minutes)

1. Install **Blender**: https://www.blender.org/download (4.2 or newer).
2. Install the **Claude app**: https://claude.ai/download and sign in.
3. Open **PowerShell** (Windows key, type `powershell`, Enter), paste this and press Enter:
   ```powershell
   winget install --id=astral-sh.uv -e
   ```
4. **Close PowerShell, open it again**, paste this and choose Claude Desktop when it asks:
   ```powershell
   uvx mcp-for-blender setup
   ```
   On a Mac: `brew install uv`, then the same second command.
5. Close Claude completely (also the small icon next to the clock) and open it again. Open Blender.

This uses [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), a free community tool. It is not made by Blender or by Anthropic.

## 2. Start prompt (every new chat)

Open Blender, open the Claude app, start a new chat and paste this:

```
You are connected to Blender on my PC. Run exactly this in Blender with your Blender tool, then follow the guide that it prints, step by step:

import os, sys, requests
d = os.path.join(os.path.expanduser('~'), 'ClaudeBlender'); os.makedirs(d, exist_ok=True)
for f in ('claude_blender.py', 'SKILL.md'):
    r = requests.get('https://raw.githubusercontent.com/imakeditz6-arch/pc-shit/main/' + f, timeout=60); r.raise_for_status(); open(os.path.join(d, f), 'wb').write(r.content)
sys.modules.pop('claude_blender', None); sys.path.insert(0, d); import claude_blender
print(claude_blender.__doc__); print(open(os.path.join(d, 'SKILL.md'), encoding='utf8').read())

Use simple English and short messages. When you are ready, ask me: a 3D model, a picture or a video?
```

Pictures, videos and models are saved in the folder `ClaudeBlender` in your user folder.

## If it does not work

| Problem | Do this |
| --- | --- |
| Claude has no Blender tool | Close Claude completely and open it again. Still not there: do step 4 again |
| "Could not connect to Blender" | In Blender press **N**, tab **MCP for Blender**, **Start MCP Server** |
| Windows does not know `uvx` | Close PowerShell and open it again |
| Windows blocks the tool | See "Smart App Control" in the [connector's guide](https://github.com/ahujasid/mcp-for-blender#install-without-uv) |

**Good to know:** the connector lets Claude run code inside Blender on your PC. Save your own work first, and do not turn on "safe mode" for this kit, because it blocks loading the models. The connector sends simple anonymous usage numbers to its maker; its guide shows how to turn that off.

## What is in this repo

| Folder | What |
| --- | --- |
| `SKILL.md`, `claude_blender.py` | the guide for Claude and the helper that it uses in Blender |
| `library.json` | the list of all 611 models |
| `roblox_assets/` | characters, hair, clothes, buildings, places, towns, weapons, items, creatures, monsters, powers, 125 moves, 188 sounds |
| `monsters/` | big monsters and dragons as `.blend` files |
| `faces/`, `fonts/` | the faces of Inox, the caption font (SIL Open Font License) |
