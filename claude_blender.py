"""claude_blender.py: the owner's 3D models in Blender with short commands. Works in Blender on a PC (4.0 or newer) and with Blender as a Python module (cloud).

    find('forest')                       list models by name, kind or both: find('monster'), find('sword'), find('walk')
    new_scene('evening')                 empty scene, 1080x1920, 30 fps. Light: day, evening, night, studio
    place('forest')                      a place, building or town (stays at the middle). lawn() puts a big ground around a house
    a = add('inox', 0, 0, turn=0)        any person, monster, creature, weapon, item. Metres, feet on the ground. turn 0 looks at the camera side (-Y), 180 walks away
    a.do('walk', 1, 45); a.do('scared', 46, 120)     a move from frame to frame, repeats by itself. a.moves() lists what fits
    a.go((1, 0, 6), (45, 0, 0))          walks: (frame, x, y). Looks where it goes (look=False: keeps its turn)
    a.face('shocked', 46); a.talk(60, 95)            only Inox: calm talk happy laugh smirk angry sad cry scared shocked shout closed.
    a.hold('katana')                     a weapon or item in the right hand (side='Left', size=.7)
    camera((1, (2, -5, 1.6), (0, 0, 1.2)), (60, (1, -4, 1.5), (0, 0, 1.3)), lens=35)    keys: (frame, where, looks at). cut=True: jumps, no gliding
    caption('RUN!', 46, 60)              words on the picture. big=True for a title
    sound('voice.wav', 1)                a sound file from this computer, or a name from roblox_assets/16_Sounds: sound('roar_giant', 46, volume=.8)
    look(1, 46, 90)                      small pictures of these frames in one sheet: LOOK AT IT before you say it is good
    picture('name', 46)                  one good picture         video('name', 1, 120, size=720)   draft=True first. progress('name') on a PC
    export('name', a)                    .glb and .fbx of a thing or of a list of objects
Files go to the folder ClaudeBlender in the owner's home folder (printed at the start). Models are downloaded once from github.com/REPO."""
import bpy, json, math, os, shutil, subprocess, sys, urllib.parse, urllib.request
from mathutils import Vector
REPO, BRANCH = 'imakeditz6-arch/pc-shit', 'main'; V = bpy.app.version; MODULE = not bpy.app.binary_path
HOME = os.path.expanduser('~'); OUT = os.environ.get('CLAUDE_BLENDER') or os.path.join(HOME, 'ClaudeBlender'); CACHE = os.path.join(OUT, 'models'); os.makedirs(CACHE, exist_ok=True)
_h = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else OUT; LOCAL = next((p for p in (_h, os.path.dirname(_h), os.path.dirname(os.path.dirname(_h))) if os.path.isdir(os.path.join(p, 'roblox_assets'))), None)

# ---------- files ----------
def get(p):
    """path of a repo file on this computer, downloaded once"""
    for r in (LOCAL, CACHE):
        if r and os.path.exists(os.path.join(r, p)): return os.path.join(r, p)
    f = os.path.join(CACHE, p); os.makedirs(os.path.dirname(f), exist_ok=True); g = os.path.join(CACHE, '_git'); t = f + '.part'
    try:
        if os.path.isdir(g): raise OSError('git')
        try: import certifi, ssl; c = ssl.create_default_context(cafile=certifi.where()); [c.load_verify_locations(os.environ[k]) for k in ('SSL_CERT_FILE', 'REQUESTS_CA_BUNDLE') if os.path.isfile(os.environ.get(k, ''))]
        except ImportError: c = None
        with urllib.request.urlopen(f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/' + urllib.parse.quote(p), timeout=60, context=c) as r, open(t, 'wb') as o: shutil.copyfileobj(r, o)
    except OSError as e:
        if getattr(e, 'code', 0) == 404: raise FileNotFoundError(f'{p} is not in {REPO}') from None
        if not shutil.which('git'): raise RuntimeError(f'No internet for Blender? Could not get {p}: {e}') from None
        if not os.path.isdir(g): subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', BRANCH, '--filter=blob:none', '--no-checkout', f'https://github.com/{REPO}', g], check=True)
        with open(t, 'wb') as o: subprocess.run(['git', '-C', g, 'cat-file', 'blob', 'HEAD:' + p], stdout=o, check=True)
    os.replace(t, f); return f
LIB = json.load(open(get('library.json'), encoding='utf8'))['models']; BY = {e['id']: e for e in LIB}
def find(text='', show=60):
    w = text.lower().replace('_', ' ').split(); r = [e for e in LIB if all(x in f"{e['id']} {e['kind']} {e['file']}".lower().replace('_', ' ') for x in w)]
    for e in r[:show]: print(e['id'], '|', e['kind'], '|', 'x'.join(str(round(v, 1)) for v in e.get('size', [])), 'm |', ' '.join(e.get('moves', [])))
    print(len(r), 'found'); return [e['id'] for e in r]
def _entry(n):
    k = n.lower().replace(' ', '_').replace('-', '_'); e = BY.get(k) or BY.get('real_' + k) or next((e for e in LIB if e['id'].endswith('_' + k)), None) or next((e for e in LIB if k in e['id']), None)
    if not e: raise ValueError(f'no model "{n}". Search with find("word")')
    return e

# ---------- scene ----------
SKY = {'day': ((.55, .78, 1), (.16, .42, .95), .62, (1, .95, .86), 2.5, (52, 0, 35)), 'evening': ((1, .55, .32), (.16, .2, .55), .75, (1, .62, .38), 3.2, (68, 0, 50)), 'night': ((.05, .10, .24), (.010, .022, .085), .9, (.55, .68, 1), 1.5, (48, 0, -35)), 'studio': ((.82, .84, .88), (.62, .66, .74), .6, (1, .98, .95), 2.0, (45, 0, 35))}
def S(): return bpy.context.scene
def new_scene(light='day', wide=False, fps=30):
    """removes everything from the open Blender scene. Save the owner's own work first!"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    s = S(); s.sequence_editor_clear()
    for b in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images, bpy.data.actions, bpy.data.lights, bpy.data.cameras, bpy.data.curves):
        for x in list(b):
            if not x.users or b is bpy.data.actions: b.remove(x)
    MOVES.clear(); s.timeline_markers.clear(); s.render.fps = fps; s.render.fps_base = 1; s.frame_start, s.frame_end = 1, 150; s.frame_set(1); s.render.resolution_x, s.render.resolution_y = (1920, 1080) if wide else (1080, 1920); s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; light_set(light); _engine(); print('new scene,', light); return s
def light_set(light='day'):
    lo, hi, power, sun, watt, rot = SKY[light]; w = bpy.data.worlds.get('Sky') or bpy.data.worlds.new('Sky'); S().world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    c, s, r, b, o = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld'); L(c.outputs['Generated'], s.inputs[0]); L(s.outputs[2], r.inputs[0]); L(r.outputs[0], b.inputs[0]); L(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = power
    r.color_ramp.elements[0].color = (*lo, 1); r.color_ramp.elements[1].color = (*hi, 1); r.color_ramp.elements[1].position = .45
    for o in [o for o in bpy.data.objects if o.name.startswith('Sun')]: bpy.data.objects.remove(o)
    d = bpy.data.lights.new('Sun', 'SUN'); d.color = sun; d.energy = watt; d.angle = .03; o = bpy.data.objects.new('Sun', d); S().collection.objects.link(o); o.rotation_euler = [math.radians(x) for x in rot]
def lamp(x, y, z, color=(1, .7, .4), watt=200, size=.3):
    d = bpy.data.lights.new('Lamp', 'POINT'); d.color = color; d.energy = watt; d.shadow_soft_size = size; o = bpy.data.objects.new('Lamp', d); o.location = (x, y, z); S().collection.objects.link(o); return o
def _engine(good=False):
    s = S(); r = s.render; r.use_motion_blur = False; r.film_transparent = False
    if bpy.app.background or MODULE:
        r.engine = 'CYCLES'; c = s.cycles; c.samples = 48 if good else 10; c.max_bounces = 4; c.transparent_max_bounces = 12; c.use_adaptive_sampling = True; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
        try: c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
        except TypeError: c.use_denoising = False
    else:
        for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try: r.engine = e; break
            except TypeError: pass
        s.eevee.taa_render_samples = 64 if good else 16
        for k in ('use_gtao', 'use_soft_shadows', 'use_shadows', 'use_raytracing'):
            if hasattr(s.eevee, k): setattr(s.eevee, k, True)

# ---------- models ----------
def _load(f):
    a, b = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f); o = [x for x in bpy.data.objects if x not in a]
    for x in o:
        if x.type == 'ARMATURE':
            for p in x.pose.bones: p.custom_shape = None
    for x in [x for x in o if x.type == 'MESH' and x.name.startswith('Icosphere') and not x.data.materials]: o.remove(x); bpy.data.objects.remove(x)
    return o, [x for x in bpy.data.actions if x not in b]
def _box(o):
    bpy.context.view_layer.update(); p = [x.matrix_world @ Vector(c) for x in o if x.type == 'MESH' for c in x.bound_box]; return [min(v[i] for v in p) for i in range(3)], [max(v[i] for v in p) for i in range(3)]
def ground(x, y):
    """height of the ground there (needs a place). Bushes and leaves do not count"""
    g = bpy.context.evaluated_depsgraph_get()
    for top in (.9, 4):
        h = [S().ray_cast(g, Vector((x + a, y + b, top)), Vector((0, 0, -1)), distance=top + 3) for a, b in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3))]; z = [q[1].z for q in h if q[0] and q[2].z > .2]
        if z: return min(z)
    return 0
MOVES = {}
class Thing:
    def __init__(s, e, o, acts): s.e = e; s.id = e['id']; s.kind = e['kind']; s.objects = o; s.arm = next((x for x in o if x.type == 'ARMATURE'), None); s.acts = {a.name.split('.')[0].lower(): a for a in acts}; s.nodes = []; s.path = False
    def moves(s): return sorted(s.acts) or [e['id'] for e in LIB if e['kind'] == 'move']
    def _action(s, n):
        if s.acts:
            a = next((a for k, a in s.acts.items() if k.endswith('_' + n) or k == n), None) or next((a for k, a in s.acts.items() if n in k), None)
            if not a: raise ValueError(f'{s.id} cannot "{n}". It can: {s.moves()}')
            return a
        e = BY.get(n)
        if not e or e['kind'] != 'move': raise ValueError(f'no move "{n}". Like it: {[x["id"] for x in LIB if x["kind"] == "move" and n[:4] in x["id"]] or s.moves()}')
        if n not in MOVES:
            o, a = _load(get(e['file'])); [bpy.data.objects.remove(x) for x in o]; a[0].name = n; a[0].use_fake_user = True; MOVES[n] = a[0]
        return MOVES[n]
    def do(s, move, start=1, end=None, speed=1):
        if not s.arm: raise ValueError(s.id + ' has no skeleton')
        a = s._action(move.lower()); d = s.arm.animation_data or s.arm.animation_data_create(); d.action = None; t = d.nla_tracks.new(); t.name = move; q = t.strips.new(move, int(start), a)
        if hasattr(q, 'action_slot') and not q.action_slot and len(a.slots): q.action_slot = a.slots[0]
        q.scale = 1 / speed; one = q.frame_end - q.frame_start
        if end and end > start + one: q.repeat = (end - start) / one
        elif end: q.action_frame_end = q.action_frame_start + (end - start) * speed
        q.extrapolation = 'HOLD' if start <= 1 else 'HOLD_FORWARD'; q.blend_type = 'REPLACE'; q.blend_in = 5 if start > 1 else 0; S().frame_end = max(S().frame_end, int(end or q.frame_end)); return s
    def go(s, *keys, look=True):
        r = s.root
        for i, (f, x, y) in enumerate(keys):
            r.location = (x, y, ground(x, y) if S().get('place') else 0); r.keyframe_insert('location', frame=f)
            if look and i < len(keys) - 1 and (keys[i + 1][1:] != (x, y)):
                a = math.atan2(keys[i + 1][1] - x, -(keys[i + 1][2] - y)); p = r.rotation_euler.z if i else a; r.rotation_euler.z = p + (a - p + math.pi) % (2 * math.pi) - math.pi; r.keyframe_insert('rotation_euler', frame=f if not i else f + 6)
        _curves(r, 'LINEAR'); return s
    def turn(s, deg, frame=None):
        s.root.rotation_euler.z = math.radians(deg)
        if frame: s.root.keyframe_insert('rotation_euler', frame=frame)
        return s
    def face(s, mood, frame=1):
        if not s.nodes: print(f'{s.id}: only Inox can change faces, the others keep theirs'); return s
        for n in s.nodes: n.image_user.frame_offset = FACES.index(mood); n.image_user.keyframe_insert('frame_offset', frame=frame); _curves(n.id_data, 'CONSTANT')
        s.mood = mood; return s
    def talk(s, start, end):
        m = getattr(s, 'mood', 'calm')
        for i, f in enumerate(range(start, end, 4)): s.face(('talk', 'calm', 'shout', 'calm', 'talk', 'talk', 'calm')[i % 7] if m != 'angry' else ('shout', 'angry')[i % 2], f)
        return s.face(m, end)
    def hold(s, name, side='Right', tilt=(90, 0, 0), size=None):
        e = _entry(name); t = add(name, size=size or min(1, 1.5 / max(e['size']))); b = next(b for b in s.arm.pose.bones if b.name.replace('_', '').lower() in (side.lower() + 'hand', 'hand' + side[0].lower())); s.arm.data.pose_position = 'REST'; bpy.context.view_layer.update(); r = t.root
        r.parent = s.arm; r.parent_type = 'BONE'; r.parent_bone = b.name; bpy.context.view_layer.update(); hand = _hand(s, b); m = s.root.matrix_world.to_quaternion().to_matrix().to_4x4(); from mathutils import Euler, Matrix; k = r.scale.x
        r.matrix_world = Matrix.Translation(hand) @ m @ Euler([math.radians(x) for x in tilt]).to_matrix().to_4x4() @ Matrix.Scale(k, 4); s.arm.data.pose_position = 'POSE'; bpy.context.view_layer.update(); s.held = t; return t
def _hand(s, b):
    g = [];
    for o in s.objects:
        if o.type != 'MESH' or b.name not in o.vertex_groups: continue
        i = o.vertex_groups[b.name].index; g += [o.matrix_world @ v.co for v in o.data.vertices if any(q.group == i and q.weight > .6 for q in v.groups)]
    return sum(g, Vector()) / len(g) if g else s.arm.matrix_world @ b.tail
def _curves(o, kind):
    a = o.animation_data and o.animation_data.action
    if not a: return
    if hasattr(a, 'fcurves'): c = list(a.fcurves)
    else: c = [f for l in a.layers for q in l.strips for b in q.channelbags for f in b.fcurves]
    for f in c:
        for k in f.keyframe_points: k.interpolation = kind
FACES = ['calm', 'talk', 'happy', 'laugh', 'smirk', 'angry', 'sad', 'cry', 'scared', 'shocked', 'shout', 'closed']
def _living_face(t):
    fs = [get(f'faces/inox_{i + 1:04d}.jpg') for i in range(len(FACES))]; m = {m for o in t.objects if o.type == 'MESH' for m in o.data.materials if m and m.name.startswith('Head')}
    for m in m:
        n = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' or l.to_node.type in ('MIX', 'MIX_RGB') for l in n.outputs[0].links)), None) or next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE')
        i = bpy.data.images.load(fs[0]); i.source = 'SEQUENCE'; n.image = i; u = n.image_user; u.frame_duration = 1; u.frame_start = 1; u.use_auto_refresh = True; t.nodes.append(n)
    t.face('calm', 1)
def add(name, x=0, y=0, turn=0, z=None, size=1):
    e = _entry(name); o, a = _load(get(e['file'])); t = Thing(e, o, a); r = bpy.data.objects.new(e['id'], None); r.empty_display_size = .3; S().collection.objects.link(r); t.root = r
    if t.arm and t.arm.animation_data:
        d = t.arm.animation_data; d.action = None; [d.nla_tracks.remove(q) for q in list(d.nla_tracks)]
        for p in t.arm.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
    k = e.get('k', 1) * size; lo, hi = _box(o); hang = e['kind'] in ('weapon',); w = [q for q in o if q.parent not in o]
    if e['kind'] in ('place', 'town'): dz = 0
    elif hang: dz = 0
    else: dz = -lo[2]
    for q in w: q.parent = r; q.location.z += dz
    r.scale = (k,) * 3
    if z is None: z = ground(x, y) if S().get('place') and e['kind'] not in ('place', 'town') and not hang else 0
    r.location = (x, y, z); r.rotation_euler.z = math.radians(turn); r.empty_display_type = 'PLAIN_AXES'; bpy.context.view_layer.update()
    if e['id'] == 'inox': _living_face(t)
    print('added', e['id'], f"{(hi[2] - lo[2]) * k:.1f} m high"); return t
def place(name, x=0, y=0, turn=0): t = add(name, x, y, turn); S()['place'] = t.id; return t
def lawn(color=(.13, .30, .07), z=-.03):
    """a big flat ground around a house: grass, or sand (.75, .6, .38), snow (.85, .9, 1), street (.12, .12, .13)"""
    m = bpy.data.materials.new('Lawn'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = 1; n = m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; q = m.node_tree.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .5; m.node_tree.links.new(n.outputs[0], q.inputs['Height']); m.node_tree.links.new(q.outputs[0], b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, z)); o = bpy.context.object; o.name = 'Lawn'; o.data.materials.append(m); return o

# ---------- camera, words, sound ----------
def camera(*keys, lens=35, cut=False):
    s = S(); c = s.camera if s.camera and s.camera.name.startswith('Camera') else None
    if not c: c = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); s.collection.objects.link(c); s.camera = c; c.data.clip_end = 2000; c.data.clip_start = .05; c.data.sensor_fit = 'VERTICAL'; c.rotation_mode = 'QUATERNION'
    old = None
    for f, p, l in keys:
        p, l = Vector(p), Vector(l); q = (l - p).to_track_quat('-Z', 'Y')
        if old and old.dot(q) < 0: q.negate()
        old = q; c.location = p; c.rotation_quaternion = q; c.data.lens = lens
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f); c.data.keyframe_insert('lens', frame=f)
    a = c.animation_data.action; fc = a.fcurves if hasattr(a, 'fcurves') else [f for l in a.layers for q in l.strips for b in q.channelbags for f in b.fcurves]; last = keys[-1][0]
    for g in fc:
        for k in g.keyframe_points: k.interpolation = 'CONSTANT' if cut or k.co.x == last or k.interpolation == 'CONSTANT' and k.co.x < keys[0][0] else 'BEZIER'
    s.frame_end = max(s.frame_end, int(last)); return c
def _flat(name, col):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e, o = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*col, 1); t.links.new(e.outputs[0], o.inputs[0]); return m
def caption(text, start, end, big=False, color=(1, 1, 1), y=None):
    c = S().camera
    if not c: raise ValueError('make the camera first')
    S().frame_set(int(start)); f = bpy.data.fonts.load(get('fonts/Figtree.ttf'), check_existing=True); d = 1.0; r = S().render; high = r.resolution_y > r.resolution_x
    for n, (col, off, back) in {'Words': (color, 0, 0), 'Words_edge': ((0, 0, 0), .1, .004)}.items():
        t = bpy.data.curves.new(n, 'FONT'); t.body = text; t.font = f; t.align_x = t.align_y = 'CENTER'; t.offset = off * .5; t.size = 1; t.materials.append(_flat(n + str(tuple(col)), col)); o = bpy.data.objects.new(n, t); S().collection.objects.link(o); o.parent = c
        h = d * 24 / c.data.lens; k = h * (.062 if big else .038); wide = h * r.resolution_x / r.resolution_y * .88; bpy.context.view_layer.update(); k = min(k, wide / max(o.dimensions.x, .01)); o.scale = (k,) * 3; o.location = (0, h * (y if y is not None else .27 if big else -.2), -d - back)
        for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'): setattr(o, a, False)
        for q, hide in ((0, True), (start, False), (end, True)): o.hide_render = o.hide_viewport = hide; o.keyframe_insert('hide_render', frame=q); o.keyframe_insert('hide_viewport', frame=q)
def sound(name, start=1, volume=1):
    f = name if os.path.exists(name) else get(f'roblox_assets/16_Sounds/{name}.flac'); s = S(); e = s.sequence_editor or s.sequence_editor_create(); q = getattr(e, 'strips', None) if hasattr(e, 'strips') else e.sequences; c = 1 + max([x.channel for x in q] or [0]); n = q.new_sound(os.path.basename(f), f, c, int(start)); n.volume = volume; return n

# ---------- pictures and video ----------
def _shot(path, frame, w):
    s = S(); r = s.render; old = r.resolution_percentage; r.resolution_percentage = max(1, round(100 * w / r.resolution_x)); s.frame_set(int(frame))
    if V >= (5, 0): r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'; r.filepath = path; bpy.ops.render.render(write_still=True); r.resolution_percentage = old; return path
def look(*frames, name='look', w=360):
    import numpy as np; _engine(); P = []
    for f in frames or (S().frame_current,):
        i = bpy.data.images.load(_shot(os.path.join(OUT, f'_{name}_{f}.png'), f, w)); a = np.empty(len(i.pixels), 'f'); i.pixels.foreach_get(a); P.append(a.reshape(i.size[1], i.size[0], 4)); p = i.filepath_raw; bpy.data.images.remove(i); os.remove(p)
    a = np.concatenate(P, 1); i = bpy.data.images.new('look', a.shape[1], a.shape[0]); i.pixels.foreach_set(a.ravel()); i.filepath_raw = os.path.join(OUT, name + '.png'); i.file_format = 'PNG'; i.save(); p = i.filepath_raw; bpy.data.images.remove(i); print('LOOK AT', p); return p
def picture(name, frame=1, size=1080): _engine(True); p = _shot(os.path.join(OUT, name + '.png'), frame, size); print('PICTURE', p); return p
def video(name, start=None, end=None, size=1080, draft=False):
    """PC: runs in its own Blender, so this one stays free: progress(name). Cloud: waits. size 720 or 1080"""
    s = S(); r = s.render; _engine(not draft); r.resolution_percentage = 35 if draft else round(100 * size / min(r.resolution_x, r.resolution_y)); s.frame_start = int(start or s.frame_start); s.frame_end = int(end or s.frame_end); f = os.path.join(OUT, name + ('_DRAFT' if draft else f'_{size}p') + '.mp4')
    for k in 'xy':   # films need even sizes
        v = getattr(r, 'resolution_' + k); r.resolution_percentage += next(i for i in range(50) if int(r.resolution_x * (r.resolution_percentage + i) / 100) % 2 == 0 and int(r.resolution_y * (r.resolution_percentage + i) / 100) % 2 == 0)
    if V >= (5, 0): r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'; g = r.ffmpeg; g.format = 'MPEG4'; g.codec = 'H264'; g.constant_rate_factor = 'HIGH'; g.ffmpeg_preset = 'GOOD'; g.audio_codec = 'AAC'; g.audio_bitrate = 256; r.filepath = f; r.use_file_extension = False; n = s.frame_end - s.frame_start + 1
    if MODULE or bpy.app.background: bpy.ops.render.render(animation=True); print('VIDEO', f, n, 'frames'); return f
    b = os.path.join(OUT, name + '_render.blend'); bpy.ops.wm.save_as_mainfile(filepath=b, copy=True); l = open(os.path.join(OUT, name + '_log.txt'), 'w')
    subprocess.Popen([bpy.app.binary_path, '-b', b, '-E', r.engine, '-a'], stdout=l, stderr=subprocess.STDOUT); print('RENDERING', f, n, f"frames. Ask progress('{name}')"); return f
def progress(name):
    t = open(os.path.join(OUT, name + '_log.txt'), errors='ignore').read(); import re; fr = re.findall(r'Fra:(\d+)', t); e = S().frame_end; bad = [l for l in t.splitlines() if 'Error' in l][:3]
    print('FINISHED' if 'Blender quit' in t else 'WORKING', f'frame {fr[-1] if fr else 0} of {e}', *bad)
def export(name, things, fbx=True):
    o = things.objects if isinstance(things, Thing) else [things] if isinstance(things, bpy.types.Object) else list(things); bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; p = os.path.join(OUT, name)
    bpy.ops.export_scene.gltf(filepath=p + '.glb', use_selection=True)
    if fbx: bpy.ops.export_scene.fbx(filepath=p + '.fbx', use_selection=True, path_mode='COPY', embed_textures=True, add_leaf_bones=False)
    tri = sum(len(q.vertices) - 2 for x in o if x.type == 'MESH' for q in x.data.polygons); print('EXPORTED', p + '.glb', '+ .fbx' if fbx else '', tri, 'triangles'); return p + '.glb'
print(f'claude_blender ready: Blender {bpy.app.version_string}, {len(LIB)} models, files go to {OUT}')
