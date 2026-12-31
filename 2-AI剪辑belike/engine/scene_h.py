"""横屏版 ·「你以为的」：一张桌面一镜到底，镜头卡着鼓点急起急停。
全景 → 电脑 → 手敲字 → 屏幕 → 回车 → 自动剪辑 → 成片弹出。
先跑 python3 make_tex_h.py。
blender -b -P scene_h.py -- --still 10,40      # 单帧
blender -b -P scene_h.py                        # 整段 → frames_h/
"""
import argparse
import math
import sys
from pathlib import Path

import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
TEX = ROOT / "texh"
FPS, BPM, BEATS, LEAD = 24, 112, 67, 5      # LEAD：正片前多留几拍给合着的电脑（盖子上有 POV 那句）
OFF = 0.2                                    # 音乐（12月7日.mp3，从头用）第一下重拍离整拍网格的偏移，秒
GRAVITY = 26.0
# 配色：浅底 / 主色 / 深底 / 电脑底座 / 键帽 / 屏幕外壳 / 星星
PALS = {
    "0陶土米白": ("#F4EFE6", "#D97757", "#1F1E1C", "#DDD3C2", "#FBF8F2", "#2A2826", "#FFFFFF"),
    "1克莱因蓝": ("#F2F0EB", "#1F3BFF", "#0B0B14", "#D5DAEE", "#FFFFFF", "#0B0B14", "#E8FF3A"),
    "2荧光绿黑": ("#EDEDE6", "#C6FF3D", "#111111", "#2B2B2B", "#444444", "#111111", "#FFFFFF"),
    "3粉红番茄": ("#FFE3EC", "#FF3B30", "#3B0A1E", "#FFC2D4", "#FFF5F8", "#7A1030", "#FFD23F"),
    "4紫配橙": ("#F3E9FF", "#FF6B1A", "#2A0F5C", "#C9B3FF", "#F6F0FF", "#2A0F5C", "#FFE14D"),
    "5墨绿奶黄": ("#F6E7B4", "#0F5C4A", "#0A2A22", "#E9C46A", "#FFF6D6", "#0A2A22", "#F26B4E"),
    "A黑黄经典": ("#F4F1EA", "#FFC629", "#0E0E0E", "#1A1A1A", "#303030", "#0E0E0E", "#FFFFFF"),
    "B黄底黑机粉点缀": ("#FFC629", "#FF4F9A", "#0E0E0E", "#161616", "#2C2C2C", "#0E0E0E", "#FFFFFF"),
    "C黑底白机青点缀": ("#1B1B1B", "#FFC629", "#000000", "#F4F1EA", "#FFFFFF", "#FFC629", "#37E2D5"),
    "6黑白一点红": ("#FFFFFF", "#FF2D2D", "#000000", "#E4E4E4", "#FFFFFF", "#000000", "#FF2D2D"),
}
PAL = "0陶土米白"
GROUND, ACCENT, INK, BASE_C, KEY_C, LID_C, STAR_C = PALS[PAL]
MAT_C, RARE, SKIN = "#E6DDCE", "#2E7D5B", "#1F1E1C"
TILT = math.radians(-12)
PROMPT_N = 16


O = 8                                                 # 后半段（音乐全开以后）的拍子是按旧时间线写的，整体晚 8 拍才对上音乐


def fo8(beat):
    return fb(beat + O)


# v16：音乐从头到尾不剪（剪过一刀、两刀，她都觉得不顺）。片子缩短以后，所有卡点直接按完整的音乐重排，都落在拍子上。
# 所以 CUTS 现在是空的，mb(n) 原样返回；这套机制留着，万一以后真要跳过音乐里的一段。
CUTS = ()


# 这首歌是真人打鼓，后半段比 112 的固定网格越来越快（到结尾差近 6 帧）。第 41 拍（fb 编号）起用实测的鼓点时间（秒）。
REAL_T = dict(zip(range(41, 76), (24.82, 25.35, 25.87, 26.40, 26.94, 27.49, 28.03, 28.57, 29.08, 29.62, 30.15, 30.67, 31.21, 31.72, 32.24, 32.77, 33.30, 33.83,
                                  34.34, 34.86, 35.39, 35.93, 36.45, 36.97, 37.51, 38.03, 38.56, 39.07, 39.60, 40.14, 40.67, 41.20, 41.73, 42.26, 42.78)))


def beat_t(b):
    """第几拍（fb 编号）→ 音乐里的第几秒"""
    if b <= 40:
        return OFF + (b + LEAD) * 60 / BPM
    if b >= 75:
        return REAL_T[75] + (b - 75) * 0.527
    lo = int(b)
    t0 = REAL_T[lo] if lo > 40 else OFF + (40 + LEAD) * 60 / BPM
    return t0 + (REAL_T[lo + 1] - t0) * (b - lo)


def mb(n):
    for c, L in CUTS:
        if n >= c:
            n += L
    return n


def fb(beat):
    """第几拍 → 第几帧（每拍从序号算，不累加，免得漂）。"""
    b = beat - sum(min(max(beat - (c + O), 0), L) for c, L in CUTS)
    return 1 + round(beat_t(b) * FPS)


N = fb(BEATS) + 10                                     # 结尾：点完关注下一拍盖子“啪”合上，再停 10 帧


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--still")
    p.add_argument("--pal", default=PAL)
    p.add_argument("--draft", action="store_true")
    p.add_argument("--uhd", action="store_true")       # 出 4K（3840×2160）
    p.add_argument("--range")
    return p.parse_args(argv)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def key(ob, frame, interp=None, **kw):
    for attr, val in kw.items():
        setattr(ob, attr, val)
        ob.keyframe_insert(attr, frame=frame)


def interp(owner, mode):
    """owner（物体或材质节点树）的所有关键帧改成 mode：CONSTANT 阶梯 / LINEAR 匀速。"""
    act = owner.animation_data.action
    curves = []
    if len(getattr(act, "fcurves", [])):
        curves = list(act.fcurves)
    else:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def _toon(m, shade):
    """两色平涂：受光面一个色、背光面和影子一个色，中间只有很窄的过渡。"""
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    dif = t.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = t.nodes.new("ShaderNodeShaderToRGB")
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.34, 0.42
    ramp.color_ramp.elements[0].color = shade
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    em = t.nodes.new("ShaderNodeEmission")
    t.links.new(dif.outputs["BSDF"], s2r.inputs["Shader"])
    t.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    t.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return t, ramp, em


def mat_lit(name, color, rough=0.6, shade=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    base = lin(color)
    t, ramp, em = _toon(m, (shade * 1.05, shade * 0.97, shade * 0.88, 1))
    mul = t.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs["Fac"].default_value = 1
    mul.inputs["Color1"].default_value = base
    t.links.new(ramp.outputs["Color"], mul.inputs["Color2"])
    t.links.new(mul.outputs["Color"], em.inputs["Color"])
    return m


def mat_tex(name, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, ramp, em = _toon(m, (0.82, 0.79, 0.76, 1))
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img), check_existing=True)
    tex.extension = "EXTEND"
    mul = t.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs["Fac"].default_value = 1
    t.links.new(tex.outputs["Color"], mul.inputs["Color1"])
    t.links.new(ramp.outputs["Color"], mul.inputs["Color2"])
    t.links.new(mul.outputs["Color"], em.inputs["Color"])
    return m


def mat_flat(name, img=None, color=None, movie=None):
    """不受光：屏幕里的东西都用这个（2D）。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    em = t.nodes.new("ShaderNodeEmission")
    if img is None:
        em.inputs["Color"].default_value = lin(color)
        t.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img), check_existing=True)
    if movie:                                          # (从第几帧开始放, 放多少帧)
        iu = tex.image_user
        iu.frame_start, iu.frame_duration = movie
        iu.use_cyclic = True
        iu.use_auto_refresh, iu.use_cyclic = True, True
        t.links.new(tex.outputs["Color"], em.inputs["Color"])
        t.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m
    tr = t.nodes.new("ShaderNodeBsdfTransparent")
    mix = t.nodes.new("ShaderNodeMixShader")
    t.links.new(tex.outputs["Color"], em.inputs["Color"])
    t.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    t.links.new(tr.outputs["BSDF"], mix.inputs[1])
    t.links.new(em.outputs["Emission"], mix.inputs[2])
    t.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def mat_gloss(name, img=None, color=None):
    """亮面：有高光，像亚克力 / 玻璃片。只给「我」说的话用。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.1
    for nm, v in (("Specular IOR Level", 0.9), ("Coat Weight", 1.0), ("Coat Roughness", 0.04), ("Emission Strength", 0.5)):
        if nm in b.inputs:
            b.inputs[nm].default_value = v
    em = "Emission Color" if "Emission Color" in b.inputs else "Emission"
    if img is None:
        b.inputs["Base Color"].default_value = lin(color)
        b.inputs[em].default_value = lin(color)
    else:
        tex = t.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(img), check_existing=True)
        t.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        t.links.new(tex.outputs["Color"], b.inputs[em])
    return m


def shatter(w, h, rnd):
    """把一块 w×h 的片切成不规则的碎片（像玻璃裂纹）。返回 [多边形顶点列表]。"""
    gx = max(2, round(w / 0.36))
    seeds = [((a + 0.5 + rnd.uniform(-0.36, 0.36)) / gx * w - w / 2, (b + 0.5 + rnd.uniform(-0.3, 0.3)) / 2 * h - h / 2)
             for a in range(gx) for b in range(2)]
    r = h * 0.34                                         # 和 chip() 一样的圆角
    outline = [(cx + r * math.cos(math.radians(a0 + 90 * k / 5)), cz + r * math.sin(math.radians(a0 + 90 * k / 5)))
               for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270))
               for k in range(6)]
    out = []
    for s0 in seeds:
        poly = list(outline)
        for o in seeds:
            if o is s0 or len(poly) < 3:
                continue
            mx, mz = (s0[0] + o[0]) / 2, (s0[1] + o[1]) / 2
            nx, nz = o[0] - s0[0], o[1] - s0[1]
            d = [(x - mx) * nx + (z - mz) * nz for x, z in poly]
            new = []
            for k in range(len(poly)):
                p0, p1, d0, d1 = poly[k], poly[(k + 1) % len(poly)], d[k], d[(k + 1) % len(poly)]
                if d0 <= 0:
                    new.append(p0)
                if (d0 < 0) != (d1 < 0) and d0 != d1:
                    tt = d0 / (d0 - d1)
                    new.append((p0[0] + (p1[0] - p0[0]) * tt, p0[1] + (p1[1] - p0[1]) * tt))
            poly = new
        if len(poly) >= 3:
            out.append(poly)
    return out


def word3d(text, size, front, side, depth=0.42):
    """一个立着的立体词（正面朝 -Y，底边在 z=0，左右居中）。"""
    cu = bpy.data.curves.new("w_" + text, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x = text, size, depth, "CENTER"
    ob = bpy.data.objects.new("w_" + text, cu)
    bpy.context.collection.objects.link(ob)
    # 粗字体的字面比原来的更纱黑体大、英文更宽：先量原字体的词宽，再把新字体缩到一样宽，字塔才不会撑出画面
    cu.font = bpy.data.fonts.load(str(ROOT.parent / "fonts" / "SarasaUiSC-Bold.ttf"), check_existing=True)
    bpy.context.view_layer.update()
    w_ref = ob.dimensions.x
    cu.font = bpy.data.fonts.load(str(ROOT.parent / "fonts" / "SarasaUiSC-Bold.ttf"), check_existing=True)
    bpy.context.view_layer.update()
    cu.size = size * w_ref / ob.dimensions.x
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    me = ob.data
    zmin = min(v.co.y for v in me.vertices)
    for v in me.vertices:                               # 字本来躺在 XY 平面：立起来，底边落到 z=0
        v.co = (v.co.x, -v.co.z, v.co.y - zmin)
    me.update()
    ob["w"] = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
    ob["h"] = max(v.co.z for v in me.vertices)
    me.materials.append(side)
    me.materials.append(front)
    for pl in me.polygons:
        pl.material_index = 1 if pl.normal.y < -0.9 else 0
    return ob


def tower(rows, beats, f_out, y=-3.0):
    """一个词一个词从天上砸下来、一层层摞成字塔；f_out 那一帧朝镜头炸开飞走。
    rows: [[(词, 字号, 正面材质, 侧面材质), ...], ...] 从下往上；beats 按词的顺序给。"""
    rnd = random.Random(len(beats) * 7 + int(f_out))
    z, n, last = 0.02, 0, len(beats) - 1
    for row in rows:
        obs = [word3d(*w) for w in row]
        gap = 0.6
        total = sum(o["w"] for o in obs) + gap * (len(obs) - 1)
        x = -total / 2
        for ob in obs:
            cx = x + ob["w"] / 2
            x += ob["w"] + gap
            f = fb(beats[n])
            if n == 0:                                  # 第一个词：先悬在高处，地上的影子越来越大
                key(ob, 1, location=(cx, y, 7.5), scale=(1, 1, 1), rotation_euler=(0, 0, 0))
                key(ob, max(2, f - 4), location=(cx, y, 5.0))
            else:
                key(ob, 1, location=(cx, y, 40), scale=(1, 1, 1), rotation_euler=(0, 0, 0))
                key(ob, f - 4, location=(cx, y, z + 6.5))
            key(ob, f, location=(cx, y, z), scale=(1, 1, 1))
            key(ob, f + 1, scale=(1.08, 1, 0.8))        # 落地压扁一下
            key(ob, f + 4, scale=(0.97, 1, 1.06))
            key(ob, f + 6, scale=(1, 1, 1))
            for m in range(n + 1, last + 1):            # 上面每砸下来一个，下面的被压一下
                fm = fb(beats[m])
                key(ob, fm, scale=(1, 1, 1))
                key(ob, fm + 1, scale=(1.03, 1, 0.93))
                key(ob, fm + 4, scale=(1, 1, 1))
            key(ob, f_out - 1, location=(cx, y, z), scale=(1, 1, 1), rotation_euler=(0, 0, 0))
            key(ob, f_out + 6, location=(cx * 3.2 + rnd.uniform(-1, 1), -19.0, z * 1.4 + rnd.uniform(0.5, 2.5)),
                scale=(1.4, 1.4, 1.4), rotation_euler=(rnd.uniform(-1.2, 1.2), rnd.uniform(-0.8, 0.8), rnd.uniform(-1.0, 1.0)))
            key(ob, f_out + 7, scale=(0.001,) * 3)
            n += 1
        z += max(o["h"] for o in obs) + 0.07


def box(name, size, loc, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 5
        for poly in ob.data.polygons:
            poly.use_smooth = True
        b.harden_normals = True
    return ob


def plane(name, w, h, loc, material, parent, anchor="c"):
    """竖着的平面（XZ），朝 -Y。anchor: c 中心 / l 左边 / r 右边 为原点。"""
    x0, x1 = {"c": (-w / 2, w / 2), "l": (0, w), "r": (-w, 0)}[anchor]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((x0, 0, -h / 2), (x1, 0, -h / 2), (x1, 0, h / 2), (x0, 0, h / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.parent = parent
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def img_size(file, ppm=400):
    im = bpy.data.images.load(str(TEX / file), check_existing=True)
    return im.size[0] / ppm, im.size[1] / ppm


def pop(ob, f, hide_before=True):
    if hide_before:
        key(ob, 1, scale=(0.001, 0.001, 0.001))
        key(ob, f - 1, scale=(0.001, 0.001, 0.001))
    key(ob, f + 2, scale=(1.14, 1.14, 1.14))
    key(ob, f + 4, scale=(1, 1, 1))


def vanish(ob, f):
    key(ob, f - 2, scale=(1, 1, 1))
    key(ob, f, scale=(0.001, 0.001, 0.001))


def hand(name, x, y):
    skin = mat_lit("skin_" + name, SKIN, 0.7, shade=0.55)
    palm = box(name, (0.5, 0.5, 0.12), (x, y, 0.3), skin, 0.05)
    for i in range(4):
        fg = box(f"{name}_f{i}", (0.1, 0.36, 0.1), (x - 0.18 + i * 0.12, y + 0.4, 0.3), skin, 0.045)
        fg.parent = palm
        fg.matrix_parent_inverse = palm.matrix_world.inverted()
    side = -1 if x < 0 else 1
    th = box(f"{name}_t", (0.1, 0.3, 0.1), (x - side * 0.3, y + 0.18, 0.3), skin, 0.045)
    th.parent = palm
    th.matrix_parent_inverse = palm.matrix_world.inverted()
    arm = box(f"{name}_arm", (0.34, 2.4, 0.16), (x, y - 1.4, 0.3), mat_lit("sleeve_" + name, "#FBF8F2", 0.8), 0.06)
    arm.parent = palm
    arm.matrix_parent_inverse = palm.matrix_world.inverted()
    return palm


def card(name, w, h, front, side, parent):
    """有一点厚度的卡片，正面（朝 -Y）贴图。"""
    ob = box(name, (w, 0.05, h), (0, 0, 0), side, 0.012)
    ob.data.materials.append(front)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        if f.normal.y < -0.9:
            f.material_index = 1
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x / w + 0.5, lp.vert.co.z / h + 0.5)
    bm.to_mesh(ob.data)
    bm.free()
    ob.parent = parent
    return ob


def star(name, r, loc, material, parent):
    """四角星（bling 用），竖着朝 -Y。"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = []
    for i in range(8):
        a = math.pi / 4 * i
        rr = r if i % 2 == 0 else r * 0.24
        vs.append(bm.verts.new((rr * math.sin(a), 0, rr * math.cos(a))))
    c = bm.verts.new((0, 0, 0))
    for i in range(8):
        bm.faces.new((c, vs[(i + 1) % 8], vs[i]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.parent = parent
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def twinkle(ob, f, hold=3, big=1.0):
    key(ob, 1, scale=(0.001,) * 3, rotation_euler=(0, 0, 0))
    key(ob, f - 1, scale=(0.001,) * 3, rotation_euler=(0, 0, 0))
    key(ob, f + 2, scale=(big,) * 3, rotation_euler=(0, 0.8, 0))
    key(ob, f + 2 + hold, scale=(big * 0.8,) * 3, rotation_euler=(0, 1.3, 0))
    key(ob, f + 5 + hold, scale=(0.001,) * 3, rotation_euler=(0, 1.9, 0))


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


ASK_T = [-9, -8, -7, -6.5, -6, -5.5]                 # 开头：评论一条条冒出来
DARK = "#161616"                                     # 屏幕界面的底色；「实际的」标题的黑底用同一个黑
PHONE = Vector((-2.75, -0.9, 0))                     # 手机平放在电脑左前方，同一张桌面
OPEN_CAM = Vector((0, -13.8, 4.4))


def chip(name, w, h, thick, front, side):
    """一片有厚度的圆角对话气泡（右下带小尾巴）。正面朝 -Y，原点在背面中心。"""
    r = h * 0.34
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        if a0 == 270:                                   # 尾巴插在右下角之前
            pts += [(w / 2 - r - 0.42 * h, -h / 2), (w / 2 - r - 0.02 * h, -h / 2 - 0.3 * h), (w / 2 - r - 0.02 * h, -h / 2)]
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts])
    bm.normal_update()
    if face.normal.y > 0:
        face.normal_flip()
    uv = bm.loops.layers.uv.new()
    for lp in face.loops:
        lp[uv].uv = (lp.vert.co.x / w + 0.5, lp.vert.co.z / h + 0.5)
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, -thick, 0))        # 往镜头方向挤：新挤出的那张是正面
    bm.normal_update()
    for f in bm.faces:
        f.material_index = 1 if f.normal.y < -0.9 else 0
        f.smooth = False
    # 挤出后原来那张面成了背面，正面是新挤出来的那张；把整体挪回去，让正面在 y=0
    bm.to_mesh(me)
    bm.free()
    me.materials.append(side)
    me.materials.append(front)
    return me


def opening():
    """手机立在地上“嘀嘀”震两下；评论先是屏幕里一张平面小卡，然后鼓成有厚度的圆角小片飘到空间里；
    最后喷出一群小气泡擦着镜头飞过去（近虚远实）。"""
    tilt = math.radians(-90)                            # 平躺，屏幕朝上，顶朝里
    MP = Matrix.Translation(PHONE + Vector((0, 0, 0.06))) @ Matrix.Rotation(0.22, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
    body = box("phone", (1.0, 0.1, 2.0), (0, 0, 0), mat_lit("phone", "#0E0E0E", 0.5), 0.07)
    scr = plane("phone_scr", 0.88, 1.85, (0, -0.0512, 0), mat_flat("phone_scr", TEX / "phone.png"), body)
    key(scr, 1, scale=(0.001,) * 3)
    key(scr, fb(-10), scale=(1, 1, 1))                 # 震完两下，屏幕才亮
    interp(scr, "CONSTANT")
    rnd = random.Random(5)

    def phone_pose(dx=0.0, roll=0.0):
        loc, rot, _ = (MP @ Matrix.Translation((dx, 0, 0)) @ Matrix.Rotation(roll, 4, "Y")).decompose()
        return dict(location=loc, rotation_euler=rot.to_euler())

    key(body, 1, **phone_pose())
    return                                              # 手机评论那段开场不要了，下面的代码留着备用
    for b in (-12, -11):                              # 嘀、嘀：踩在音乐头两下上
        f = fb(b)
        for j in range(6):
            key(body, f + j, **phone_pose(rnd.uniform(-0.05, 0.05), rnd.uniform(-0.1, 0.1)))
        key(body, f + 6, **phone_pose())

    side = mat_lit("ask_side", "#FFFFFF", 0.5, shade=0.66)
    f_out = fb(-3)
    spots = [(0.2, -0.2, 3.0), (2.9, -0.6, 2.55), (0.45, -1.2, 2.05), (3.2, -0.4, 1.65), (0.5, -1.8, 1.2), (2.9, -2.0, 0.85)]
    meshes = []
    for i, (beat, sp) in enumerate(zip(ASK_T, spots)):
        w, h = img_size(f"ask{i}.png", 480)
        me = chip(f"ask{i}", w, h, h * 0.36, mat_flat(f"ask{i}", TEX / f"ask{i}.png"), side)
        meshes.append((me, w, h))
        ob = bpy.data.objects.new(f"ask{i}", me)
        bpy.context.collection.objects.link(ob)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = h * 0.07, 3, "ANGLE"
        f = fb(beat)
        row = MP @ Matrix.Translation((0.0, -0.07, 0.55 - 0.21 * i))           # 屏幕上那一行评论的位置
        rloc, rrot, _ = row.decompose()
        P = PHONE + Vector(sp)
        e0 = (-0.3 + rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(-0.1, 0.1))   # 微微仰着，正对镜头
        e1 = (e0[0] * 0.3, e0[1] + rnd.uniform(-0.05, 0.05), e0[2] * 0.4)
        k = 0.82 / w                                                           # 缩到屏幕那一行那么宽
        key(ob, 1, scale=(0.001,) * 3, location=rloc, rotation_euler=rrot.to_euler())
        key(ob, f - 1, scale=(0.001,) * 3, location=rloc, rotation_euler=rrot.to_euler())
        key(ob, f, scale=(k, 0.03, k), location=rloc, rotation_euler=rrot.to_euler())       # 平面小卡，贴在屏幕上
        key(ob, f + 2, scale=(k * 1.1, 0.03, k * 1.1), location=rloc, rotation_euler=rrot.to_euler())
        key(ob, f + 6, scale=(1.14, 1.3, 1.14), location=P + Vector((0, -0.5, 0.1)), rotation_euler=e0)   # 鼓起来，冲向镜头
        key(ob, f + 9, scale=(1, 1, 1), location=P, rotation_euler=e0)
        key(ob, f_out, scale=(1, 1, 1), location=P + Vector((0, -0.25, 0.12)), rotation_euler=e1)       # 慢慢飘
        key(ob, f_out + 5, scale=(1.3, 1.3, 1.3), location=Vector((-0.8 + (P.x + 0.8) * 2.2, -9.5, 3.4 + (P.z - 2.0) * 1.5)), rotation_euler=e1)  # 擦着镜头飞走
        key(ob, f_out + 6, scale=(0.001,) * 3)

    # 一群小气泡：从手机里喷出来，朝四面八方、朝镜头飞过去
    for j in range(34):
        me, w, h = meshes[j % len(meshes)]
        ob = bpy.data.objects.new(f"swarm{j}", me)
        bpy.context.collection.objects.link(ob)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = h * 0.07, 2, "ANGLE"
        f = fb(-5.5) + round(j * (fb(-3) - fb(-5.5)) / 34)
        sc_ = rnd.uniform(0.22, 0.5)
        ang = rnd.uniform(0, 2 * math.pi)
        rad = rnd.uniform(1.2, 4.2)
        end = Vector((-0.8 + rad * math.cos(ang), -9.8, 3.4 + rad * 0.55 * math.sin(ang)))
        start = PHONE + Vector((0, 0, 0.2))
        e = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.6, 0.6))
        dur = rnd.randint(16, 26)
        key(ob, 1, scale=(0.001,) * 3, location=start, rotation_euler=(tilt, 0, 0))
        key(ob, f - 1, scale=(0.001,) * 3, location=start, rotation_euler=(tilt, 0, 0))
        key(ob, f, scale=(0.15, 0.03, 0.15), location=start, rotation_euler=(tilt, 0, 0))
        key(ob, f + 4, scale=(sc_,) * 3, location=start.lerp(end, 0.12), rotation_euler=e)
        key(ob, f + dur, scale=(sc_,) * 3, location=end, rotation_euler=tuple(v * 1.6 for v in e))
        key(ob, f + dur + 1, scale=(0.001,) * 3)
        interp(ob, "LINEAR")


# 「实际的」这段的拍子，按音乐排（音乐从头用，0.2 秒 + 每拍 0.5357 秒）：
#   前奏清脆鼓点（到第 16 秒）= 开头 + 「你以为的」；16–20 秒蓄力 = 成片在屏幕里得意地播；
#   20 秒全开 = REAL，开始和 AI 拉扯；全开段的一半（40）= 开始恼；38 秒上冲 = 晃；39.58 秒骤停 = 落地碎；
#   之后只剩零星鼓点：导出、成片、结尾句、手机又响，每个都踩在一下鼓上。
REAL, SHUT, POST = 20, 16, 10
CUT_IN, CUT_OUT = SHUT + 0.7, REAL - 0.1               # 黑屏里的两个暗切：进「实际的」标题、再从屏幕里退出来                          # POST：镜头到手机，点「发布」
LIKE_T = (11, 12)                                      # 点赞数一拍跳一次，只跳两次（0 → 328 → 100万+）；第 13 拍留给评论抽屉滑上来
#                                    # SHUT：出片后盖子合上；REAL：盖子再打开，现实开始
# 拉扯（看得见的来回）：我说一句、AI 改一下、每次都改过头；同一个东西被来回拽，越来越快
REAL2 = 16                                             # （旧时间线，用 fo）音乐全开：AI 发来第一版
TUG_AI = [16, 20, 24, 32, 36, 44, 45.5]              # 两拍一句，不赶：第一版 / 挪没了 / 挪回来 ‖咖啡‖ 放大 / 缩没了 ‖窗外‖ 又放大 / 换色
FT = mb(32)                                                # 拉扯结束，泡泡开始从电脑里出来
TUG_ME = [18, 22, 30, 34, 42, 45]
AI_T = [46, 47, 48]                                    # 中间时间过去了很多版，回来还是不行
ME_T = TUG_ME
HOT_T = [mb(32), mb(33), mb(34)]                               # 蹦出屏幕的三句
SAY_T = [mb(35 + i) for i in range(3)] + [mb(38 + 0.5 * i) for i in range(4)] + [mb(40 + 0.125 * i) for i in range(8)]   # 一拍一块 ×3 → 半拍一块 ×4 → 最后一拍一口气 8 块，然后晃、塌
WOB, FALL = 41, 42.3                                   # 41.3 拍开始扑，9 帧后砸到地上，正好是第 42 拍的鼓点
# 碎完以后（音乐只剩零星鼓点，下面每个数都是一下鼓）：鼠标点两下 → 「就这样吧，出片吧」→ 导出一格一格走
# → 音乐重新进来 = 成片 → 结尾句 → 屏幕撑满画面「关注一下」→ 光标点关注
CLICKS, OKT, EXPORT, DONE2, END, FOLLOW, TAP = (47, 48), 49, 52, 57, 57, 58, 58
OKT2 = 51                                           # 打完字回全景，回车“啪”发出去（CLICKS、OKT 现在是输入框里三段字出现的三下）
FIN_T = (57, 57, 57)                                   # 人像、两行字、关注按钮同一拍一起出来；下一拍“啪”点成已关注，再一拍就收。原注释：                            # 结尾卡：「这就是」「Vibe Motion」「点击关注」各踩一下鼓
BAR_T = (52, 53, 54, 55, 56)
LOOP = 200                                             # 旧结尾（手机再响）不用了，挪到片子之外
MOUSE = Vector((3.2, -0.5, 0))
CUP = Vector((2.75, 0.95, 0))
LAMP = Vector((-3.7, 1.9, 0))
WIN = Vector((-4.7, 2.7, 0))
TY = 45                                             # 镜头落到输入框上（39.62 秒那下大鼓），之后音乐停，只剩打字声
# 一拍一条、一个节奏一个点（片子里的拍子）：16–18 一轮半 ‖咖啡 20–22‖ 23–25 三条 ‖窗外 27–28‖ 30–31 两拍 → 32 起爆发。第三项 = 用第几张贴图
CHAT = [(16, "a", 0), (mb(17), "m", 0), (mb(18), "a", 1), (mb(23), "m", 3), (mb(24), "a", 4), (mb(25), "m", 5), (mb(30), "a", 8), (mb(31), "m", 8)]
CHAT_VER = [1, 2, 3, 4, 5, 9, 10, 11, 12, 16, 16, 16]


def type_frames():
    """输入框里 12 个字各自出现的帧：四帧一个字，逗号后面顿一下"""
    f, out = fo8(TY) + 5, []
    for ch in "算了，就这么地吧，出片吧":
        out.append(f)
        f += 9 if ch == "，" else 4
    return out


GLUE = 1.2                                             # 玻璃片之间粘多牢：越小越容易碎
RELEASE, IMPACT = 4, 9                              # 塌：扑 4 帧后交给物理；大约第 9 帧砸到地上


def rigid(ob, kind, shape="BOX"):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.rigidbody.object_add(type=kind)
    rb = ob.rigid_body
    rb.collision_shape, rb.friction, rb.restitution = shape, 0.7, 0.25
    rb.use_margin, rb.collision_margin = True, 0.002
    return rb


def seg2(S, floor, base, enter):
    """「实际的」：她的话一拍一块从屏幕里顶出来（平的 → 有厚度），压在屏幕前越堆越多；
    钟挂在屏幕角上往下淌；堆到晃，停一拍，哗地塌下来碎一地。"""
    sc = bpy.context.scene
    Y = -0.032
    f16, fW, fF, fE, fX = fo8(REAL2), fo8(WOB), fo8(FALL), fo8(END), fo8(EXPORT)
    MS = Matrix.Translation((0, 1.1, 0.215)) @ Matrix.Rotation(TILT, 4, "X")   # 屏幕打开后的位置

    # 屏幕里（v9）：整块屏幕就是和 AI 的聊天，对话是主角。AI 的每一版是聊天里的一张示意图（不放真人画面），
    # 她一句、AI 一句，一拍一条，新消息从底下顶上来，旧的往上滚出去。
    def show(ob, t0, t1):
        key(ob, 1, scale=(0.001,) * 3)
        key(ob, t0, scale=(1, 1, 1))
        key(ob, t1, scale=(0.001,) * 3)
        interp(ob, "CONSTANT")

    def vis2(ob, f_in, f_out=None):
        for f, hid in ((1, True), (f_in, False)) + (((f_out, True),) if f_out else ()):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)
        return ob

    def px(x, y):                                       # 屏幕贴图上的像素 → 屏幕上的位置
        return (x - 616) * 0.0025, 1.05 + (396 - y) * 0.0025

    fT, fO2, fBar, TYF = fo8(FT), fo8(OKT2), fb(REAL + 2) + 2, type_frames()
    vis2(plane("chatbg", 3.08, 1.98, (0, Y - 0.002, 1.05), mat_flat("chatbg", TEX / "screen.png"), S), f16, fX)
    vis2(plane("chathead", 3.08, 0.21, (0, Y - 0.012, 1.935), mat_flat("chathead", TEX / "chat_head.png"), S), f16, fX)
    bar_f = [fBar] + TYF + [fO2]                        # 底下的输入条：空的 → 一个字一个字打出来 → 发出去又空了
    for k in range(len(TYF) + 1):
        vis2(plane(f"bar{k}", 2.9, 0.22, (0, Y - 0.012, 0.21), mat_flat(f"bar{k}", TEX / f"bar{k}.png"), S), bar_f[k], bar_f[k + 1])
    vis2(plane("bar_e", 2.9, 0.22, (0, Y - 0.012, 0.21), mat_flat("bar_e", TEX / "bar0.png"), S), fO2, fX)

    BOT, GAP, TOP = 0.38, 0.06, 1.86
    live = []

    def say(f, side, tex):
        w, h = img_size(tex, 640)
        x, z = (-1.40 if side == "l" else 1.40), BOT + h / 2
        nm = f"{tex[:-4]}_{f}"
        ob = vis2(plane(nm, w, h, (x, Y - 0.006, z), mat_flat(nm, TEX / tex), S, anchor=side), f, fX)
        key(ob, f, scale=(0.5,) * 3, location=(x, Y - 0.006, z))
        key(ob, f + 2, scale=(1.1,) * 3)
        key(ob, f + 4, scale=(1, 1, 1))
        for m in live[:]:                               # 之前的消息整体往上让位；顶出聊天区的就收走
            nz = m[2] + h + GAP
            key(m[0], f - 1, location=(m[1], Y - 0.006, m[2]))
            key(m[0], f + 3, location=(m[1], Y - 0.006, nz))
            m[2] = nz
            if nz + m[3] / 2 > TOP:
                m[0].hide_render = True
                m[0].keyframe_insert("hide_render", frame=f + 1)
                live.remove(m)
        live.append([ob, x, z, h])

    ver = []
    for b, who, ti in CHAT:
        if who == "a":
            say(fo8(b), "l", f"ca{ti}.png")
            ver.append((fo8(b), CHAT_VER[ti]))
        else:
            say(fo8(b), "r", f"cm{ti}.png")
    t, k = HOT_T[0] + 0.5, 0
    while t < FALL - 0.4:                               # 她开骂以后，AI 只会来回这三句，版本号一路往上跳
        say(fo8(t), "l", f"caf{k % 3}.png")
        ver.append((fo8(t), min(40, 17 + k)))
        k += 1
        t += 1 if t < mb(38) else 0.5
    say(fO2, "r", "me_ok.png")
    ver.append((fX, 0))
    for (f0, n), (f1, _) in zip(ver, ver[1:]):
        w, h = img_size(f"ver{n}.png", 440)
        v = vis2(plane(f"ver{n}_{f0}", w, h, (px(1080, 42)[0], Y - 0.014, px(1080, 42)[1]), mat_flat(f"ver{n}_{f0}", TEX / f"ver{n}.png"), S), f0, f1)
        key(v, f0, scale=(1.5,) * 3)
        key(v, f0 + 3, scale=(1, 1, 1))
    hot_side = mat_gloss("hot_side", color="#E0A800")
    front_pts = [(0.0, -1.0, 1.5), (-0.3, -1.1, 1.45), (0.25, -1.3, 1.55)]
    stick = [(-0.3, 1.5, -0.12), (0.75, 1.12, 0.1)]   # 拍回屏幕上的位置和歪的角度
    for k, b in enumerate(HOT_T):
        w, h = img_size(f"hot{k}.png", 540)
        me = chip(f"hot{k}", w, h, h * 0.36, mat_gloss(f"hot{k}", TEX / f"hot{k}.png"), hot_side)
        ob = bpy.data.objects.new(f"hot{k}", me)
        bpy.context.collection.objects.link(ob)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = h * 0.07, 3, "ANGLE"
        f = fo8(b) - 5                                  # 提前 5 帧冒头：蹦到眼前最大的那一帧正好在鼓点上
        k0 = 1.0 / w                                    # 聊天栏里那么宽
        l0, r0, _ = (MS @ Matrix.Translation((0.9, Y - 0.01, 0.56))).decompose()
        key(ob, 1, scale=(0.001,) * 3, location=l0, rotation_euler=r0.to_euler())
        key(ob, f - 1, scale=(0.001,) * 3, location=l0, rotation_euler=r0.to_euler())
        key(ob, f, scale=(k0, 0.03, k0), location=l0, rotation_euler=r0.to_euler())             # 屏幕里，平的
        key(ob, f + 2, scale=(k0 * 1.08, 0.03, k0 * 1.08), location=l0, rotation_euler=r0.to_euler())
        key(ob, f + 5, scale=(1.2, 1.3, 1.2), location=Vector(front_pts[k]) + Vector((0, -0.3, 0)), rotation_euler=(0.05, 0.04 * (k - 1), 0.03 * (1 - k)))
        key(ob, f + 8, scale=(1, 1, 1), location=front_pts[k], rotation_euler=(0.03, 0.03 * (k - 1), 0.02 * (1 - k)))
        if k < 2:
            back = fo8(b + 0.75) if k == 0 else f + 9
            sx, sz, ang = stick[k]
            l1, r1, _ = (MS @ Matrix.Translation((sx, Y - 0.02, sz)) @ Matrix.Rotation(ang, 4, "Y")).decompose()
            key(ob, back - 3, scale=(1, 1, 1), location=front_pts[k])
            key(ob, back, scale=(0.8, 0.1, 0.8), location=l1, rotation_euler=r1.to_euler())   # 拍回屏幕，像贴纸
            key(ob, fX - 1, scale=(0.8, 0.1, 0.8))
            key(ob, fX, scale=(0.001,) * 3)
        else:
            key(ob, fF - 1, scale=(1, 1, 1), location=Vector(front_pts[k]) + Vector((0, -0.2, 0.05)))
            key(ob, fF + 5, scale=(1.5, 1.5, 1.5), location=(0.6, -7.5, 1.2), rotation_euler=(0.4, 0.2, 0.3))   # 塌的时候擦着镜头飞出去
            key(ob, fF + 6, scale=(0.001,) * 3)
    for b in [b for b, who, _ in CHAT if who == "m"] + HOT_T + SAY_T[:4]:          # 她每发一句，回车键自己按一下
        f = fo8(b)
        key(enter, f - 1, location=(1.2, 0.155, 0.155))
        key(enter, f, location=(1.2, 0.155, 0.115))
        key(enter, f + 3, location=(1.2, 0.155, 0.155))

    # 结尾卡：她的抠像从屏幕底下冒出来 →「这就是」→「Vibe Motion」→「点击关注」→ 光标卡点点一下 → 已关注
    fD, ft = fo8(DONE2), fo8(TAP)
    vis2(plane("fin_bg", 3.08, 1.98, (0, Y - 0.012, 1.05), mat_flat("fin_bg", color=DARK), S), fD)
    w, h = img_size("person.png", 400)                  # 结尾人物：她的真人抠像做成贴纸（白描边 + 错开的黄色影子）
    k_ = 1.5 / h
    PZ = 0.06 + 1.5 / 2
    ph = vis2(plane("fin_photo", w * k_, h * k_, (-0.42, Y - 0.02, PZ), mat_flat("fin_photo", TEX / "person.png"), S), fD)
    key(ph, fD, location=(-0.42, Y - 0.02, PZ - 0.25), scale=(1.12, 1, 1.12))   # 和右边的字同一帧弹出来
    key(ph, fD + 3, location=(-0.42, Y - 0.02, PZ + 0.03), scale=(0.98, 1, 0.98))
    key(ph, fD + 5, location=(-0.42, Y - 0.02, PZ), scale=(1, 1, 1))
    key(ph, ft, scale=(1, 1, 1))
    key(ph, ft + 3, scale=(1.05, 1, 1.07))               # 点了关注，她也跟着弹一下
    key(ph, ft + 7, scale=(1, 1, 1))
    BTN = (0.85, 0.74)
    for nm, tex, ppm, (x, z), b0 in (("fin_a", "fin_a.png", 480, (0.85, 1.4), FIN_T[0]), ("fin_b", "fin_b.png", 950, (0.85, 1.09), FIN_T[1]),
                                     ("fin_btn0", "fin_btn0.png", 520, BTN, FIN_T[2])):
        w, h = img_size(tex, ppm)
        ob = vis2(plane(nm, w, h, (x, Y - 0.02, z), mat_flat(nm, TEX / tex), S), fo8(b0), ft if nm == "fin_btn0" else None)
        key(ob, fo8(b0), scale=(1.4,) * 3)
        key(ob, fo8(b0) + 3, scale=(0.95,) * 3)
        key(ob, fo8(b0) + 5, scale=(1, 1, 1))
    w, h = img_size("fin_btn1.png", 520)
    b1 = vis2(plane("fin_btn1", w, h, (BTN[0], Y - 0.02, BTN[1]), mat_flat("fin_btn1", TEX / "fin_btn1.png"), S), ft)
    key(b1, ft, scale=(0.85,) * 3)
    key(b1, ft + 3, scale=(1.08,) * 3)
    key(b1, ft + 6, scale=(1, 1, 1))
    for j, (d0, big) in enumerate(((0, 1.8), (2, 2.8))):
        rg = vis2(plane(f"fin_ring{j}", 0.5, 0.5, (BTN[0] + 0.25, Y - 0.03, BTN[1] - 0.02), mat_flat("fin_ring", TEX / "ring.png"), S), ft + d0, ft + d0 + 7)
        key(rg, ft + d0, scale=(0.15,) * 3)
        key(rg, ft + d0 + 7, scale=(big,) * 3)
        interp(rg, "LINEAR")
    f0c = fo8(FIN_T[2])
    cur = vis2(plane("cursor", 0.2, 0.275, (1.3, Y - 0.034, 0.25), mat_flat("cursor", TEX / "cursor.png"), S), f0c)
    key(cur, f0c, location=(1.3, Y - 0.034, 0.25), scale=(1, 1, 1))
    key(cur, f0c + 2, location=(1.3, Y - 0.034, 0.25))
    key(cur, ft - 5, location=(BTN[0] + 0.35, Y - 0.034, BTN[1] - 0.16), scale=(1, 1, 1))
    key(cur, ft - 1, scale=(1.12,) * 3)
    key(cur, ft, scale=(0.72,) * 3)
    key(cur, ft + 3, scale=(1, 1, 1))
    fc = fo8(TAP + 1)                                   # 点完关注的下一拍，盖子“啪”合上（和开头盖子弹开呼应）
    key(S, fc - 4, rotation_euler=(TILT, 0, 0))
    key(S, fc, rotation_euler=(math.radians(90), 0, 0))
    key(S, fc + 2, rotation_euler=(math.radians(85), 0, 0))
    key(S, fc + 4, rotation_euler=(math.radians(90), 0, 0))
    # 塌完之后：导出进度条慢慢走（卡在 99% 一下），然后成片在屏幕里播
    ex = plane("export", 3.08, 1.98, (0, Y - 0.004, 1.05), mat_flat("export", TEX / "export.png"), S)
    show(ex, fX, fo8(DONE2))
    exb = plane("exbar", 2.25, 0.11, (-1.125, Y - 0.008, 0.91), mat_flat("exbar", color=ACCENT), S, anchor="l")
    key(exb, 1, scale=(0.001, 1, 1))
    key(exb, fX, scale=(0.001, 1, 1))
    for k, b in enumerate(BAR_T):                       # 跟着鼓点一格一格走，最后卡在 99%
        key(exb, fo8(b) - 1, scale=(max(0.001, 0.2 * k), 1, 1))
        key(exb, fo8(b) + 1, scale=(min(0.99, 0.2 * (k + 1)), 1, 1))
    key(exb, fo8(DONE2) - 1, scale=(1, 1, 1))
    key(exb, fo8(DONE2), scale=(0.001, 0.001, 0.001))
    interp(exb, "LINEAR")

    # 钟：挂在屏幕左上角，指针越转越快，钟面往下淌
    R = 0.42
    me = bpy.data.meshes.new("clock")
    bm = bmesh.new()
    rings, segs = 14, 48
    c = bm.verts.new((0, 0, 0))
    grid = [[bm.verts.new((R * (i + 1) / rings * math.sin(2 * math.pi * j / segs), 0,
                           R * (i + 1) / rings * math.cos(2 * math.pi * j / segs))) for j in range(segs)]
            for i in range(rings)]
    for j in range(segs):
        bm.faces.new((c, grid[0][(j + 1) % segs], grid[0][j]))
        for i in range(rings - 1):
            bm.faces.new((grid[i][j], grid[i][(j + 1) % segs], grid[i + 1][(j + 1) % segs], grid[i + 1][j]))
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x / (2 * R) + 0.5, lp.vert.co.z / (2 * R) + 0.5)
    bm.to_mesh(me)
    bm.free()
    clock = bpy.data.objects.new("clock", me)
    clock.parent = S
    clock.location = (-1.2, Y - 0.03, 1.93)
    bpy.context.collection.objects.link(clock)
    me.materials.append(mat_flat("clock", TEX / "clock.png"))
    clock.shape_key_add(name="Basis")
    melt = clock.shape_key_add(name="melt")
    for i, v in enumerate(me.vertices):
        x, z = v.co.x, v.co.z
        t = max(0.0, (0.12 * R - z) / (1.12 * R))
        melt.data[i].co = (x * (1 - 0.3 * t) + 0.12 * t * math.sin(z * 9), 0,
                           z - 1.5 * t ** 1.7 * (0.55 + 0.45 * math.cos(x / R * 3.4 + 0.7)))
    melt.value = 0
    melt.keyframe_insert("value", frame=fo8(mb(25)))
    melt.value = 1
    melt.keyframe_insert("value", frame=fW)
    melt.keyframe_insert("value", frame=fX + 3)      # 融下来就一直是融的：时间已经流走了
    pop(clock, f16)
    ink = mat_flat("hand", color=INK)
    for name, ln, wd, turns in (("hh", 0.2, 0.05, 2.5), ("mh", 0.32, 0.03, 14)):
        hnd = plane(name, wd, ln, (0, -0.012, 0), ink, clock)
        for v in hnd.data.vertices:                    # 原点放到指针根部
            v.co.z += ln / 2 - 0.03
        key(hnd, f16, rotation_euler=(0, 0, 0))
        key(hnd, fo8(mb(25)), rotation_euler=(0, turns * 0.8, 0))
        key(hnd, fW, rotation_euler=(0, turns * 2 * math.pi, 0))
        key(hnd, fF, rotation_euler=(0, turns * 2 * math.pi, 0))

    # 她的话：每块切成小片，平时一起动，塌的时候各掉各的
    bpy.ops.rigidbody.world_add()
    sc.gravity = (0, 0, -GRAVITY)
    rw = sc.rigidbody_world
    rw.substeps_per_frame, rw.solver_iterations = 12, 20
    rw.point_cache.frame_start, rw.point_cache.frame_end = 1, N
    rigid(floor, "PASSIVE")
    rigid(base, "PASSIVE")
    rigid(S, "PASSIVE", "CONVEX_HULL").kinematic = True
    side = mat_gloss("say_side", color="#E0A800")
    rnd = random.Random(7)
    TH = 0.05
    n_say = len(SAY_T)
    for i, beat in enumerate(SAY_T):
        w, h = img_size(f"say{i}.png", 300)
        front = mat_gloss(f"say{i}", TEX / f"say{i}.png")
        px = rnd.uniform(-1, 1) * max(0.3, 2.0 - w / 2)
        pz = (0.3, 0.68, 1.06, 1.44)[(i * 3 + 1) % 4] + rnd.uniform(-0.1, 0.1)
        big = 1.0 if i < n_say - 8 else 1.0 + 0.04 * (i - n_say + 9)       # 越到后面越大，塞满画面
        py = -0.12 - 0.066 * i * 20 / n_say
        ry = rnd.uniform(-0.16, 0.16)
        nx, nz = max(2, round(w / 0.3)), 2
        f0 = fo8(beat) - 2                              # 提前 2 帧冒头：顶到最大的那一帧正好在鼓点上
        amp = (i + 1) / n_say

        def pose(pos, scl, tilt=0.0):
            return MS @ Matrix.Translation(pos) @ Matrix.Rotation(ry + tilt, 4, "Y") @ Matrix.Diagonal((*scl, 1))

        # 出场前整块原样藏在地下很深的地方（不能缩小：碎片之间的胶是按第 1 帧的相对位置算的）
        keys = [(1, pose((px, py, pz - 60), (1, 1, 1))),
                (f0 - 1, pose((px, py, pz - 60), (1, 1, 1))),
                (f0, pose((px, Y - 0.01, pz), (0.3, 0.05, 0.3))),             # 还贴在屏幕上，平的
                (f0 + 2, pose((px, py - 0.45, pz), (1.3 * big, 1, 1.3 * big))),  # 冲着镜头顶出来
                (f0 + 5, pose((px, py, pz), (big, 1, big))),
                (max(fW, f0 + 6), pose((px, py, pz), (big, 1, big)))]
        k = 0
        for f in range(fW + 3, fF - 3, 3):                                   # 越晃越厉害
            k += 1
            sway = min(0.05 + 0.03 * k, 0.32) * amp * (1 if k % 2 else -1)
            keys.append((f, pose((px + sway, py, pz), (big, 1, big), sway * 0.6)))
        keys.append((fF - 1, pose((px, py, pz), (big, 1, big))))
        for j in range(1, RELEASE + 1):                                      # 整堆朝镜头扑过去，再交给物理
            dd = (j / RELEASE) ** 2
            keys.append((fF - 1 + j, pose((px, py - (0.7 + 0.9 * amp) * dd, pz - 0.3 * dd), (big, 1, big))))
        pcs = []
        polys = shatter(w, h, rnd)
        tail = [(w / 2 - 0.76 * h, -h / 2), (w / 2 - 0.36 * h, -h * 0.8), (w / 2 - 0.36 * h, -h / 2)]   # 右下角的小尾巴，粘在离它最近的那片上
        near = min(range(len(polys)), key=lambda q: min((x - tail[0][0] - 0.2 * h) ** 2 + (z + h / 2) ** 2 for x, z in polys[q]))
        polys.append(tail)
        for j, poly in enumerate(polys):
            cx, cz = sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly)
            me = bpy.data.meshes.new(f"say{i}_{j}")
            bm = bmesh.new()
            face = bm.faces.new([bm.verts.new((x - cx, TH / 2, z - cz)) for x, z in poly])
            bm.normal_update()
            if face.normal.y > 0:
                face.normal_flip()
            uv = bm.loops.layers.uv.new()
            for lp in face.loops:
                lp[uv].uv = ((lp.vert.co.x + cx) / w + 0.5, (lp.vert.co.z + cz) / h + 0.5)
            ext = bmesh.ops.extrude_face_region(bm, geom=[face])
            bmesh.ops.translate(bm, verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, -TH, 0))
            bm.normal_update()
            for fc in bm.faces:
                fc.material_index = 1 if fc.normal.y < -0.9 else 0
            bm.to_mesh(me)
            bm.free()
            me.materials.append(side)
            me.materials.append(front)
            pc = bpy.data.objects.new(me.name, me)
            bpy.context.collection.objects.link(pc)
            off = Matrix.Translation((cx, 0, cz))
            for f, M in keys:
                loc, rot, scl = (M @ off).decompose()
                key(pc, f, location=loc, rotation_euler=rot.to_euler(), scale=scl)
            rb = rigid(pc, "ACTIVE", "CONVEX_HULL")
            rb.mass = 0.1
            rb.kinematic = True
            rb.keyframe_insert("kinematic", frame=1)
            rb.keyframe_insert("kinematic", frame=fF - 1 + RELEASE)
            rb.kinematic = False
            rb.keyframe_insert("kinematic", frame=fF + RELEASE)
            fh = fo8(TY) - 6                      # 镜头甩去输入框的半路上把碎片收走，结尾不留乱蹦的碎片
            pc.hide_render = False
            pc.keyframe_insert("hide_render", frame=fh - 1)
            pc.hide_render = True
            pc.keyframe_insert("hide_render", frame=fh)
            pcs.append((pc, poly, (cx, cz)))
        for a in range(len(pcs)):                        # 相邻的碎片粘在一起，撞得够狠才裂开
            for b in range(a + 1, len(pcs)):
                shared = sum(1 for q in pcs[a][1] if any(abs(q[0] - r[0]) + abs(q[1] - r[1]) < 1e-4 for r in pcs[b][1]))
                if shared < 2 and not (b == len(pcs) - 1 and a == near):
                    continue
                e = bpy.data.objects.new("glue", None)
                bpy.context.collection.objects.link(e)
                for o in bpy.context.selected_objects:
                    o.select_set(False)
                e.select_set(True)
                bpy.context.view_layer.objects.active = e
                bpy.ops.rigidbody.constraint_add(type="FIXED")
                con = e.rigid_body_constraint
                con.object1, con.object2 = pcs[a][0], pcs[b][0]
                con.use_breaking, con.breaking_threshold, con.disable_collisions = True, GLUE, True


def desk_story():
    """桌上的物件：咖啡杯（喝一口、续一杯、最后被砸倒）、台灯（天黑了自己亮）、手机锁屏（时间在跳、外卖没人理、最后又来一条评论）。"""
    white = mat_lit("cup", ACCENT, 0.5, shade=0.72)
    dark = mat_lit("pot", "#1A1A1A", 0.5)
    pot_m = mat_lit("pot_body", "#F4F1EA", 0.5, shade=0.72)
    coffee_m = mat_flat("coffee", color="#3B2414")

    def cyl(name, r, d, loc, material, r2=None, parent=None):
        if r2 is None:
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=40)
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=d, location=loc, vertices=40)
        ob = bpy.context.active_object
        ob.name = name
        for poly in ob.data.polygons:
            poly.use_smooth = len(poly.vertices) == 4
        ob.data.materials.append(material)
        if parent:
            ob.parent = parent
        return ob

    def mug(name, pos, level):
        root = bpy.data.objects.new(name, None)
        root.location = pos
        bpy.context.collection.objects.link(root)
        body = cyl(name + "_body", 0.34, 0.62, (0, 0, 0.31), white, parent=root)
        cut = cyl(name + "_cut", 0.29, 0.7, (0, 0, 0.07 + 0.35), white, parent=root)   # 把杯子掏空：喝完能看见内壁和杯底
        cut.hide_render = True
        cut.display_type = "WIRE"
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.05, location=(0.36, 0, 0.32), rotation=(math.pi / 2, 0, 0))
        hd = bpy.context.active_object
        hd.data.materials.append(white)
        hd.parent = root
        for o in (body, hd):                            # 把手伸进杯子里的那半圈也一起掏掉
            bo = o.modifiers.new("hollow", "BOOLEAN")
            bo.operation, bo.object = "DIFFERENCE", cut
        cyl(name + "_in", 0.288, 0.004, (0, 0, 0.074), mat_flat(name + "_in", color="#8A6A00"), parent=root)   # 杯底（在杯子里面，暗一点）
        liq = cyl(name + "_liq", 0.288, 0.004, (0, 0, 0.618 if level > 0.5 else 0.085), coffee_m, parent=root)   # 咖啡面：高度就是还剩多少
        liq.scale = (1, 1, 1) if level > 0.5 else (0.001, 0.001, 1)
        return root, liq

    # 咖啡杯：18.5 自己抬起来歪一下（喝一口），水位降；27 起咖啡壶倒第二杯；塌的时候被砸倒
    cup, liq = mug("cup", CUP, 1.0)
    FULL, HALF, LOW = 1.0, 0.6, 0.001      # 看得见的咖啡面越来越小 = 越喝越少
    # 咖啡两拍（俯拍）：第一拍——拍子前抬起来歪着喝，正拍“咔”地砸回桌面，一口下去只剩杯底一小圈；
    #                   第二拍——一股咖啡从上面倒进来，正拍上倒满、溢出来溅几滴
    f0, f1, f2 = fo8(mb(20)), fo8(mb(21)), fo8(mb(22))             # 三下：喝一口剩一半 / 再喝一口喝空 / 倒满溢出（第一下就是镜头落到杯子上的那一拍）
    # 杯子不抬起来，每一拍只在原地轻轻顿一下；动的主要是咖啡：顿一下降一半 → 再顿一下见底 → 第三拍倒满
    key(cup, 1, scale=(1, 1, 1))
    for f in (f0, f1, f2):
        key(cup, f - 1, scale=(1, 1, 1))
        key(cup, f, scale=(1.08, 1.08, 0.9))
        key(cup, f + 2, scale=(0.98, 0.98, 1.03))
        key(cup, f + 4, scale=(1, 1, 1))
    TOP, MID, BOT = 0.618, 0.36, 0.085                    # 咖啡面的高度：满 / 一半 / 空（空的时候整片缩没，只看得见杯子内壁）
    for f, z, k in ((1, TOP, 1), (f0 - 2, TOP, 1), (f0, MID, 1), (f1 - 2, MID, 1), (f1, BOT, 1), (f1 + 1, BOT, 0.001), (f2 - 6, BOT, 0.001), (f2 - 5, BOT, 1),
                    (f2 - 1, TOP, 1), (f2, 0.635, 1.22), (f2 + 3, TOP, 1)):
        key(liq, f, location=(0, 0, z), scale=(k, k, 1))
    SL = 2.6
    pour = cyl("pour", 0.055, SL, tuple(CUP + Vector((0, 0, 0.6 + SL / 2))), coffee_m)
    key(pour, f2 - 9, location=CUP + Vector((0, 0, 0.6 + SL / 2 + 3.2)))
    key(pour, f2 - 5, location=CUP + Vector((0, 0, 0.6 + SL / 2)))
    key(pour, f2, location=CUP + Vector((0, 0, 0.6 + SL / 2)))
    key(pour, f2 + 3, location=CUP + Vector((0, 0, 0.5 - SL)))        # 倒完：这股咖啡整条落进杯子里
    interp(pour, "LINEAR")
    for f, hid in ((1, True), (f2 - 9, False), (f2 + 3, True)):
        pour.hide_render = hid
        pour.keyframe_insert("hide_render", frame=f)
    dr = random.Random(5)
    for j in range(7):                                  # 溢出来的几滴：正拍从杯口往外溅，落到桌上就没了
        a = j * 2 * math.pi / 7 + dr.uniform(-0.3, 0.3)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=dr.uniform(0.035, 0.06), location=CUP, segments=12, ring_count=8)
        d = bpy.context.active_object
        d.name = f"drop{j}"
        d.data.materials.append(coffee_m)
        r = dr.uniform(0.55, 0.85)
        key(d, f2, location=CUP + Vector((0.3 * math.cos(a), 0.3 * math.sin(a), 0.64)), scale=(1, 1, 1))
        key(d, f2 + 3, location=CUP + Vector((r * 0.75 * math.cos(a), r * 0.75 * math.sin(a), 0.95)))
        key(d, f2 + 7, location=CUP + Vector((r * math.cos(a), r * math.sin(a), 0.03)), scale=(1, 1, 1))
        key(d, f2 + 9, scale=(0.001,) * 3)
        for f, hid in ((1, True), (f2, False), (f2 + 9, True)):
            d.hide_render = hid
            d.keyframe_insert("hide_render", frame=f)
    interp(liq, "LINEAR")
    fI = fo8(FALL) + IMPACT
    key(cup, fI - 1, location=CUP, rotation_euler=(0, 0, 0))
    key(cup, fI + 4, location=CUP + Vector((0.5, 0.1, 0.34)), rotation_euler=(0, 1.57, 0.4))
    key(liq, fI - 1, scale=(1, 1, 1))
    key(liq, fI, scale=(0.001,) * 3)
    # 第二个杯子：续杯的时候旁边已经摞着一个空的
    cup2, liq2 = mug("cup2", CUP + Vector((0.95, 0.45, 0)), 0.001)
    key(cup2, 1, scale=(0.001,) * 3)
    key(cup2, fo8(LOOP), scale=(1, 1, 1))
    interp(cup2, "CONSTANT")
    # 咖啡壶：从上面进来，歪着倒，倒完走
    pot = bpy.data.objects.new("pot", None)
    bpy.context.collection.objects.link(pot)
    cyl("pot_body", 0.34, 0.8, (0, 0, 0.4), pot_m, r2=0.26, parent=pot)
    cyl("pot_lid", 0.27, 0.08, (0, 0, 0.84), mat_lit("pot_lid", ACCENT, 0.5), parent=pot)
    sp = box("pot_spout", (0.14, 0.34, 0.12), (0, -0.4, 0.66), pot_m, 0.03)
    sp.parent = pot
    up, pour = CUP + Vector((0, 0.75, 30.0)), CUP + Vector((0, 0.72, 1.15))
    key(pot, 1, location=up, rotation_euler=(0, 0, 0))
    key(pot, fo8(LOOP + 37), location=up, rotation_euler=(0, 0, 0))
    key(pot, fo8(LOOP + 37.5) - 2, location=pour, rotation_euler=(0, 0, 0))
    key(pot, fo8(LOOP + 37.5) + 2, location=pour, rotation_euler=(0.9, 0, 0))
    key(pot, fo8(LOOP + 38.5), location=pour, rotation_euler=(0.9, 0, 0))
    key(pot, fo8(LOOP + 38.75), location=pour, rotation_euler=(0, 0, 0))
    key(pot, fo8(LOOP + 39), location=up, rotation_euler=(0, 0, 0))
    stream = cyl("stream", 0.045, 1.0, tuple(CUP + Vector((0, -0.05, 0.75))), coffee_m)
    for f, sz in ((1, 0.001), (fo8(LOOP + 37.5) + 1, 0.001), (fo8(LOOP + 37.5) + 3, 1.0), (fo8(LOOP + 38.5), 1.0), (fo8(LOOP + 38.5) + 2, 0.001)):
        key(stream, f, scale=(1 if sz > 0.01 else 0.001, 1 if sz > 0.01 else 0.001, sz))

    # 鼠标：碎完以后自己“滴、滴”点两下
    box("mouse_rim", (0.58, 0.88, 0.05), tuple(MOUSE + Vector((0, 0, 0.025))), dark, 0.02)
    mouse_b = box("mouse", (0.5, 0.8, 0.2), tuple(MOUSE + Vector((0, 0, 0.14))), pot_m, 0.09)
    rigid(mouse_b, "PASSIVE")
    box("mouse_wheel", (0.05, 0.16, 0.06), tuple(MOUSE + Vector((0, 0.2, 0.235))), dark, 0.02)
    btn = box("mouse_btn", (0.2, 0.36, 0.06), tuple(MOUSE + Vector((-0.135, 0.2, 0.232))), mat_lit("mouse_btn", ACCENT, 0.5), 0.025)
    for b in CLICKS:
        f, z = fo8(b), btn.location.z
        key(btn, f - 1, location=(btn.location.x, btn.location.y, z))
        key(btn, f, location=(btn.location.x, btn.location.y, z - 0.04))
        key(btn, f + 3, location=(btn.location.x, btn.location.y, z))

    # 台灯：26.5 “啪”地亮，桌上多一圈光
    cyl("lamp_base", 0.42, 0.07, tuple(LAMP + Vector((0, 0, 0.035))), dark)
    arm = box("lamp_arm", (0.07, 0.07, 1.9), tuple(LAMP + Vector((0.25, -0.1, 0.95))), dark)
    arm.rotation_euler = (0.1, 0.28, 0)
    head = cyl("lamp_head", 0.5, 0.5, tuple(LAMP + Vector((0.85, -0.45, 1.75))), mat_lit("lamp_head", ACCENT, 0.5), r2=0.14)
    head.rotation_euler = (0.35, 0.5, 0)
    pool = cyl("lamp_pool", 1.5, 0.004, tuple(LAMP + Vector((1.35, -0.9, 0.004))), mat_flat("lamp_pool", color="#7A6420"))
    glow = cyl("lamp_glow", 0.46, 0.01, tuple(LAMP + Vector((0.97, -0.56, 1.52))), mat_flat("lamp_glow", color="#FFF3C4"))
    glow.rotation_euler = (0.35, 0.5, 0)
    for ob in (pool, glow):
        key(ob, 1, scale=(0.001,) * 3)
        key(ob, fo8(LOOP), scale=(1, 1, 1))
        interp(ob, "CONSTANT")

    for o in bpy.data.objects:                          # 台灯、咖啡壶：现实段不用了（前半段的画面不动）
        if o.name.startswith(("lamp", "pot", "stream")):
            for f, hid in ((1, False), (fb(REAL), True)):
                o.hide_render = hid
                o.keyframe_insert("hide_render", frame=f)

    # 窗户：立在电脑左后方。两拍：太阳落到山后（天变橙）→ 月亮升起来（天黑）
    win = bpy.data.objects.new("win", None)
    bpy.context.collection.objects.link(win)
    win.location, win.rotation_euler = WIN, (0, 0, -0.3)
    fr_m = mat_lit("win_frame", "#F4F1EA", 0.5, shade=0.72)
    parts = [box("win_l", (0.14, 0.16, 2.2), (-1.07, 0, 1.6), fr_m, 0.02), box("win_r", (0.14, 0.16, 2.2), (1.07, 0, 1.6), fr_m, 0.02),
             box("win_t", (2.28, 0.16, 0.14), (0, 0, 2.63), fr_m, 0.02), box("win_b", (2.28, 0.16, 0.14), (0, 0, 0.57), fr_m, 0.02),
             box("win_sill", (2.6, 0.34, 0.08), (0, -0.08, 0.48), fr_m, 0.02),
             box("win_v", (0.07, 0.1, 2.0), (0, 0, 1.6), fr_m), box("win_h", (2.0, 0.1, 0.07), (0, 0, 1.6), fr_m)]
    for nm, col, b0, b1 in (("sky_day", "#A9D8F5", None, mb(27)), ("sky_dusk", "#F29A4A", mb(27), mb(28)), ("sky_night", "#141A2E", mb(28), None)):
        sk = plane(nm, 2.0, 2.0, (0, 0.06, 1.6), mat_flat(nm, color=col), None)
        for f, hid in ((1, True), (fb(REAL) if b0 is None else fo8(b0), False)) + (((fo8(b1), True),) if b1 else ()):
            sk.hide_render = hid
            sk.keyframe_insert("hide_render", frame=f)
        sk.parent = win
    sun = plane("sun", 0.6, 0.6, (0.45, 0.045, 2.1), mat_flat("sun", TEX / "sun.png"), None)
    moon = plane("moon", 0.6, 0.6, (-0.4, 0.045, 0.9), mat_flat("moon", TEX / "moon.png"), None)
    hill = plane("hill", 2.0, 0.75, (0, 0.03, 1.0), mat_flat("hill", color="#26221C"), None)
    key(sun, fo8(mb(27)) - 14, location=(0.45, 0.045, 2.1))      # 歌词「down the stream」：从唱 down（23.1 秒）开始往下落
    key(sun, fo8(mb(27)), location=(0.45, 0.045, 1.0))           # stream 唱完那一拍（23.75 秒）正好落到山后，天色同时变
    key(moon, fo8(mb(28)) - 6, location=(-0.4, 0.045, 0.95), scale=(1, 1, 1))
    key(moon, fo8(mb(28)), location=(-0.4, 0.045, 2.2), scale=(1.1, 1.1, 1.1))       # 第二拍：月亮升到顶的那一帧在鼓点上
    key(moon, fo8(mb(28)) + 3, location=(-0.4, 0.045, 2.1), scale=(1, 1, 1))
    for o in parts + [sun, moon, hill]:
        o.parent = win
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=fb(REAL))

    # 「你以为的」结尾：手机上点发布，点赞数一拍一跳，小红心往上冒
    body = bpy.data.objects["phone"]
    seqp = []                                           # 手机那一幕不要了
    for nm, b0, b1 in seqp:
        pl = plane(nm, 0.88, 1.85, (0, -0.0535, 0), mat_flat(nm, TEX / (nm + ".png")), body)
        for f, hid in ((1, True), (fo8(b0), False), (fo8(b1), True)):
            pl.hide_render = hid
            pl.keyframe_insert("hide_render", frame=f)
    hm = bpy.data.meshes.new("heart")
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((16 * math.sin(a) ** 3 / 17, 0, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17))
                         for a in [i * 2 * math.pi / 40 for i in range(40)]])
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, -0.45, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(hm)
    bm.free()
    hm.materials.append(mat_lit("heart", "#FF4D4D", 0.5, shade=0.7))
    hr = random.Random(3)
    f0, f1 = fb(SHUT - 2), fb(SHUT) - 3
    for j in range(0):                                  # 手机上：红心往两侧飘（手机那一幕不要了）
        ob = bpy.data.objects.new(f"heart{j}", hm)
        bpy.context.collection.objects.link(ob)
        f = f0 + round(j * (f1 - f0 - 12) / 14)
        start = PHONE + Vector((hr.uniform(-0.25, 0.25), hr.uniform(-0.5, 0.5), 0.15))
        end = PHONE + Vector((hr.choice((-1, 1)) * hr.uniform(0.75, 1.9), hr.uniform(-1.3, 0.9), hr.uniform(0.5, 1.3)))   # 往两侧飘，不挡点赞数
        sz = hr.uniform(0.08, 0.16)
        e = (-0.9 + hr.uniform(-0.2, 0.2), hr.uniform(-0.3, 0.3), hr.uniform(-0.4, 0.4))
        key(ob, 1, scale=(0.001,) * 3, location=start, rotation_euler=e)
        key(ob, f - 1, scale=(0.001,) * 3, location=start)
        key(ob, f + 3, scale=(sz * 1.25,) * 3, location=start.lerp(end, 0.45))
        key(ob, f + 12, scale=(sz,) * 3, location=end)
        key(ob, f1, scale=(sz,) * 3, location=end + Vector((0, 0, 0.25)))
        key(ob, f1 + 3, scale=(0.001,) * 3)
    f0, f1 = fb(LIKE_T[0]), fb(SHUT - 3) + 4
    for j in range(16):                                 # 电脑上：红心从屏幕里那颗心冒出来，往上、往镜头这边飘
        ob = bpy.data.objects.new(f"sheart{j}", hm)
        bpy.context.collection.objects.link(ob)
        f = f0 + round(j * (f1 - f0 - 10) / 16)
        start = Vector((0.88 + hr.uniform(-0.15, 0.15), 1.2, 1.5))
        end = Vector((0.88 + hr.choice((-1, 1)) * hr.uniform(0.35, 0.75), hr.uniform(0.1, 0.8), hr.uniform(1.9, 2.5)))
        sz = hr.uniform(0.05, 0.1)
        e = (hr.uniform(-0.2, 0.2), hr.uniform(-0.3, 0.3), hr.uniform(-0.4, 0.4))
        key(ob, 1, scale=(0.001,) * 3, location=start, rotation_euler=e)
        key(ob, f - 1, scale=(0.001,) * 3, location=start)
        key(ob, f + 3, scale=(sz * 1.25,) * 3, location=start.lerp(end, 0.4))
        key(ob, f + 12, scale=(sz,) * 3, location=end)
        key(ob, f + 14, scale=(0.001,) * 3)

    # 手机锁屏：评论飞走后变成时间；24 起像电梯楼层一样跳；33 外卖到了；最后又来一条评论
    seq = [("lock_1400", REAL2, 34), ("lock_1520", 34, 34.5), ("lock_1640", 34.5, 35), ("lock_1750", 35, 35.5),
           ("lock_1830", 35.5, LOOP), ("lock_new", LOOP, None)]
    for nm, b0, b1 in seq:
        pl = plane(nm, 0.88, 1.85, (0, -0.053, 0), mat_flat(nm, TEX / (nm + ".png")), body)
        key(pl, 1, scale=(0.001,) * 3)
        key(pl, fo8(b0), scale=(1, 1, 1))
        if b1 is not None:
            key(pl, fo8(b1), scale=(0.001,) * 3)
        interp(pl, "CONSTANT")
    rnd = random.Random(11)
    base_loc, base_rot = body.location.copy(), body.rotation_euler.copy()
    for b in (LOOP, LOOP + 1):                        # 嘀
        f = fo8(b)
        key(body, f - 1, location=base_loc, rotation_euler=base_rot)
        for j in range(6):
            key(body, f + j, location=base_loc + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.03, 0.03), 0)),
                rotation_euler=(base_rot.x, base_rot.y, base_rot.z + rnd.uniform(-0.09, 0.09)))
        key(body, f + 6, location=base_loc, rotation_euler=base_rot)


def build():
    sc = bpy.context.scene
    FLIPS = ((-LEAD, ACCENT), (SHUT, DARK),          # 「你以为的」全程一个底色，不闪
            
             (REAL, GROUND), (mb(27) + O, "#F1D08A"), (mb(28) + O, "#34322E"), (SAY_T[0] + O, INK), (TAP + 1 + O, ACCENT), (LOOP, ACCENT))   # 16 之后：下午 → 傍晚 → 深夜
    # —— 桌面 ——
    bpy.ops.mesh.primitive_plane_add(size=60)
    floor = bpy.context.active_object
    gm = mat_lit("ground", GROUND, 0.9)
    bpy.context.active_object.data.materials.append(gm)
    gnode = next(n for n in gm.node_tree.nodes if n.type == "MIX_RGB")
    # 底色翻面当标点：陶土 → 米白 → 陶土（回车那一下）→ 米白 → 墨
    for beat, col in FLIPS:
        gnode.inputs["Color1"].default_value = lin(col)
        gnode.inputs["Color1"].keyframe_insert("default_value", frame=max(1, fb(beat)))
    fI = fo8(FALL) + IMPACT
    for f, col in ((fI, GROUND), (fI + 2, INK)):
        gnode.inputs["Color1"].default_value = lin(col)
        gnode.inputs["Color1"].keyframe_insert("default_value", frame=f)
    interp(gm.node_tree, "CONSTANT")

    # —— 电脑：底座 + 键盘 + 屏幕 ——
    base = box("base", (3.2, 2.2, 0.1), (0, 0, 0.08), mat_lit("base", BASE_C, 0.6), 0.05)
    box("pad", (1.1, 0.6, 0.01), (0, -0.68, 0.135), mat_lit("pad", KEY_C, 0.5))
    key_m = mat_lit("keys", KEY_C, 0.6)
    KEYS = {}
    for r, y in enumerate((0.78, 0.53, 0.28, 0.03)):
        for c in range(12):
            x = -1.32 + c * 0.24
            if x > 0.95 and y < 0.4:
                continue
            KEYS[(r, c)] = box(f"k{r}_{c}", (0.2, 0.2, 0.05), (x, y, 0.15), key_m, 0.022)
            g = plane(f"g{r}_{c}", 0.13, 0.13, (0, 0, 0.0262), mat_flat(f"g{r}_{c}", TEX / "keys" / f"k{r}_{c}.png"), KEYS[(r, c)])
            g.rotation_euler = (-math.pi / 2, 0, 0)
    enter = box("enter", (0.44, 0.45, 0.06), (1.2, 0.155, 0.155), mat_lit("enter", ACCENT, 0.5), 0.02)

    g = plane("g_enter", 0.24, 0.24, (0, 0, 0.0312), mat_flat("g_enter", TEX / "keys" / "enter.png"), enter)
    g.rotation_euler = (-math.pi / 2, 0, 0)
    lid_m = mat_lit("lid", LID_C, 0.5)
    box("hinge", (2.9, 0.1, 0.1), (0, 1.1, 0.17), lid_m, 0.02)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.1, 0.215))
    screen = bpy.context.active_object
    screen.name = "screen"
    for v in screen.data.vertices:                    # 原点放在底边（转轴）
        v.co = (v.co.x * 3.2, v.co.y * 0.06, (v.co.z + 0.5) * 2.1)
    screen.data.materials.append(lid_m)
    sb = screen.modifiers.new("bevel", "BEVEL")
    sb.width, sb.segments = 0.025, 5
    # 开场：合着的电脑，第 1 拍“啪”地自己打开
    key(screen, 1, rotation_euler=(math.radians(90), 0, 0))
    key(screen, fb(0.6), rotation_euler=(math.radians(90), 0, 0))
    key(screen, fb(1), rotation_euler=(math.radians(-20), 0, 0))
    key(screen, fb(1) + 3, rotation_euler=(TILT, 0, 0))
    # 出片即结束：盖子“啪”合上（幻想到此为止），黑底上砸出「实际的 Vibe motion be like」，再打开就是现实
    S = screen
    Y = -0.032
    plane("ui", 3.08, 1.98, (0, Y, 1.05), mat_flat("ui", TEX / "screen.png"), S)

    # 阶段 A：标题 + 输入框，字一个个敲出来
    title = bpy.data.objects.new("title_unused", None)
    bpy.context.collection.objects.link(title)
    inp = plane("input", 2.6, 0.44, (0, Y - 0.004, 0.95), mat_flat("input", TEX / "input.png"), S)
    cover = plane("cover", 2.48, 0.36, (1.27, Y - 0.008, 0.95), mat_flat("cover", color="#FFFFFF"), S, anchor="r")
    t0, t1 = fb(2), fb(3.6)
    key(cover, 1, scale=(1, 1, 1))
    for i in range(PROMPT_N):
        f = round(t0 + (t1 - t0) * i / (PROMPT_N - 1))
        key(cover, f, scale=(max(0.0, 1 - ((i + 1) * 56 + 10) / 992), 1, 1))
    interp(cover, "CONSTANT")

    # 阶段 B：回车 → 这句话发出去 → AI「收到」→ 思考转两圈 → 啪，DONE
    f12, fs = fb(8), fb(4) + 2
    for ob in (title, inp):
        vanish(ob, fs)
    key(cover, fs, scale=(0.0, 1, 1))

    f6 = fb(6)                                          # 第 6 拍：聊天收起，整屏切成 HUD 生成过程

    def chat(nm, side, z, f_in):
        w, h = img_size(nm + ".png")
        x = 1.36 - w / 2 if side == "r" else -1.36 + w / 2
        ob = plane(nm, w, h, (x, Y - 0.004, z), mat_flat(nm, TEX / (nm + ".png")), S)
        key(ob, 1, scale=(0.001,) * 3)
        key(ob, f_in - 1, scale=(0.001,) * 3)
        key(ob, f_in, scale=(1.18,) * 3)
        key(ob, f_in + 3, scale=(1, 1, 1))
        key(ob, f6 - 2, scale=(1, 1, 1))
        key(ob, f6, scale=(0.001,) * 3)
        return ob, w

    chat("c_me", "r", 1.62, fs)
    chat("c_ai", "l", 1.2, fb(5))
    # HUD（代替原来的「思考中」转圈，第 6–8 拍）：取景框弹入、两圈刻度环对转、进度数字一路涨、每半拍打一个勾、音柱跳、扫描线扫；第 8 拍 DONE
    def hud(ob, f_in=f6, f_out=f12):
        for f, hid in ((1, True), (f_in, False), (f_out, True)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)
        return ob

    fr = hud(plane("hud_frame", 3.08, 1.98, (0, Y - 0.006, 1.05), mat_flat("hud_frame", TEX / "hud_frame.png"), S))
    key(fr, f6, scale=(1.12, 1, 1.12))
    key(fr, f6 + 4, scale=(1, 1, 1))
    GC = (0.5, 0.96)                                    # 仪表盘中心
    for nm, yy, turn in (("hud_ring_a", 0.011, 2.4), ("hud_ring_b", 0.016, -3.6)):
        rg = hud(plane(nm, 1.5, 1.5, (GC[0], Y - yy, GC[1]), mat_flat(nm, TEX / (nm + ".png")), S))
        key(rg, f6, scale=(0.3,) * 3, rotation_euler=(0, 0, 0))
        key(rg, f6 + 4, scale=(1, 1, 1))
        key(rg, f12, rotation_euler=(0, turn, 0))
        interp(rg, "LINEAR")
    for k in range(13):                                 # 进度数字：两帧跳一次，3% → 99%
        hud(plane(f"hud_pct{k}", 1.05, 1.05, (GC[0], Y - 0.021, GC[1]), mat_flat(f"hud_pct{k}", TEX / f"hud_pct{k}.png"), S), f6 + 2 * k, f6 + 2 * k + 2 if k < 12 else f12)
    for i in range(4):                                  # 左边四个勾：每半拍打一个
        w, h = img_size(f"hud_ck{i}.png")
        ck = hud(plane(f"hud_ck{i}", w, h, (-1.34, Y - 0.026, 1.5 - 0.3 * i), mat_flat(f"hud_ck{i}", TEX / f"hud_ck{i}.png"), S, anchor="l"), fb(6 + 0.5 * i))
        key(ck, fb(6 + 0.5 * i), scale=(1.25,) * 3)
        key(ck, fb(6 + 0.5 * i) + 3, scale=(1, 1, 1))
    hr = random.Random(11)
    for j in range(9):                                  # 右下角音柱
        br = hud(plane(f"hud_bar{j}", 0.035, 0.34, (-1.3 + j * 0.07, Y - 0.031, 0.36), mat_flat(f"hud_bar{j}", color=ACCENT), S))
        for f in range(f6, f12 + 1, 3):
            key(br, f, scale=(1, 1, hr.uniform(0.15, 1.0)))
    sl = hud(plane("hud_scan", 2.9, 0.012, (0, Y - 0.036, 1.8), mat_flat("hud_scan", color="#6E5A1A"), S))
    for f, z in ((f6, 1.8), (fb(7) - 1, 0.1), (fb(7), 1.8), (f12, 0.1)):
        key(sl, f, location=(0, Y - 0.036, z))
    interp(sl, "LINEAR")

    # 阶段 C：DONE 整屏弹出 → 缩成抖音发布页里的那条视频 → 光标点「发布」→ 点赞数一拍一跳
    COVER = (-0.59, Y - 0.014, 1.15)                    # 封面这一摞（封面 / 精品画面 / 环和音柱）要整个夹在发布页（-0.012）和评论抽屉（-0.02）之间
    dn = plane("done_big", 3.08, 1.98, (0, Y - 0.016, 1.05), mat_flat("done_big", TEX / "done_big.png"), S)
    key(dn, 1, scale=(0.001,) * 3)
    key(dn, f12 - 1, scale=(0.001,) * 3)
    key(dn, f12, scale=(1.12, 1, 1.12), location=(0, Y - 0.016, 1.05))
    key(dn, f12 + 4, scale=(1, 1, 1))
    key(dn, fb(9) - 5, scale=(1, 1, 1), location=(0, Y - 0.016, 1.05))
    key(dn, fb(9), scale=(0.5, 1, 0.5), location=COVER)
    bdg = plane("hud_badge", 0.8, 0.8, (1.02, -0.006, 0.42), mat_flat("hud_badge", TEX / "hud_badge.png"), dn)   # 「精品」章：DONE 之后“啪”盖上去，跟着封面一起缩小
    key(bdg, 1, scale=(0.001,) * 3)
    key(bdg, f12 + 2, scale=(0.001,) * 3)
    key(bdg, f12 + 3, scale=(2.2,) * 3)
    key(bdg, f12 + 5, scale=(0.9,) * 3)
    key(bdg, f12 + 7, scale=(1, 1, 1))


    def page(nm, f_in, f_out):
        ob = plane(nm, 3.08, 1.98, (0, Y - 0.012, 1.05), mat_flat(nm, TEX / (nm + ".png")), G1)
        for f, hid in ((1, True), (f_in, False), (f_out, True)):   # 用“显示/隐藏”换页：缩放换页在动态模糊下会拉出一道残影
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)

    # 转场（锚点 = 她回的那句「Vibe motion」）：评论区抽屉升起来，有人问「这是怎么做的？」→ 她回黄色的「Vibe motion」
    # → 周围全黑下来，只有这一片留着、挪到正中 →「实际的」砸在它上面、「be like」砸在它下面 → REAL 屏幕亮，回到现实
    fA, fB, fS, fR = fb(SHUT - 2), fb(SHUT - 1), fb(SHUT), fb(REAL)
    H, PAN = 1.98, 9                                   # 一屏的高度；往下摇一屏用 9 帧
    # 一整张竖着的长画布：抖音页（G1）在最上，黑底标题（G2）在中间，现实（G3）在最下。
    # “镜头往下摇”= 三段一起往上滑一屏（镜头贴着屏幕，滑出屏幕边的部分在画外看不见）
    G1, G2, G3 = (bpy.data.objects.new(n, None) for n in ("G1", "G2", "G3"))
    for g in (G1, G2, G3):
        bpy.context.collection.objects.link(g)
        g.parent = S
    off = plane("off", 3.08, 1.98, (0, Y - 0.02, 1.05), mat_flat("off_k", color=DARK), G2)   # 屏幕“啪”地黑掉：这块黑屏就是「实际的」标题的黑底（锚点），REAL 再亮
    for f, hid in ((1, True), (fb(SHUT), False), (fb(REAL) + 9, True)):
        off.hide_render = hid
        off.keyframe_insert("hide_render", frame=f)
    dn.parent = G1
    for f, hid in ((1, False), (fS + PAN, True)):
        dn.hide_render = hid
        dn.keyframe_insert("hide_render", frame=f)
    for g, zs in ((G1, (0, 0, H)), (G2, (-H, -H, 0, 0, H)), (G3, (-H, -H, -H, -H, 0))):
        for f, z in zip((1, fS, fS + PAN, fR, fR + PAN), zs):
            key(g, f, location=(0, 0, z))

    def show(ob, f_in, f_out):
        for f, hid in ((1, True), (f_in, False), (f_out, True)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)

    fU, DH = fb(SHUT - 3), 1.44                              # 评论抽屉：像抖音那样从屏幕底下滑上来（先滑上来，再一条条出评论）
    dw = plane("drawer", 3.08, DH, (0, Y - 0.02, 0.06 + DH / 2), mat_flat("drawer", TEX / "cm_drawer.png"), G1)
    key(dw, fU, location=(0, Y - 0.02, 0.06 - DH / 2))
    key(dw, fU + 6, location=(0, Y - 0.02, 0.06 + DH / 2 + 0.04))
    key(dw, fU + 8, location=(0, Y - 0.02, 0.06 + DH / 2))
    show(dw, fU, fS + PAN)
    w, h = img_size("cm_row1.png")
    ask = plane("cm_ask", w, h, (-1.42 + w / 2, Y - 0.026, 1.02), mat_flat("cm_ask", TEX / "cm_row1.png"), G1)
    key(ask, fA, location=(-1.42 + w / 2, Y - 0.026, 0.86))
    key(ask, fA + 3, location=(-1.42 + w / 2, Y - 0.026, 1.035))
    key(ask, fA + 5, location=(-1.42 + w / 2, Y - 0.026, 1.02))
    show(ask, fA, fS + PAN)
    w, h = img_size("cm_row2.png")
    who = plane("cm_who", w, h, (-1.14 + w / 2, Y - 0.026, 0.68), mat_flat("cm_who", TEX / "cm_row2.png"), G1)
    key(who, fB, location=(-1.14 + w / 2, Y - 0.026, 0.60))
    key(who, fB + 3, location=(-1.14 + w / 2, Y - 0.026, 0.68))
    show(who, fB, fS + PAN)
    w, h = img_size("cm_vm.png")
    VM0, VM1 = (-0.9 + w * 0.375, Y - 0.03, 0.42), (0.14, Y - 0.03, 1.08)
    vm = plane("cm_vm", w, h, VM0, mat_flat("cm_vm", TEX / "cm_vm.png"), S)
    key(vm, fB, scale=(0.95,) * 3, location=VM0)
    key(vm, fB + 3, scale=(0.75,) * 3)
    key(vm, fS, scale=(0.75,) * 3, location=VM0)
    key(vm, fS + PAN, scale=(1, 1, 1), location=VM1)    # 画布往下摇的时候它留在画面里（锚点），长大、停在正中：它就是标题中间那一行
    key(vm, fR, location=VM1)
    key(vm, fR + PAN, location=(VM1[0], VM1[1], VM1[2] + H))   # 再往下摇：它跟着标题一起出画
    show(vm, fB, fR + PAN)
    for nm, z, b in (("t_real", 1.5, SHUT + 1), ("t_belike", 0.66, SHUT + 2)):
        w, h = img_size(nm + ".png")
        tt = plane(nm, w, h, (0.14, Y - 0.036, z), mat_flat(nm, TEX / (nm + ".png")), G2)   # 比黄标签靠前一点：砸下来放大时两块不在同一个平面上，不会闪
        key(tt, fb(b), scale=(1.5,) * 3)
        key(tt, fb(b) + 3, scale=(0.8,) * 3)
        key(tt, fb(b) + 5, scale=(0.85,) * 3)
        show(tt, fb(b), fR + PAN)
    fP = fb(POST)                                      # 点「发布」：按钮按下去变白 3 帧 + 一圈波纹，然后才跳到作品页
    page("dyup", fb(9) - 5, fP)
    page("dyup_p", fP, fP + 3)
    for k, (f0, f1) in enumerate(zip((fP + 3, *map(fb, LIKE_T)), (*map(fb, LIKE_T), fS + PAN))):
        page(("dy0", "dy1", "dy3")[k], f0, f1)
    # 发布以后，封面换成「精品成片」在播的样子：人物 + HUD 环在转 + 音柱在跳（DONE 本身不动）
    fine = plane("fine", 3.08, 1.98, (0, -0.002, 0), mat_flat("fine", TEX / "fine.png"), dn)
    kids = [fine, bdg]
    for nm, sz, yy, turn in (("hud_ring_a", 1.5, 0.004, 5.0), ("hud_ring_b", 1.2, 0.004, -7.0)):
        rg = plane("fine_" + nm, sz, sz, (-0.715, -yy, 0.24), mat_flat("fine_" + nm, TEX / (nm + ".png")), dn)
        key(rg, fP, rotation_euler=(0, 0, 0))
        key(rg, fS + PAN, rotation_euler=(0, turn, 0))
        interp(rg, "LINEAR")
        kids.append(rg)
    hr2 = random.Random(5)
    for j in range(7):
        br = plane(f"fine_bar{j}", 0.035, 0.5, (0.95 + j * 0.06, -0.004, 0.2), mat_flat(f"fine_bar{j}", color=ACCENT), dn)
        for f in range(fP, fS + PAN, 3):
            key(br, f, scale=(1, 1, hr2.uniform(0.15, 1.0)))
        kids.append(br)
    for o in kids:
        for f, hid in ((1, o is not bdg), (fP + 3, o is bdg), (fS + PAN, True)):
            o.hide_render = hid
            o.keyframe_insert("hide_render", frame=f)
    for j, (d0, big) in enumerate(((0, 1.5), (2, 2.3))):
        rg = plane(f"ring{j}", 0.5, 0.5, (0.885, Y - 0.026, 0.765), mat_flat("ring", TEX / "ring.png"), S)
        key(rg, fP + d0, scale=(0.15,) * 3)
        key(rg, fP + d0 + 6, scale=(big,) * 3)
        interp(rg, "LINEAR")
        for f, hid in ((1, True), (fP + d0, False), (fP + d0 + 6, True)):
            rg.hide_render = hid
            rg.keyframe_insert("hide_render", frame=f)
    btn = (0.885 + 0.1, Y - 0.03, 0.765 - 0.137)        # 光标尖对着「发布」
    cu = plane("pcur", 0.2, 0.275, (0.1, Y - 0.03, 0.3), mat_flat("ecursor", TEX / "cursor.png"), S)
    key(cu, 1, scale=(0.001,) * 3)
    key(cu, fb(9) - 1, scale=(0.001,) * 3, location=(0.1, Y - 0.03, 0.3))
    key(cu, fb(9), scale=(1, 1, 1), location=(0.1, Y - 0.03, 0.3))
    key(cu, fP - 6, scale=(1, 1, 1), location=btn)     # 先到位停一下，再踩着拍子点
    key(cu, fP - 1, scale=(1.12,) * 3, location=btn)
    key(cu, fP, scale=(0.7,) * 3, location=btn)
    key(cu, fP + 3, scale=(1, 1, 1))
    for f, hid in ((1, False), (fP + 4, True)):
        cu.hide_render = hid
        cu.keyframe_insert("hide_render", frame=f)

    before = {o for o in bpy.data.objects if o.parent is S}
    seg2(S, floor, base, enter)
    for o in bpy.data.objects:                          # 现实这一段屏幕里的东西都挂到 G3 上，跟着画布一起滑进来
        if o.parent is S and o not in before:
            o.parent = bpy.data.objects["G3"]
    opening()
    desk_story()

    # 开场大字：一个词一个词砸在电脑前面的地上，然后才开始演
    def slam(ob, f, f_out):
        key(ob, 1, scale=(0.001,) * 3)
        key(ob, f - 1, scale=(0.001,) * 3)
        key(ob, f, scale=(2.0, 2.0, 2.0))
        key(ob, f + 3, scale=(0.93, 0.93, 0.93))
        key(ob, f + 5, scale=(1, 1, 1))
        key(ob, f_out - 2, scale=(1, 1, 1))
        key(ob, f_out, scale=(0.001,) * 3)

    k_f, k_s = mat_flat("t3_k", color=INK), mat_flat("t3_ks", color="#6B5200")
    w_f, w_s = mat_flat("t3_w", color="#FFFFFF"), mat_flat("t3_ws", color="#A9A294")
    y_f, y_s = mat_flat("t3_y", color=ACCENT), mat_flat("t3_ys", color="#7A5E00")
    tower([[("你以为的", 3.6, k_f, k_s)], [("Vibe", 3.0, w_f, w_s), ("motion", 3.0, w_f, w_s)], [("be like", 3.6, k_f, k_s)]],
          (-4, -3, -2, -1), fb(0))
    # 字塔立着的时候，背后拉一块和天同色的幕布：只有字，后面的电脑桌面不露出来；字炸开的那一下撤掉
    for nm, col, f_in, f_out in (("drop1", ACCENT, 1, fb(0) + 1),):
        dr = plane(nm, 80, 40, (0, -2.0, 19.9), mat_flat(nm, color=col), None)
        dr.visible_shadow = False
        key(dr, 1, scale=(1, 1, 1) if f_in == 1 else (0.001,) * 3)
        key(dr, f_in, scale=(1, 1, 1))
        key(dr, f_out, scale=(0.001,) * 3)
        interp(dr, "CONSTANT")
    # —— 键自己按下去：四分之一拍一个，按下的那个键亮一下陶土色 ——
    seq = [(1, 2), (2, 6), (1, 4), (3, 8)]            # 半拍敲一个键，跟着鼓
    for i, rc in enumerate(seq):
        k = KEYS[rc]
        m = mat_lit(f"kp{i}", KEY_C, 0.6)
        k.data.materials[0] = m
        node = next(n for n in m.node_tree.nodes if n.type == "MIX_RGB")
        f = fb(2 + i * 0.5)
        x, y, _ = k.location
        key(k, f - 1, location=(x, y, 0.15))
        key(k, f, location=(x, y, 0.112))
        key(k, f + 2, location=(x, y, 0.15))
        for fr, col in ((1, KEY_C), (f, ACCENT), (f + 3, KEY_C)):
            node.inputs["Color1"].default_value = lin(col)
            node.inputs["Color1"].keyframe_insert("default_value", frame=fr)
        interp(m.node_tree, "CONSTANT")
    rk = random.Random(11)
    for f in type_frames():                            # 安静的那一幕：每打一个字，键盘上有一个键自己按下去
        k = KEYS[(rk.randint(1, 3), rk.randint(0, 9))]
        x, y, _ = k.location
        key(k, f - 1, location=(x, y, 0.15))
        key(k, f, location=(x, y, 0.112))
        key(k, f + 2, location=(x, y, 0.15))
    # 回车“啪”：镜头半拍前就到位；键先抬起来蓄一下，踩着拍子砸下去，闪白 + 一圈冲击波。幻想里一次（4），现实里一模一样再来一次（REAL+2）
    en = next(n for n in enter.data.materials[0].node_tree.nodes if n.type == "MIX_RGB")
    en.inputs["Color1"].default_value = lin(ACCENT)
    en.inputs["Color1"].keyframe_insert("default_value", frame=1)
    for n7, f7 in enumerate((fb(4), fb(REAL + 2), fo8(OKT2))):
        key(enter, f7 - 7, location=(1.2, 0.155, 0.155), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
        key(enter, f7 - 2, location=(1.2, 0.155, 0.42), rotation_euler=(0.25, 0, -0.12), scale=(1.1, 1.1, 1.1))
        key(enter, f7, location=(1.2, 0.155, 0.137), rotation_euler=(0, 0, 0), scale=(1.14, 1.14, 0.8))
        key(enter, f7 + 3, location=(1.2, 0.155, 0.14), scale=(1, 1, 1))
        key(enter, f7 + 7, location=(1.2, 0.155, 0.155))
        for fr, col in ((f7, "#FFFFFF"), (f7 + 3, ACCENT)):
            en.inputs["Color1"].default_value = lin(col)
            en.inputs["Color1"].keyframe_insert("default_value", frame=fr)
        for j, (d0, big) in enumerate(((0, 2.6), (2, 4.0))):
            rg = plane(f"ering{n7}{j}", 0.5, 0.5, (1.2, 0.155, 0.134), mat_flat("ering", TEX / "ring.png"), None)
            rg.rotation_euler = (-math.pi / 2, 0, 0)
            key(rg, f7 + d0, scale=(0.9,) * 3)
            key(rg, f7 + d0 + 7, scale=(big,) * 3)
            interp(rg, "LINEAR")
            for f, hid in ((1, True), (f7 + d0, False), (f7 + d0 + 7, True)):
                rg.hide_render = hid
                rg.keyframe_insert("hide_render", frame=f)
    interp(enter.data.materials[0].node_tree, "CONSTANT")

    # —— 现实的开头（标题往下摇进来 → 音乐全开之前）：同一句话、同一个回车、同样的「收到！」，
    # 但这次「思考中…」一直转、越转越快，旁边的用时两拍一跳。全挂在 G3 上，音乐全开那一帧换成 AI 的第一版 ——
    G3 = bpy.data.objects["G3"]
    f32, fE2 = fo8(REAL2), fb(REAL + 2) + 2

    def vis(ob, f_in, f_out):
        for f, hid in ((1, True), (f_in, False), (f_out, True)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=f)
        return ob

    vis(plane("r_ui", 3.08, 1.98, (0, Y - 0.003, 1.05), mat_flat("r_ui", TEX / "screen.png"), G3), fb(REAL), f32)
    vis(plane("r_inp", 2.6, 0.44, (0, Y - 0.006, 0.95), mat_flat("r_inp", TEX / "input.png"), G3), fb(REAL), fE2)

    def rchat(nm, tex, side, z, f_in):
        w, h = img_size(tex)
        x = 1.36 - w / 2 if side == "r" else -1.36 + w / 2
        ob = vis(plane(nm, w, h, (x, Y - 0.006, z), mat_flat(nm, TEX / tex), G3), f_in, f32)
        key(ob, f_in, scale=(1.18,) * 3)
        key(ob, f_in + 3, scale=(1, 1, 1))
        return ob, w

    r_me, _ = rchat("r_me", "c_me.png", "r", 1.62, fE2)
    r_ai, _ = rchat("r_ai", "c_ai.png", "l", 1.2, fb(REAL + 3))
    for ob, z0, f_hide in ((r_me, 1.62, f32 + 1), (r_ai, 1.2, fo8(17) + 1)):   # 第一版发来时，这两句像聊天记录一样被顶上去，不是凭空消失
        x = ob.location.x
        key(ob, f32 - 1, location=(x, Y - 0.006, z0))
        key(ob, f32 + 3, location=(x, Y - 0.006, z0 + 0.45))
        key(ob, fo8(17) - 1, location=(x, Y - 0.006, z0 + 0.45))
        key(ob, fo8(17) + 3, location=(x, Y - 0.006, z0 + 0.75))
        for fr, hid in ((f32, False), (f_hide, True)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)

    # —— 光 ——
    w = bpy.data.worlds.new("world")
    w.use_nodes = True
    wt = w.node_tree
    bg = wt.nodes["Background"]
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 0.2
    sky = wt.nodes.new("ShaderNodeBackground")
    lp = wt.nodes.new("ShaderNodeLightPath")
    mx = wt.nodes.new("ShaderNodeMixShader")
    wt.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"])
    wt.links.new(bg.outputs["Background"], mx.inputs[1])
    wt.links.new(sky.outputs["Background"], mx.inputs[2])
    wt.links.new(mx.outputs["Shader"], wt.nodes["World Output"].inputs["Surface"])
    for beat, col in FLIPS:
        sky.inputs["Color"].default_value = lin(col)
        sky.inputs["Color"].keyframe_insert("default_value", frame=max(1, fb(beat)))
    for f, col in ((fo8(FALL) + IMPACT, GROUND), (fo8(FALL) + IMPACT + 2, INK)):
        sky.inputs["Color"].default_value = lin(col)
        sky.inputs["Color"].keyframe_insert("default_value", frame=f)
    interp(wt, "CONSTANT")
    sc.world = w
    l = bpy.data.lights.new("key", "SUN")
    l.energy, l.angle = 3.0, math.radians(4)
    lo = bpy.data.objects.new("key", l)
    lo.rotation_euler = (math.radians(38), math.radians(-30), 0)
    bpy.context.collection.objects.link(lo)

    # —— 运镜：每个机位都落在拍子上，5 帧甩过去，到了就停，停住时慢慢往里推 ——
    focus = bpy.data.objects.new("focus", None)
    bpy.context.collection.objects.link(focus)
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens, cam_d.dof.use_dof = 35, True
    for f, fs, fd in ((1, 2.4, 13.0), (fb(0), 2.4, 11.6), (fb(0) + 5, 64.0, 6.0)):
        cam_d.dof.aperture_fstop, cam_d.dof.focus_distance = fs, fd     # 开头对焦在主评论那一层，近处飞过的小气泡是虚的
        cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
        cam_d.dof.keyframe_insert("focus_distance", frame=f)
    cam = bpy.data.objects.new("cam", cam_d)
    bpy.context.collection.objects.link(cam)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = focus, "TRACK_NEGATIVE_Z", "UP_Y"
    sc.camera = cam
    for o in [bpy.data.objects["clock"]] + list(bpy.data.objects["clock"].children):   # 合盖那一帧把挂在屏幕角上的钟收掉，不然会夹在盖子边上露一截
        for f, hid in ((1, False), (fo8(TAP + 1) - 1, True)):
            o.hide_render = hid
            o.keyframe_insert("hide_render", frame=f)
    # —— 运镜：不硬切。停住时慢慢推近；离拍子还有 6 帧时起步，甩到下一个物件，正好落在拍子上 ——
    shots = [
        (-LEAD, (0, -16.0, 1.6), (0, -14.6, 2.6), (0, -3.0, 2.7), (0, -3.0, 3.0)),      # 开场：立体大字一个词一个词砸下来，摞成字塔
        (0.5, (0.9, -5.0, 5.6), (0.6, -4.2, 4.0), (-0.2, 0.9, 0.3), (-0.1, 0.9, 0.7)),   # 字塔飞走后半拍就到远景，电脑还合着；第 1 拍盖子在镜头里“啪”弹开，镜头同时往里推
        (2, (-1.95, -1.0, 1.78), (-1.75, -0.85, 1.72), (-0.3, 1.0, 1.5)),               # 侧过去贴到输入框上：字半拍敲一段
        (3.5, (0.85, -1.75, 1.55), (0.9, -1.6, 1.45), (1.15, 0.2, 0.15)),        # 回车那一下：镜头扑到回车键上
        (5, (0, -3.6, 1.45), (0, -3.2, 1.4), (0, 0.9, 1.1), (0, 1.0, 1.1)),    # 抬头看屏幕：收到 → 转两圈 → DONE → 抖音发布页，光标点发布
        (LIKE_T[0], (0.14, -1.95, 1.2), (0.14, -1.85, 1.18), (0.14, 1.0, 1.1)),           # 一路推进，抖音页撑满画面：点赞数一拍一跳
        (REAL + 1.5, (0.85, -1.75, 1.55), (0.9, -1.6, 1.45), (1.15, 0.2, 0.15)),   # 现实：同一个回车键，同样“啪”一下
        (REAL + 3, (0, -3.0, 1.4), (0, -2.5, 1.27), (0, 1.0, 1.08)),              # 回屏幕：收到 → 第一版 → 第一轮拉扯。镜头不动，只是很慢地往里推
        (O + mb(19.75), (2.75, -0.8, 2.95), (2.75, -0.65, 2.8), (2.75, 0.95, 0.42)),      # 约 55 度俯看       # 咖啡：镜头早 3 帧到，三拍：喝一口、再喝一口、倒满
        (O + mb(23), (0, -2.8, 1.32), (0, -2.45, 1.25), (0, 1.0, 1.08)),                  # 回屏幕：一轮对话
        (O + mb(26), (-3.3, -2.5, 1.75), (-3.4, -2.2, 1.7), (-4.7, 2.7, 1.6)),            # 窗外：早一拍到，看一眼白天 → 26 太阳落下 → 27 月亮升起 → 多停一拍再走
        (O + mb(30), (0, -2.75, 1.3), (0, -2.45, 1.25), (0, 1.0, 1.08)),                  # 回屏幕：天黑了，两拍对话
        (O + mb(32), (0, -4.3, 1.75), (0, -4.0, 1.7), (0, 0.2, 1.3)),                     # 爆发：三句话一拍一句蹦到眼前
        (O + mb(35), (-1.6, -3.1, 1.45), (1.2, -3.2, 1.45), (0, 0.4, 1.15)),              # 一拍一块往外顶：镜头绕着看厚度
        (O + mb(38), (1.2, -3.2, 1.5), (0.3, -3.5, 1.55), (0, 0.3, 1.15)),                # 半拍一块，再一口气塞满
        (WOB + O, (0, -3.4, 1.5), (0, -3.9, 1.5), (0, 0.2, 1.15)),                     # 音乐上冲：整堆越晃越厉害
        (FALL + O, (0, -6.2, 0.6), (0, -5.8, 0.5), (0, -1.6, 0.55)),                   # 蹲下来看它塌、碎（落地正好是音乐骤停那一下）
        (TY + O, (1.55, -1.31, 1.10), (1.3, -0.98, 0.97), (-0.35, 1.12, 0.44)),   # 安静了：斜着贴近输入框，看她一段一段打字
        (OKT2 + O - 0.55, (0.25, -3.9, 2.6), (0.25, -3.7, 2.5), (0.2, 0.6, 0.9)),            # 回全景：回车“啪”，发出去
        (EXPORT + O, (0, -3.1, 1.56), (0, -2.7, 1.5), (0, 1.0, 1.1)),                  # 导出，然后成片
        (END + O, (0, -3.45, 1.68), (0, -3.25, 1.62), (0, 0.7, 1.0)),                     # 拉回电脑全景：在电脑上点关注，停在全景
            (TAP + 1 + O, (0.5, -4.4, 3.9), (0.45, -4.2, 3.7), (0, 0.5, 0.15)),              # 合盖：镜头拉到俯看全景，桌面翻回片头的黄色
    ]
    WHIP = 6
    SLOW = {0.5: 7, 2: 7, 3.5: 7, LIKE_T[0]: 11, REAL + 1.5: 9, TY + O: 10, OKT2 + O - 0.55: 9, END + O: 10, O + mb(19.75): 9, O + mb(23): 9, O + mb(26): 9, O + mb(30): 9, O + mb(38): 12}
    CUTS = ()                           # 这两下是暗切：前一帧还在老位置，这一帧直接到          # 这几下不是甩，是推/拉，走得慢一点
    for i, sh in enumerate(shots):
        b0, p0, p1, t0 = sh[:4]
        t1 = sh[4] if len(sh) > 4 else t0
        f0 = max(1, fb(b0))
        if b0 == FALL + O:
            f0 += 4                                     # 塌的那一下，镜头晚半步跟下去
        f1 = fb(shots[i + 1][0]) - SLOW.get(shots[i + 1][0], WHIP) if i + 1 < len(shots) else N
        if i + 1 < len(shots) and shots[i + 1][0] in CUTS:
            f1 = fb(shots[i + 1][0]) - 1
            f0 = min(f0, f1)
        key(cam, f0, location=p0)
        key(cam, f1, location=p1)
        key(focus, f0, location=t0)
        key(focus, f1, location=t1)
    interp(cam, "BEZIER")
    interp(focus, "BEZIER")
    for ob in (cam, focus):                             # 暗切：切之前那一帧保持不动
        for bag in [b for l in ob.animation_data.action.layers for st in l.strips for b in st.channelbags]:
            for fc in bag.fcurves:
                for kp in fc.keyframe_points:
                    if round(kp.co.x) in [fb(b) - 1 for b in CUTS]:
                        kp.interpolation = "CONSTANT"

    # 重音：镜头“顶”一下（瞬间推近再弹回）；大的重音再加震动
    hits = [(fb(b), 3.5) for b in ASK_T] + [(fb(-4), 6), (fb(-3), 4), (fb(-2), 4), (fb(-1), 6), (fb(0), 5), (fb(1), 3), (fb(4), 9), (fb(8), 6), (fb(SHUT - 2), 3), (fb(SHUT - 1), 4), (fb(SHUT), 5), (fb(SHUT + 1), 4), (fb(SHUT + 2), 4),
            (fo8(END), 6)] + [(fo8(b), 2.6 if who == "a" else 1.8) for b, who, _ in CHAT] + [(fo8(b), 6) for b in HOT_T] + [(fo8(b), 2.5) for b in (mb(20), mb(21), mb(22), mb(27), mb(28))] + [(fo8(DONE2), 5), (fo8(REAL2), 6), (fo8(TY), 4), (fo8(OKT2), 8), (fo8(TAP), 7)] + [(fo8(b), 3) for b in FIN_T] + [(f, 0.8) for f in type_frames()] + [(fo8(b), 1.5) for b in BAR_T]
    hits += [(fb(2 + i * 0.5), 1.5) for i in range(4)] + [(fb(POST), 8), (fb(LIKE_T[0]), 3), (fb(LIKE_T[1]), 3), (fb(SHUT - 3), 5)] + [(fb(b), 2.5) for b in (5, 6, 7, 9)]
    hits += [(fo8(b), min(3.8, 2.2 + 0.08 * i)) for i, b in enumerate(SAY_T)]
    hits += [(fb(REAL + 2), 9), (fb(REAL + 3), 3)]
    for f in range(1, N + 1):
        cam_d.lens = 35 + sum(a * (1 - (f - fh) / 6) for fh, a in hits if 0 <= f - fh < 6)
        cam_d.keyframe_insert("lens", frame=f)
    rnd = random.Random(3)
    shakes = [(fb(-4), 0.05, 6), (fb(-3), 0.03, 5), (fb(-2), 0.03, 5), (fb(-1), 0.05, 6), (fb(SHUT + 1), 0.03, 5), (fb(SHUT + 2), 0.03, 5), (fb(4), 0.07, 7), (fb(POST), 0.03, 5), (fb(8), 0.03, 6), (fb(SHUT), 0.03, 6), (fo8(FALL) + IMPACT, 0.16, 16)] + [(fo8(b) + 4, 0.04, 6) for b in HOT_T] + [(fo8(b), min(0.05, 0.012 + 0.002 * i), 4) for i, b in enumerate(SAY_T)] + [(fb(REAL + 2), 0.07, 7), (fo8(OKT2), 0.05, 6)]
    for f in range(1, N + 1):
        amp = sum(a * (1 - (f - fs) / d) for fs, a, d in shakes if 0 <= f - fs < d)
        cam.delta_location = (rnd.uniform(-1, 1) * amp, 0, rnd.uniform(-1, 1) * amp)
        cam.keyframe_insert("delta_location", frame=f)


def main():
    global PAL, GROUND, ACCENT, INK, BASE_C, KEY_C, LID_C, STAR_C
    a = args()
    PAL = a.pal
    GROUND, ACCENT, INK, BASE_C, KEY_C, LID_C, STAR_C = PALS[PAL]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, N
    sc.render.resolution_x, sc.render.resolution_y = (1280, 720) if a.draft else (3840, 2160) if a.uhd else (1920, 1080)
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.eevee.taa_render_samples = 16 if a.draft else 64
    sc.render.use_motion_blur = not a.draft
    sc.render.motion_blur_shutter = 0.3
    print("[拍子→帧]", {b: fb(b) for b in range(BEATS + 1)}, "共", N, "帧")
    if sc.rigidbody_world:
        bpy.ops.ptcache.bake_all(bake=True)
    if a.still:
        for fr in (int(v) for v in a.still.split(",")):
            sc.frame_set(fr)
            sc.render.filepath = str(ROOT / "stills_h" / PAL / f"{fr:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    if a.range:
        sc.frame_start, sc.frame_end = (int(v) for v in a.range.split(","))
    sc.render.filepath = str(ROOT / "frames_h" / (PAL + ("_part" if a.range else "")) / "####")
    bpy.ops.render.render(animation=True)


main()
