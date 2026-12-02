"""Ceratops - a frilled, beaked riding dinosaur for Minecraft Bedrock, built in code
with the mcbemodelingmasterAI forge.

    python MinecraftAddons/ceratops/build_ceratops.py            # write the resource pack files
    python MinecraftAddons/ceratops/build_ceratops.py --check    # geometry checks; exit 1 when output is stale

From the reference sketch: a stocky golden quadruped with a pink belly and
throat, a parrot beak, a wide scalloped frill, a leather hood over the brow
with one eye hole each side, a ring bridle, reins, and a leather saddle
blanket draped over the back; the tail sweeps down and hooks up at the tip.

Shape language (docs/03): the body, neck, skull and snout are SECTIONS - a
narrow top, bevels rolled down to the flanks, flanks, bevels rolled in to a
narrower belly - so no cross-section is a square; every profile is a chain of
tilted links joined corner to corner. The frill and the saddle drape are
zero-thickness alpha-cut plates painted by position (entity_alphatest).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / ".claude" / "mcbemodelingmasterAI" / "tools"))
from forge.output import mix, mul, noise, run  # noqa: E402
from forge.shapes import Model, cross, sub, unit  # noqa: E402

OUT = HERE / "ceratops_RP"
m = Model("ceratops")

# --- profiles (side view: z front -> rear, y up). Each point: (z, top y, depth to the belly)
TORSO = [(-14.0, 19.4, 9.6), (-8.5, 21.3, 11.0), (-1.0, 22.0, 12.0), (6.0, 21.4, 11.4), (11.0, 19.8, 9.0), (14.5, 17.8, 6.2)]
NECK = [(-19.2, 18.6, 7.0), (-17.0, 19.6, 7.6), (-12.0, 20.4, 8.8)]
SKULL = [(-26.0, 18.3, 6.0), (-19.0, 19.2, 7.2)]
SNOUT = [(-31.2, 15.4, 3.3), (-26.0, 18.2, 5.6)]
EYE = (16.5, -23.1 + 2.0)                       # (y, z) of the eye in the hood's side
EYE_R = 0.95
FRILL_PIVOT = (0.0, 17.4, -19.6)
FRILL_TILT = -24.0                         # the frill's top leans back over the neck
FRILL_SWEEP = -18.0                        # each half's outer edge swept back
FRILL_H, FRILL_W = 11.6, 8.6
DRAPE_Z = (-6.4, 5.6)
HEAD_DZ = 2.0                              # the head is drawn here and slid back onto a shorter neck


def interp(pts, z, k=1):
    if z <= pts[0][0]:
        return pts[0][k]
    for a, b in zip(pts, pts[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[k] + (b[k] - a[k]) * t
    return pts[-1][k]


def back_y(z):
    return interp(TORSO, z, 1)


def belly_y(z):
    return interp(TORSO, z, 1) - interp(TORSO, z, 2)


def ext(angles, i, thick, valley_up=True):
    """Valley fill: run a link on past a concave corner (docs/03 rule 3)."""
    front = rear = 0.0
    sgn = 1 if valley_up else -1
    if i > 0 and sgn * (angles[i] - angles[i - 1]) > 0:
        front = thick * math.tan(abs(angles[i] - angles[i - 1]) / 2) + 0.05
    if i + 1 < len(angles) and sgn * (angles[i + 1] - angles[i]) > 0:
        rear = thick * math.tan(abs(angles[i + 1] - angles[i]) / 2) + 0.05
    return front, rear


def tag(c, **kw):
    c.update(kw)
    return c


def section(bone, name, pts, hw_top, hw_side, drop, rise, inset, mat, decal, parts=("top", "bev", "flank", "lowflank", "lowbev", "belly"),
            flank_th=None, belly_mat=None, belly_decal=None, top_th=None):
    """A rounded body section along a side profile: narrow top, bevels rolled down to the
    flanks, flanks, bevels rolled in to a narrower belly. Left parts are mirrored."""
    tops = [(z, y) for z, y, _ in pts]
    bots = [(z, y - d) for z, y, d in pts]
    a_top = [math.atan2(tops[i + 1][1] - tops[i][1], tops[i + 1][0] - tops[i][0]) for i in range(len(pts) - 1)]
    a_bot = [math.atan2(bots[i + 1][1] - bots[i][1], bots[i + 1][0] - bots[i][0]) for i in range(len(pts) - 1)]
    reach = hw_side - hw_top
    w_up = math.hypot(reach, drop)
    w_lo = math.hypot(inset, rise)
    for i in range(len(pts) - 1):
        (za, ya, da), (zb, yb, db) = pts[i], pts[i + 1]
        dmin = min(da, db)
        odd = i % 2
        ln = math.hypot(zb - za, yb - ya)
        up = (0.0, (zb - za) / ln, -(yb - ya) / ln)
        if "top" in parts:
            th = top_th or drop + 1.6
            f, r = ext(a_top, i, th)
            m.slope(bone, f"{name}_top{i}", -(hw_top - 0.03 * odd), hw_top - 0.03 * odd, (za, ya), (zb, yb), th, mat, decal, extend=(f, r))
        if "bev" in parts:
            s, c = drop / w_up, reach / w_up
            nrm = (s, c * up[1], c * up[2])
            x = hw_top - 0.03 * odd
            f, r = ext(a_top, i, 1.3)
            m.plank(bone, f"{name}_bev{i}_l", (x, ya, za), (x, yb, zb), nrm, 0.0, w_up + 0.02, 1.3, mat, decal,
                    extend=(f + 0.02, r + 0.02))
            m.mirror(f"{name}_bev{i}_l", f"{name}_bev{i}_r")
        if "flank" in parts:
            th = flank_th if flank_th is not None else dmin * 0.66
            xo = hw_side - 0.04 * odd
            f, r = ext(a_top, i, th)
            m.slope(bone, f"{name}_fl{i}_l", xo - min(2.4, hw_side * 0.8), xo, (za, ya - drop), (zb, yb - drop), th, mat, decal, extend=(f, r))
            m.mirror(f"{name}_fl{i}_l", f"{name}_fl{i}_r")
        if "lowflank" in parts:
            h = max(da, db) * 0.62
            xo = hw_side - 0.02 - 0.04 * odd
            f, r = ext(a_bot, i, h, valley_up=False)
            fw = min(2.4, hw_side * 0.8)
            m.slope(bone, f"{name}_lf{i}_l", xo - fw, xo, (za, ya - da + rise + h), (zb, yb - db + rise + h), h, mat, decal,
                    extend=(f + 0.04, r + 0.04))
            m.mirror(f"{name}_lf{i}_l", f"{name}_lf{i}_r")
        if "lowbev" in parts:
            s, c = rise / w_lo, -inset / w_lo
            nrm = (s, c * up[1], c * up[2])
            x = hw_side - 0.02 - 0.04 * odd
            f, r = ext(a_bot, i, 1.2, valley_up=False)
            m.plank(bone, f"{name}_lb{i}_l", (x, ya - da + rise, za), (x, yb - db + rise, zb), nrm, 0.0, w_lo + 0.03, 1.2,
                    belly_mat or mat, belly_decal or decal, extend=(f + 0.02, r + 0.02))
            m.mirror(f"{name}_lb{i}_l", f"{name}_lb{i}_r")
        if "belly" in parts:
            hb = hw_side - inset + 0.04 - 0.03 * odd
            th = rise + 1.4
            f, r = ext(a_bot, i, th, valley_up=False)
            m.slope(bone, f"{name}_bel{i}", -hb, hb, (za, ya - da + th), (zb, yb - db + th), th, belly_mat or mat, belly_decal or decal,
                    extend=(f, r))


def strap(bone, name, pts, normal, width=0.5, thick=0.22, mat="strap", decal="strap", mirror=True):
    """A leather strap through 3-D points: one thin plank per leg, each running a hair past the joint."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        nm = f"{name}{i}_l" if mirror else f"{name}{i}"
        m.plank(bone, nm, a, b, normal, -width / 2, width, thick, mat, decal, lift=thick / 2, extend=(0.12, 0.12))
        if mirror:
            m.mirror(nm, f"{name}{i}_r")


def limb(bone, name, a, b, r, mat="paint", decal="limb"):
    """An octagonal limb from joint a to joint b: four slabs a 45 degree step apart about
    its axis, each a hair longer than the last so their ends never share a plane."""
    d = unit(sub(b, a))
    e1 = unit(cross(d, (0.0, 0.0, 1.0)))
    e2 = cross(d, e1)
    t = 2 * r * math.tan(math.radians(22.5))
    for k in range(4):
        th = math.radians(45.0 * k)
        n = tuple(math.cos(th) * e1[i] + math.sin(th) * e2[i] for i in range(3))
        anchor = tuple(a[i] + r * n[i] for i in range(3))
        toward = tuple(b[i] + r * n[i] for i in range(3))
        m.plank(bone, f"{name}{k}", anchor, toward, n, -t / 2, t, 2 * r, mat, decal, extend=(0.04 * k, 0.04 * k))


def build():
    B = "body"
    m.bone("root", None, (0, 0, 0))
    m.bone(B, "root", (0, 13.0, 0))
    m.bone("neck", B, (0, 17.0, -12.5))
    m.bone("head", "neck", (0, 16.5, -19.5), locators={"lead": [0, 13.6, -24.0]})
    m.bone("jaw", "head", (0, 13.0, -21.0))
    m.bone("tail", B, (0, 16.5, 12.5))
    m.bone("tail_tip", "tail", (0, 12.6, 23.0))
    for name, x, y, z in (("leg_fl", 5.4, 14.0, -9.2), ("leg_fr", -5.4, 14.0, -9.2), ("leg_bl", 5.6, 15.5, 9.4), ("leg_br", -5.6, 15.5, 9.4)):
        m.bone(name, B, (x, y, z))

    # --- torso: a barrel, golden above, the pink of the belly blended in by the paint
    section(B, "torso", TORSO, 4.4, 6.2, 2.0, 1.5, 1.3, "paint", "hide", belly_mat="paint2", belly_decal="belly")

    # --- neck: thick, runs into the chest; the step to the shoulders is splayed
    section("neck", "neck", NECK, 3.2, 5.0, 1.6, 1.3, 1.2, "paint", "hide", belly_mat="paint2", belly_decal="belly")
    m.taper_walls(B, "neckflare", rear=(6.15, -11.0), front=(5.0, -16.6), top_rear=back_y(-11.0) - 2.2, top_front=19.4 - 1.7, thick_x=1.8,
                  links=[(0.0, 1.0, 7.2, "paint", "hide")], extend=(0.6, 0.0))
    for c in m.cubes:
        if c["name"].startswith("neckflare"):
            c["seamless"] = True

    # --- head: skull, snout, parrot beak, cheek flares, jaw
    section("head", "skull", SKULL, 2.3, 3.7, 1.3, 1.1, 1.0, "paint", "hide", belly_mat="paint2", belly_decal="belly")
    section("head", "snout", SNOUT, 1.3, 2.4, 1.0, 0.8, 0.7, "paint", "hide", belly_mat="trim", belly_decal="lip")
    m.taper_walls("head", "cheek", rear=(3.66, -25.4), front=(2.36, -30.2), top_rear=16.9, top_front=14.7, thick_x=1.0,
                  links=[(0.0, 1.0, 3.6, "paint", "hide")], extend=(0.4, 0.0))
    for c in m.cubes:
        if c["name"].startswith("cheek"):
            c["seamless"] = True
    m.slope("head", "beak", -1.25, 1.25, (-33.0, 12.6), (-30.6, 15.7), 2.1, "trim", decal="beak", extend=(0.0, 0.7))
    m.slope("head", "beak_ridge", -0.7, 0.7, (-32.7, 13.2), (-30.0, 16.5), 0.9, "trim", decal="beak", extend=(0.0, 0.6))
    m.pair("head", "head", "jugal", 3.4, 4.5, 10.8, 14.6, -21.9, -19.5, "paint", rot=(8, 0, -18), pivot=(3.6, 14.6, -20.7), decal="hide")
    m.box("jaw", "jaw_rear", -3.1, 3.1, 10.3, 13.0, -25.6, -19.8, "paint2", decal="belly")
    m.box("jaw", "jaw_front", -2.05, 2.05, 11.25, 12.95, -31.1, -25.4, "trim", decal="lip")
    m.slope("jaw", "beak_low", -1.35, 1.35, (-32.4, 12.85), (-30.4, 12.4), 1.5, "trim", decal="beak", extend=(0.0, 0.8))

    # --- frill: ONE zero-thickness plate, the scalloped outline cut by alpha, painted by position
    px, py, pz = FRILL_PIVOT
    # two halves meeting on the centre line, each swept back: a shallow dish that reads from the side too
    m.box("head", "frill_l", 0.0, FRILL_W, py, py + FRILL_H, pz, pz, "frill", rot=(FRILL_TILT, FRILL_SWEEP, 0), pivot=FRILL_PIVOT,
          decal="frill", only=("north", "south"), dens=7)
    m.mirror("frill_l", "frill_r")

    # --- hood: leather over brow and nose bridge, an eye hole each side
    hood_pts = [(z + dz, y + 0.24, 0) for (z, y, _), dz in zip(SKULL, (-0.12, 0.12))]
    section("head", "hood", hood_pts, 2.52, 3.94, 1.36, 0, 0, "hood", "hood", parts=("top", "bev", "flank"), flank_th=2.6, top_th=1.0)
    nose = [(-28.9, interp(SNOUT, -28.9) + 0.22, 0), (-25.9, interp(SNOUT, -25.9) + 0.18, 0)]
    section("head", "hoodnose", nose, 1.52, 2.62, 1.04, 0, 0, "hood", "hood", parts=("top", "bev", "flank"), flank_th=1.5, top_th=0.9)

    # --- bridle: cheek strap to a ring at the corner of the mouth; reins back to the saddle
    strap("head", "cheekstrap", [(3.96, 15.6, -21.4), (3.8, 13.9, -23.6)], (1, 0, 0), width=0.55)
    m.pair("head", "head", "ring", 3.62, 4.08, 13.05, 14.15, -24.35, -23.45, "metal")
    strap("head", "rein_a", [(3.92, 13.4, -23.9), (4.4, 10.6, -19.6)], (1, 0, 0), width=0.45)
    strap("neck", "rein_b", [(4.4, 10.6, -17.6), (5.35, 11.3, -14.6)], (1, 0, 0), width=0.45)
    strap(B, "rein_c", [(5.35, 11.3, -14.6), (8.3, 13.2, -10.6), (7.2, 17.6, -7.0)], (1, 0, 0), width=0.45)
    # up over the blanket to the saddle horn, where the rider holds them
    strap(B, "rein_d", [(7.2, 17.6, -7.0), (5.4, back_y(-7.2) + 1.2, -7.3), (0.75, back_y(-7.2) + 2.7, -7.25)], (0.6, 1, 0), width=0.45)

    # --- saddle: a padded top over the back, a draped blanket each side, pommel, cantle, seat
    sad = [(z, back_y(z) + 0.32, 0) for z in (-7.4, -1.3, 6.4)]
    section(B, "saddle", sad, 4.6, 6.5, 2.0, 0, 0, "accent", "leather", parts=("top", "bev"), top_th=0.9)
    m.chain(B, "seat", -3.55, 3.55, [(z, back_y(z) + 0.95) for z in (-5.2, -1.0, 4.6)], 0.8, "seatpad", decal="leather")
    m.slope(B, "pommel", -2.6, 2.6, (-7.6, back_y(-7.6) + 2.6), (-5.0, back_y(-5.0) + 1.0), 1.9, "accent", decal="leather", extend=(0, 0.3))
    m.slope(B, "cantle", -3.7, 3.7, (4.0, back_y(4.0) + 0.9), (6.9, back_y(6.9) + 2.8), 1.7, "accent", decal="leather", extend=(0.4, 0))
    m.box(B, "horn", -0.55, 0.55, back_y(-7.0) + 1.6, back_y(-7.0) + 3.6, -7.6, -6.5, "accent", rot=(-20, 0, 0),
          pivot=(0, back_y(-7.0) + 2.0, -7.0), decal="leather")
    m.box(B, "drape_l", 6.6, 6.6, 10.4, 20.8, DRAPE_Z[0], DRAPE_Z[1], "accent", decal="drape", only=("east", "west"), dens=5)
    m.mirror("drape_l", "drape_r")
    # girth: down from the drape, round the lower bevel, under the belly
    gz = -0.9
    yb = belly_y(gz)
    m.pair(B, B, "girth_side", 6.17, 6.42, yb + 1.3, 12.4, gz, gz + 1.15, "strap", decal="strap")
    w_lo = math.hypot(1.3, 1.5)
    nrm = (1.5 / w_lo, -1.3 / w_lo, 0.0)
    m.plank(B, "girth_bev_l", (6.18 + 0.2 * nrm[0], yb + 1.5 + 0.2 * nrm[1], gz + 0.04), (6.18 + 0.2 * nrm[0], yb + 1.5 + 0.2 * nrm[1], gz + 1.11),
            nrm, -0.07, w_lo + 0.2, 0.33, "strap", "strap", extend=(0, 0))
    m.mirror("girth_bev_l", "girth_bev_r")
    m.box(B, "girth_under", -5.05, 5.05, yb - 0.22, yb + 0.12, gz, gz + 1.15, "strap", decal="strap")
    # breast collar: from the drape round the chest
    strap(B, "collar", [(6.62, 15.6, -6.3), (6.42, 13.6, -12.6), (5.0, 13.1, -14.3)], (1, 0, -0.25), width=0.6)
    m.box(B, "collar_front", -5.1, 5.1, 12.75, 13.45, -14.42, -14.08, "strap", decal="strap")

    # --- legs: stocky octagonal limbs, upper and lower tilted opposite ways, broad feet ON the ground, dark claws.
    # Built on the left, mirrored to the right.
    z = -9.2
    limb("leg_fl", "arm", (5.6, 15.2, z - 0.2), (5.95, 8.0, z + 0.7), 2.15)
    limb("leg_fl", "fore", (5.95, 8.6, z + 0.6), (5.9, 1.4, z - 0.3), 1.6)
    m.box("leg_fl", "hand", 4.2, 7.6, 0.0, 2.1, z - 2.6, z + 1.3, "paint", decal="limb")
    for i, off in enumerate((4.35, 5.55, 6.75)):
        m.box("leg_fl", f"fclaw{i}", off, off + 0.75, 0.0, 0.9, z - 3.45, z - 2.4, "claw", rot=(-12, 0, 0), pivot=(off + 0.37, 0.9, z - 2.4))
    z = 9.4
    limb("leg_bl", "thigh", (5.7, 16.4, z + 0.4), (6.0, 8.6, z - 1.4), 2.75)
    limb("leg_bl", "shin", (6.0, 9.4, z - 1.3), (6.0, 1.4, z + 1.4), 1.65)
    m.box("leg_bl", "foot", 4.15, 7.85, 0.0, 2.1, z - 1.4, z + 3.2, "paint", decal="limb")
    for i, off in enumerate((4.3, 5.6, 6.9)):
        m.box("leg_bl", f"bclaw{i}", off, off + 0.8, 0.0, 0.9, z - 2.3, z - 1.2, "claw", rot=(-12, 0, 0), pivot=(off + 0.4, 0.9, z - 1.2))
    for c in [c for c in m.cubes if c["bone"] in ("leg_fl", "leg_bl")]:
        name = c["name"]
        c["name"] = name + "_l"
        m.mirror(name + "_l", name + "_r", bone=c["bone"][:-1] + "r")

    # --- tail: tapering links sweeping down, the tip hooking up
    tail = [((11.0, 20.0), (15.5, 18.4), 3.6, 7.2), ((15.5, 18.4), (19.6, 16.1), 3.15, 5.9), ((19.6, 16.1), (23.2, 13.6), 2.7, 4.7)]
    tip = [((23.2, 13.6), (25.8, 12.4), 2.25, 3.6), ((25.8, 12.4), (28.0, 12.5), 1.85, 2.9), ((28.0, 12.5), (29.8, 14.4), 1.5, 2.3),
           ((29.8, 14.4), (30.4, 17.4), 1.15, 1.8)]
    for bone, links, base in (("tail", tail, 0), ("tail_tip", tip, 3)):
        ang = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b, _, _ in links]
        for i, (a, b, hw, th) in enumerate(links):
            f, r = ext(ang, i, th)
            f = max(f, 0.5)
            m.slope(bone, f"tail{base + i}", -hw, hw, a, b, th, "paint", decal="hide", extend=(f, r + 0.05))
    for c in m.cubes:
        if c["bone"] in ("head", "jaw"):
            c["origin"][2] = round(c["origin"][2] + HEAD_DZ, 5)
            if c["pivot"]:
                c["pivot"][2] = round(c["pivot"][2] + HEAD_DZ, 5)
    for b in ("head", "jaw"):
        m.bone_map[b]["pivot"][2] = round(m.bone_map[b]["pivot"][2] + HEAD_DZ, 4)
    m.bone_map["head"]["locators"]["lead"][2] += HEAD_DZ
    return m


# --- paint ------------------------------------------------------------------

FIXED = {
    "paint": (226, 172, 72), "paint2": (226, 162, 158), "trim": (238, 206, 150), "accent": (92, 62, 48), "seat": (70, 46, 36),
    "hood": (84, 58, 46), "seatpad": (74, 48, 38), "strap": (62, 40, 32), "metal": (196, 184, 160), "claw": (64, 46, 42), "frill": (226, 158, 154),
}
PINK_LINE = [(-34, 12.6), (-26, 13.0), (-21, 14.0), (-16, 14.4), (-12, 13.6), (-6, 13.4), (0, 12.8), (6, 13.0), (11, 14.6), (16, 15.4),
             (21, 13.6), (26, 11.6), (34, 12.6)]
NOSTRIL = (1.55, 14.2, -28.0)
DARK_SPOT = (150, 98, 40)


def palette(variant):
    if variant == "dusk":
        return {**FIXED, "paint": (150, 156, 140), "paint2": (214, 176, 168), "frill": (204, 120, 104), "trim": (226, 214, 186),
                "accent": (60, 54, 62), "hood": (56, 48, 56), "seat": (44, 38, 46), "seatpad": (50, 42, 50), "strap": (40, 34, 40)}
    return dict(FIXED)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def hide(p, pink=True):
    q, f, col = p.local(), p.face, p.col
    x, y, z = q
    pal = {**p.fixed, **p.palette}
    skin = pal["paint"]
    dark = mix(skin, (110, 64, 24), 0.42)
    # mottled scales: by position, so the pattern runs on from link to link
    cell = (math.floor(x / 0.9), math.floor(y / 0.7), math.floor(z / 0.9))
    h = noise("s", *cell)
    if h > 0.34:
        col = mix(col, dark, 0.55)
    elif h < -0.4:
        col = mix(col, (255, 236, 170), 0.22)
    # short wrinkle dashes on the sides, the way the sketch hatches its folds
    if f not in ("up", "down"):
        row = math.floor(y * 1.6)
        seg = math.floor((z + noise("r", row) * 3) / 1.3)
        if (y * 1.6) % 1.0 < 0.2 and noise("d", row, seg) > 0.05:
            col = mix(col, dark, 0.5)
    else:
        if f == "up" and abs(x) < 1.8 and noise("b", math.floor(z / 1.6)) > 0.0:
            col = mix(col, dark, 0.3)                      # darker blotches down the spine
    if pink:
        under = interp(PINK_LINE, z)
        w = 1.0 if f == "down" else smooth((under + 1.6 - y) / 3.0)
        if w > 0:
            col = mix(col, mul(pal["paint2"], 0.98), w * 0.9)
    return col


def frill(p):
    """The frill plate, by position in its own plane: x across, s up from the base."""
    q = p.local()
    x, s = q[0], q[1] - FRILL_PIVOT[1]
    if s < 0 or s > FRILL_H:
        return None
    mid = 5.2
    a = 3.4 + (FRILL_W - 3.4) * (s / mid) ** 0.75 if s < mid else FRILL_W
    v = (abs(x) / a) ** 2.4 + (max(0.0, s - mid) / (FRILL_H - mid)) ** 2.4
    theta = math.atan2(x, s - 2.0)
    lobes = 1.0 - 0.085 * (1.0 - abs(math.cos(theta * 4.5)))       # the scalloped edge
    if v > lobes:
        return None
    pal = {**p.fixed, **p.palette}
    pink = pal["frill"]
    rim = mix(pink, (214, 132, 70), 0.55)
    col = mix(pink, (250, 214, 200), 0.35 * (1 - v))              # pale toward the middle
    vein = abs(((theta / math.pi) * 9 + 0.5) % 1.0 - 0.5)
    if vein < 0.06 and 0.15 < v < 0.75:
        col = mix(col, (186, 104, 112), 0.5)
    if v > lobes - 0.2:
        col = rim
        knob = abs(math.cos(theta * 4.5))
        if knob > 0.8 and v > lobes - 0.12:
            col = mix(rim, (250, 196, 120), 0.5)                   # epoccipital knobs at the lobes
        if v > lobes - 0.05:
            col = mul(rim, 0.72)
    if noise("f", math.floor(x * 1.4), math.floor(s * 1.4)) > 0.38:
        col = mul(col, 0.93)
    return col


def hood(p):
    q, f, col = p.local(), p.face, p.col
    x, y, z = q
    c = p.cube
    o, sz = c["origin"], c["size"]
    # worn leather
    if noise("h", math.floor(x * 2), math.floor(y * 2), math.floor(z * 2)) > 0.3:
        col = mul(col, 1.1)
    if f in ("east", "west"):
        d = math.hypot(y - EYE[0], z - EYE[1]) if "hood_fl" in c["name"] else 99
        if d < EYE_R + 0.25:
            if d > EYE_R:
                return (34, 22, 18)                                   # the hole's dark edge
            pal = {**p.fixed, **p.palette}
            if d > EYE_R - 0.22:
                return mul(pal["paint"], 0.85)                         # eyelid
            dy, dz = y - EYE[0], z - EYE[1]
            if math.hypot(dy - 0.18, dz + 0.2) < 0.16:
                return (250, 250, 250)                                 # glint
            if math.hypot(dy, dz + 0.05) < 0.28:
                return (22, 24, 30)                                    # pupil
            return mix((70, 150, 206), (40, 96, 150), smooth((d) / (EYE_R - 0.2)))
        if y - o[1] < 0.42:
            col = mul(p.col, 0.7)
            if int((z - o[2]) * 3) % 2 == 0 and 0.15 < y - o[1] < 0.27:
                col = (176, 140, 110)                                  # stitches along the hem
    if f == "up" and "hood_top" in c["name"] and abs(x) < 0.12:
        col = mul(col, 0.75)                                          # the centre seam
    return col


def leather(p, base=None):
    col = base or p.col
    q = p.local()
    if noise("l", math.floor(q[0] * 1.5), math.floor(q[1] * 1.5), math.floor(q[2] * 1.5)) > 0.32:
        col = mul(col, 1.12)
    if (p.i in (1, p.w - 2) or p.j in (1, p.h - 2)) and min(p.w, p.h) >= 6 and (p.i + p.j) % 3 == 0:
        col = mix(col, (190, 156, 120), 0.6)                          # stitched border
    return col


def drape(p):
    q = p.local()
    y, z = q[1], q[2]
    z0, z1 = DRAPE_Z
    t = (z - z0) / (z1 - z0)
    top = back_y(z) + 0.32 - 2.0 + 0.18
    bottom = 12.0 + 0.55 * math.sin(z * 0.95) + 0.35 * math.sin(z * 2.3 + 1.0) + 1.6 * (abs(t - 0.5) * 2) ** 3
    if y > top or y < bottom:
        return None
    col = p.col
    fold = math.cos(z * 1.25 + 0.5) * smooth((top - y) / 4.0)
    col = mul(col, 0.92 + 0.24 * fold)                                 # soft folds, flatter near the top
    if top - y < 0.5:
        col = mul(col, 1.18)                                            # the rolled top edge catches the light   # soft folds, flatter near the top
    if abs(z + 0.9 - 0.575) < 0.7:
        col = {**p.fixed, **p.palette}["strap"]
        if abs(z + 0.9 - 0.575) > 0.55:
            col = mul(col, 0.8)
        return col
    if y - bottom < 0.45:
        col = mul(col, 0.78)
        if 0.18 < y - bottom < 0.3 and int(z * 3) % 2 == 0:
            col = (176, 140, 110)
    if noise("w", math.floor(y * 1.5), math.floor(z * 1.5)) > 0.33:
        col = mul(col, 1.1)
    return col



def decal(p):
    d = p.cube["decal"]
    if d == "hide":
        return hide(p)
    if d == "limb":
        col = hide(p, pink=False)
        q = p.local()
        sx = 1 if p.cube["origin"][0] > 0 else -1
        if p.face == ("west" if sx < 0 else "east"):                       # the inner side of the leg (game-true: east is low x)
            col = mix(col, p.palette.get("paint2", p.fixed["paint2"]), 0.55)
        if q[1] < 2.6:
            col = mix(col, (150, 104, 60), 0.25)                           # dusty feet
        return col
    if d == "belly":
        q = p.local()
        col = p.col
        if p.face in ("down", "east", "west", "north", "south") and int(q[2] * 1.1 + 100) % 2 == 0:
            col = mul(col, 0.9)                                            # soft folds across the belly and throat
        return col
    if d == "lip":
        return mul(p.col, 0.95) if p.face in ("east", "west") and p.j == 0 else p.col
    if d == "beak":
        q = p.local()
        col = mix(p.col, (150, 120, 90), smooth((-q[2] - 29.0) / 2.0) * 0.5)
        if p.face in ("east", "west") and math.hypot(q[1] - NOSTRIL[1], q[2] - NOSTRIL[2]) < 0.35:
            return (60, 40, 30)
        return col
    if d == "frill":
        return frill(p)
    if d == "hood":
        return hood(p)
    if d in ("leather", "seat"):
        return leather(p)
    if d == "drape":
        return drape(p)
    if d == "strap":
        col = p.col
        if p.i % 3 == 1 and p.face in ("east", "west", "up", "north", "south") and min(p.w, p.h) > 1:
            col = mul(col, 1.25)
        return col
    return p.col


ALL_BONES = {"root", "body", "neck", "head", "jaw", "tail", "tail_tip", "leg_fl", "leg_fr", "leg_bl", "leg_br"}
LEG_SWING = "math.cos(q.modified_distance_moved * 32.0) * 30.0 * math.clamp(q.modified_move_speed * 3.0, 0.0, 1.0)"

SPEC = dict(
    rp=OUT, cap=320, density=3.2, atlas=(1024, 256), grain=0.02,
    variants=("golden", "dusk"),
    groups={"all": ALL_BONES},
    poses={"rest": {"root": (0, 0, 0)}},
    visibility=("rest",),
    spinning=("neck", "head", "jaw", "tail", "tail_tip", "leg_fl", "leg_fr", "leg_bl", "leg_br"),
    clips={
        "roar": (0.9, None, {
            "neck": {"rotation": {"0.0": (0, 0, 0), "0.3": (-14, 0, 0), "0.9": (0, 0, 0)}},
            "head": {"rotation": {"0.0": (0, 0, 0), "0.3": (-16, 0, 0), "0.9": (0, 0, 0)}},
            "jaw": {"rotation": {"0.0": (0, 0, 0), "0.3": (24, 0, 0), "0.9": (0, 0, 0)}}}),
        "stride": (0.5, None, {
            "leg_fl": {"rotation": {"0.0": (0, 0, 0), "0.5": (-28, 0, 0)}},
            "leg_br": {"rotation": {"0.0": (0, 0, 0), "0.5": (-28, 0, 0)}},
            "leg_fr": {"rotation": {"0.0": (0, 0, 0), "0.5": (28, 0, 0)}},
            "leg_bl": {"rotation": {"0.0": (0, 0, 0), "0.5": (28, 0, 0)}},
            "tail": {"rotation": {"0.0": (0, 0, 0), "0.5": (0, 10, 0)}},
            "tail_tip": {"rotation": {"0.0": (0, 0, 0), "0.5": (0, 14, 0)}}}),
    },
    base_animations={
        "walk": {"loop": True, "bones": {
            "leg_fl": {"rotation": [LEG_SWING, 0, 0]},
            "leg_br": {"rotation": [LEG_SWING, 0, 0]},
            "leg_fr": {"rotation": ["-" + LEG_SWING, 0, 0]},
            "leg_bl": {"rotation": ["-" + LEG_SWING, 0, 0]},
            "body": {"rotation": [0, 0, "math.sin(q.modified_distance_moved * 32.0) * 2.5 * math.clamp(q.modified_move_speed * 3.0, 0.0, 1.0)"]},
            "neck": {"rotation": ["math.sin(q.modified_distance_moved * 64.0) * 3.0 * math.clamp(q.modified_move_speed * 3.0, 0.0, 1.0)", 0, 0]},
            "tail": {"rotation": [0, "math.sin(q.modified_distance_moved * 32.0) * 9.0 * math.clamp(q.modified_move_speed * 3.0, 0.0, 1.0)", 0]},
            "tail_tip": {"rotation": [0, "math.sin(q.modified_distance_moved * 32.0 - 50.0) * 12.0 * math.clamp(q.modified_move_speed * 3.0, 0.0, 1.0)", 0]}}},
        "idle": {"loop": True, "bones": {
            "body": {"position": [0, "math.sin(q.life_time * 100.0) * 0.12", 0]},
            "tail": {"rotation": ["math.sin(q.life_time * 60.0) * 2.0", "math.sin(q.life_time * 45.0) * 6.0", 0]},
            "tail_tip": {"rotation": ["math.sin(q.life_time * 60.0 - 40.0) * 4.0", "math.sin(q.life_time * 45.0 - 50.0) * 10.0", 0]},
            "jaw": {"rotation": ["math.max(0.0, math.sin(q.life_time * 40.0) - 0.85) * 40.0", 0, 0]}}},
        "look_at_target": {"loop": True, "bones": {
            "neck": {"rotation": ["q.target_x_rotation * 0.4", "q.target_y_rotation * 0.4", 0]},
            "head": {"rotation": ["q.target_x_rotation * 0.4", "q.target_y_rotation * 0.4", 0]}}},
    },
    fixed=FIXED, palette=palette, decal=decal,
)

if __name__ == "__main__":
    build()
    sys.exit(run(sys.argv[1:], m, SPEC))
