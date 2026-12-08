"""Balloon-expandable stent deployment in the Coronary-Stent-Lab scene (Blender 5.3).

  blender53 -b --disable-autoexec Coronary-Stent-Lab.blend --python deploy.py -- OUT_DIR [frame,frame,...]

Renders the listed frames (default: all) to OUT_DIR/deploy_####.png and writes OUT_DIR/deploy_check.csv.

Rules the motion follows (1 Blender unit = 1 mm):
- Wire is inextensible. Each ring is x = A cos(8 theta) wrapped on radius r; its arc length is held at the
  deployed value, so a smaller radius means taller crowns. Crimped rings are longer, the stent shortens as it opens.
- Links are rigid straight bars of fixed length joining a crown of one ring to the facing crown of the next.
- The balloon overhangs both stent ends, so the end rings open first and the middle last (dog-boning).
- The stent stops at the lumen wall (rigid in this model). Its deformation is plastic: it stays when the balloon deflates.
Not modelled: elastic recoil, vessel stretch, plaque, balloon pleats, strut bending stress.
"""
import bpy, sys, math, csv
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]

FPS = 24
T_ADVANCE, T_INFLATE, T_FULL, T_DEFLATE, T_WITHDRAW, T_END = 0, 48, 132, 156, 180, 240
FRAMES = [int(f) for f in args[1].split(",")] if len(args) > 1 else list(range(T_END + 1))

LUMEN_R = 1.65
WIRE = 0.055                      # strut radius
R_OPEN = LUMEN_R - WIRE           # strut centreline radius when deployed
R_CRIMP = 0.50                    # strut centreline radius on the folded balloon (1.11 mm profile)
CROWNS, RINGS = 8, 7
A_OPEN, PITCH = 0.50, 1.42
LINK = PITCH - 2 * A_OPEN         # rigid link length
LEAD = 0.35                       # how far the end rings lead the middle ring during inflation
SHAFT_R, INNER_R, WIRE_R = 0.42, 0.25, 0.178
START_X = -13.0                   # where the crimped stent waits before it is advanced


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ring_length(r, a, n=720):
    """Arc length of x = a cos(CROWNS theta) wrapped on radius r."""
    h = 2 * math.pi / n
    return sum(math.hypot(r, CROWNS * a * math.sin(CROWNS * (i + 0.5) * h)) for i in range(n)) * h


L_RING = ring_length(R_OPEN, A_OPEN)


def amplitude(r):
    lo, hi = 0.0, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ring_length(r, mid) < L_RING:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def state(frame):
    """Ring radii, crown amplitudes, ring centres, balloon fill (0..1) and catheter offset for a frame."""
    p = smooth((frame - T_INFLATE) / (T_FULL - T_INFLATE))
    radii = []
    for j in range(RINGS):
        end = abs(j - 3) / 3
        radii.append(R_CRIMP + (R_OPEN - R_CRIMP) * smooth(p * (1 + LEAD) - LEAD * (1 - end)))
    amps = [amplitude(r) for r in radii]
    centres = [0.0] * RINGS
    for j in range(4, RINGS):
        centres[j] = centres[j - 1] + amps[j - 1] + LINK + amps[j]
    for j in range(2, -1, -1):
        centres[j] = centres[j + 1] - amps[j + 1] - LINK - amps[j]
    travel = START_X * (1 - smooth((frame - T_ADVANCE) / (T_INFLATE - 12 - T_ADVANCE)))
    fill = 1 - smooth((frame - T_DEFLATE) / (T_WITHDRAW - T_DEFLATE))
    retreat = -22.0 * smooth((frame - T_WITHDRAW) / (T_END - T_WITHDRAW))
    return radii, amps, centres, p, fill, travel, retreat


def stent_splines(radii, amps, centres, shift):
    splines = []
    for j in range(RINGS):
        pts = []
        for i in range(256):
            t = -math.pi + 2 * math.pi * i / 256
            x = centres[j] + amps[j] * math.cos(CROWNS * t + j * math.pi)
            pts.append((x + shift, radii[j] * math.cos(t), radii[j] * math.sin(t)))
        splines.append((pts, True))
    for j in range(RINGS - 1):
        for k in range(2):
            t = (j % 2) * math.pi / 8 + (j // 2 % 2) * math.pi / 4 + k * math.pi
            x0, x1 = centres[j] + amps[j], centres[j + 1] - amps[j + 1]
            splines.append(([(x0 + shift, radii[j] * math.cos(t), radii[j] * math.sin(t)),
                             (x1 + shift, radii[j + 1] * math.cos(t), radii[j + 1] * math.sin(t))], False))
    return splines


def balloon_profile(radii, amps, centres, p, fill):
    """(x, radius) pairs along the balloon, proximal cone to distal cone."""
    folded = R_CRIMP - WIRE - 0.005
    under = [r - WIRE - 0.005 for r in radii]
    x0, x1 = centres[0] - amps[0], centres[-1] + amps[-1]
    bulge = 0.10 * smooth(3 * p) * (R_OPEN - R_CRIMP)     # unconstrained shoulders swell past the stent ends and stay swollen under pressure
    shoulder = [min(LUMEN_R - 0.03, under[0] + bulge), min(LUMEN_R - 0.03, under[-1] + bulge)]
    prof = [(x0 - 2.0, INNER_R + 0.02), (x0 - 1.0, shoulder[0]), (x0 - 0.3, shoulder[0]), (x0 - WIRE, under[0])]
    prof += [(centres[j], under[j]) for j in range(RINGS)]
    prof += [(x1 + WIRE, under[-1]), (x1 + 0.3, shoulder[1]), (x1 + 1.0, shoulder[1]), (x1 + 2.0, INNER_R + 0.02)]
    cone = (INNER_R + 0.02, folded)
    return [(x, max(INNER_R + 0.02, folded + (r - folded) * fill) if r > cone[0] else r) for x, r in prof]


def revolve(name, profile, material, segments=64, samples=6):
    """Surface of revolution about the X axis, profile smoothed between its control points."""
    dense = []
    for (xa, ra), (xb, rb) in zip(profile, profile[1:]):
        for s in range(samples):
            u = s / samples
            dense.append((xa + (xb - xa) * u, ra + (rb - ra) * smooth(u)))
    dense.append(profile[-1])
    verts = [(x, r * math.cos(2 * math.pi * k / segments), r * math.sin(2 * math.pi * k / segments)) for x, r in dense for k in range(segments)]
    faces = [(i * segments + k, i * segments + (k + 1) % segments, (i + 1) * segments + (k + 1) % segments, (i + 1) * segments + k)
             for i in range(len(dense) - 1) for k in range(segments)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.materials.append(material)
    return mesh


def principled(name, color, metallic=0.0, roughness=0.3, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Transmission Weight"].default_value = transmission
    return m


scene = bpy.data.scenes["Side branch coverage experiment"]
bpy.context.window.scene = scene
finished = scene.objects["Stent"]
finished.hide_render = True
alloy = finished.data.materials[0]
balloon_mat = principled("Balloon | clear nylon", (0.80, 0.90, 1.0), roughness=0.08, transmission=0.85)
shaft_mat = principled("Catheter shaft | blue polymer", (0.10, 0.28, 0.55), roughness=0.35)
wire_mat = principled("Guidewire | steel", (0.75, 0.76, 0.78), metallic=1.0, roughness=0.25)
marker_mat = principled("Marker band | gold", (0.95, 0.72, 0.25), metallic=1.0, roughness=0.2)

curve = bpy.data.curves.new("Stent | deploying", "CURVE")
curve.dimensions, curve.resolution_u, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", 1, WIRE, 3, True
curve.materials.append(alloy)
stent = bpy.data.objects.new("Stent | deploying", curve)
stent.rotation_euler.x = math.radians(8)          # the orientation used for the flow case
scene.collection.objects.link(stent)


def mesh_object(name):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    scene.collection.objects.link(o)
    return o


balloon, shaft, tip, wire, markers = (mesh_object(n) for n in ("Balloon", "Catheter shaft", "Catheter tip", "Guidewire", "Marker bands"))
wire.data = revolve("Guidewire", [(-18.0, WIRE_R), (18.0, WIRE_R)], wire_mat, segments=16, samples=1)

cam = scene.camera
cam.data.ortho_scale = 22
cam.rotation_euler = (Vector((0, 0.5, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1280, 704, 100
scene.render.film_transparent = False
scene.cycles.samples = 64
scene.cycles.use_denoising = False
scene.render.image_settings.file_format = "PNG"

rows = []
for frame in FRAMES:
    radii, amps, centres, p, fill, travel, retreat = state(frame)
    curve.splines.clear()
    for pts, cyclic in stent_splines(radii, amps, centres, travel):
        sp = curve.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        sp.use_cyclic_u = cyclic
        for point, co in zip(sp.points, pts):
            point.co = (*co, 1)

    cath = travel + retreat                      # the catheter leaves; the stent stays where it was opened
    profile = [(x + cath, r) for x, r in balloon_profile(radii, amps, centres, p, fill)]
    x0, x1 = profile[0][0], profile[-1][0]
    for o, data in ((balloon, revolve("Balloon", profile, balloon_mat)),
                    (shaft, revolve("Catheter shaft", [(-18.0, SHAFT_R), (x0 - 0.6, SHAFT_R), (x0, INNER_R + 0.02), (x1, INNER_R)], shaft_mat, segments=24, samples=2)),
                    (tip, revolve("Catheter tip", [(x1, INNER_R), (x1 + 1.5, WIRE_R + 0.02)], shaft_mat, segments=24, samples=2)),
                    (markers, revolve("Marker bands", [(centres[0] - amps[0] + cath, 0.0), (centres[0] - amps[0] + cath, INNER_R + 0.06), (centres[0] - amps[0] + cath + 0.4, INNER_R + 0.06), (centres[0] - amps[0] + cath + 0.4, 0.0),
                                                       (centres[-1] + amps[-1] + cath - 0.4, 0.0), (centres[-1] + amps[-1] + cath - 0.4, INNER_R + 0.06), (centres[-1] + amps[-1] + cath, INNER_R + 0.06), (centres[-1] + amps[-1] + cath, 0.0)], marker_mat, segments=24, samples=1))):
        old = o.data
        o.data = data
        bpy.data.meshes.remove(old)

    balloon_max = max(r for _, r in profile)
    under_stent = [(x - cath, r) for x, r in profile if centres[0] - amps[0] <= x - cath <= centres[-1] + amps[-1]]
    overlap = max(r - (min(radii[j] for j in range(RINGS) if abs(x - centres[j]) <= amps[j] + LINK) - WIRE) for x, r in under_stent)
    rows.append([frame, round(frame / FPS, 3), round(p, 4), round(fill * (frame >= T_INFLATE), 4)]
                + [round(2 * (r + WIRE), 4) for r in radii] + [round(a, 4) for a in amps]
                + [round(ring_length(r, a) / L_RING, 6) for r, a in zip(radii, amps)]
                + [round(centres[-1] + amps[-1] - centres[0] + amps[0], 4), round(2 * math.pi * min(radii) / (2 * CROWNS) - 2 * WIRE, 4),
                   round(LUMEN_R - max(radii) - WIRE, 4), round(min(r - WIRE for r in radii), 4), round(balloon_max, 4), round(overlap, 4), round(travel, 3), round(travel + retreat, 3)])
    scene.frame_set(9)
    scene.render.filepath = "%s/deploy_%04d.png" % (OUT, frame)
    bpy.ops.render.render(write_still=True, scene=scene.name)

with open(OUT + "/deploy_check.csv", "a", newline="") as f:
    w = csv.writer(f)
    if f.tell() == 0:
        w.writerow(["frame", "seconds", "stent_expansion_progress", "balloon_pressurised"] + ["ring%d_outer_diameter_mm" % j for j in range(RINGS)] + ["ring%d_crown_amplitude_mm" % j for j in range(RINGS)]
                   + ["ring%d_wire_length_ratio" % j for j in range(RINGS)] + ["stent_length_mm", "min_strut_gap_mm", "wall_clearance_mm", "min_strut_inner_radius_mm", "balloon_max_radius_mm", "balloon_minus_strut_inner_under_stent_mm", "stent_centre_x_mm", "catheter_centre_x_mm"])
    w.writerows(rows)
