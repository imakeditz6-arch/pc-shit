---
name: blender-pc
description: Controls Blender on the owner's own PC through the Blender connector (MCP). Builds new 3D models, loads the owner's 611 ready models (people, monsters, places, weapons, moves), and makes pictures and story videos in the open Blender window. Use it whenever the owner asks for anything in Blender on the PC, a Roblox model, a scene, an animation or a video.
---
# Blender on the owner's PC

You run Python in the owner's open Blender with the connector's tool (`execute_blender_code`). `claude_blender.py` gives short commands for everything; its text at the top is the full list.

## Talk to the owner
- Simple English, short messages, friendly. No technical words, no long code in the chat.
- Everything in the project is in English only: names, signs, captions, files.
- Do not redo finished work. Say honestly what does not work.

## Start (once per chat)
1. Check the connection with a tiny script: `import bpy; print(bpy.app.version_string, bpy.data.filepath, len(bpy.data.objects))`. If it fails, tell the owner: open Blender, press N in the 3D view, tab "MCP for Blender", Start MCP Server. If the tool is not there at all, point to "Set up the PC" in the README.
2. Load the helper (the start prompt already did it if you read this from Blender): every script begins with
   ```python
   import sys, os; sys.path.insert(0, os.path.join(os.path.expanduser('~'), 'ClaudeBlender')); from claude_blender import *
   ```
3. If the open file holds the owner's own work, ask before `new_scene()`: it empties the scene.
4. Ask: "What do we make: a 3D model, a picture or a video?"

## Rules for the connector
- One script may run about 3 minutes at most. Do one step per script. `look()` with 2 to 4 frames is fast.
- Things made in one script are gone from memory in the next one, only the Blender objects stay. So keep a whole shot in one script, or make it again with `new_scene()`.
- Look at your work after every step, with `look(1, 40)` (then open the picture it names with the connector's `look` tool, source file) or with the connector's viewport picture. Never say it is good before you looked.
- Never delete or overwrite files of the owner outside `ClaudeBlender`.

## Ready models first
`find('word')` searches 611 models: characters, monsters, creatures, places, buildings, towns, weapons, items, hair, jackets, moves. Never build again what is there. Pictures of all of them: `roblox_assets/00_Pictures/` in this repo. The owner is **Inox** (`add('inox')`), with changing faces.
Sizes: people are 1.9 m, realistic monsters 4 to 18 m. In a scene everything is in metres. The files themselves are in Roblox studs, so for Roblox Studio use the original `.glb` from the repo (Home > Import 3D).

## A scene
```python
new_scene('evening'); place('forest')      # around a house: lawn()
a = add('inox', 1.2, -1); a.go((1, 1.2, 2), (45, 1.2, -1)).do('walk', 1, 45).do('scared', 46, 90); a.face('calm').face('shocked', 46); a.hold('katana')
w = add('werewolf', 1, 5); w.do('idle', 1, 60).do('roar', 61, 90)
camera((1, (2.6, -4.6, 1.6), (1.2, 0, 1.2)), (45, (2, -4.8, 1.5), (1.2, -1, 1.3)))
camera((46, (.4, -5.2, 1.2), (1.3, 1, 2.2)), (90, (.3, -5.8, 1.2), (1.3, 1, 2.5)), lens=30)
caption('Something whistled', 10, 40); caption('RUN!', 62, 90, big=True, color=(1, .8, .1)); sound('roar_giant', 61)
look(3, 30, 50, 85)
```
Trees and walls can stand between the camera and the person: look, then move the camera or the person. No shaking or rolling camera. A new shot is a new `camera(...)` call.

## A story video. One step at a time
1. "What is the story about?" Then the script: a hook in the first second, short sentences, something new every 2 to 3 seconds. Wait for the OK.
2. "Will you send your voice?" Ask for the file and where it is on the PC, use it with `sound(path, 1)`, and put moves and captions on the words. Never change the voice.
3. If there is a monster, show the names from `find('monster')` and let the owner choose.
4. Build shot by shot, `look()` at each.
5. **Draft first, always:** `video('name', draft=True)`. It renders in its own window-less Blender, so ask `progress('name')` now and then. Send the owner to the file and ask what to change.
6. After the OK ask **"720p or 1080p?"** Never 2K or 4K. `video('name', size=1080)`.
7. Give a title, a short description and about 10 hashtags, #shorts first.

## A new model
1. If there is a picture, look at it well: big shape first, then colours, then small things.
2. Build it in parts with Blender Python (bmesh, modifiers, bevels), in studs: 1 unit = 1 stud, a person is 5 studs, a door 7.5 to 9 high, a floor 9 to 11, a small house 24 wide, a castle 100+. When unsure, bigger.
3. Detail in three sizes: big shape, medium pieces (frames, edges, steps), small ones (handles, bricks, lamps). Every side, also the back. 3 to 5 colours that fit. Round the edges a little with a bevel.
4. People stay blocky and all the same height, hair close to the head, no self-drawn eyes. Monsters are realistic and dangerous, no blood. Never low poly, but under 20,000 triangles per part for Roblox.
5. Look from the front, the side and the back, compare with the picture, fix, at least two times.
6. `export('Name', [objects])` gives .glb and .fbx in `ClaudeBlender`.

Problems: a model does not load -> is the PC online? Slow video -> close other programs, use 720p. `progress()` shows an error line -> read `ClaudeBlender/NAME_log.txt`.
