"""横屏版贴图：屏幕界面、输入框、标签、预览窗、成片卡。python3 make_tex_h.py → texh/*.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "texh"
OUT.mkdir(exist_ok=True)
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
ACCENT, INK, RARE, SCREEN, HEAD = "#FFC629", "#0E0E0E", "#2E7D5B", "#161616", "#222222"
BOLD = str(Path(__file__).resolve().parent.parent / "fonts/SarasaUiSC-Bold.ttf")      # 换成你喜欢的粗字体
LIGHT = "#F4F1EA"

# 有的粗字体没有 ✓ 和 ↵ 这两个符号：遇到就单独用更纱黑体画（宽度按一个汉字算）
SYM = str(Path(__file__).resolve().parent.parent / "fonts/SarasaUiSC-Bold.ttf")
_text, _bbox, _len = ImageDraw.ImageDraw.text, ImageFont.FreeTypeFont.getbbox, ImageFont.FreeTypeFont.getlength
_symsub = lambda t: t.replace("✓", "十").replace("↵", "十") if isinstance(t, str) else t
ImageFont.FreeTypeFont.getbbox = lambda self, t, *a, **k: _bbox(self, _symsub(t), *a, **k)
ImageFont.FreeTypeFont.getlength = lambda self, t, *a, **k: _len(self, _symsub(t), *a, **k)


def _draw_text(self, xy, text, fill=None, font=None, *a, **k):
    if not isinstance(text, str) or not any(c in text for c in "✓↵") or k.get("anchor"):
        return _text(self, xy, text, fill, font, *a, **k)
    x, y = xy
    sym = ImageFont.truetype(SYM, font.size)
    for c in text:
        _text(self, (x, y), c, fill, sym if c in "✓↵" else font, *a, **k)
        x += _len(font, _symsub(c))


ImageDraw.ImageDraw.text = _draw_text
PROMPT = "做个口播动效包装，高端大气上档次"


def font(size):
    return ImageFont.truetype(BOLD, size)


def label(text, size, fill, name):
    f = font(size)
    x0, y0, x1, y1 = f.getbbox(text)
    im = Image.new("RGBA", (x1 - x0 + 20, size + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - x0, 8), text, font=f, fill=fill)
    im.save(OUT / name)


# 屏幕底：3.08m x 1.98m，400px/m
im = Image.new("RGB", (1232, 792), SCREEN)
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1232, 84), fill=HEAD)
for i, c in enumerate((ACCENT, "#444444", "#444444")):
    d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
d.text((180, 20), "Vibe motion", font=font(40), fill="#8C877C")
im.save(OUT / "screen.png")

# 输入框：2.6m x 0.44m
im = Image.new("RGBA", (1040, 176), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 1039, 175), radius=40, fill="#FFFFFF", outline=INK, width=6)
d.text((40, 54), PROMPT, font=font(56), fill=INK)
im.save(OUT / "input.png")

label("你以为的 AI 剪视频", 52, LIGHT, "title.png")
label("自动剪辑中…", 48, "#8C877C", "working.png")

# 预览窗：1.6m x 0.9m
im = Image.new("RGB", (640, 360), INK)
d = ImageDraw.Draw(im)
d.polygon([(280, 130), (280, 230), (370, 180)], fill="#F4EFE6")
im.save(OUT / "preview.png")

# 成片卡正面：2.0m x 1.125m
im = Image.new("RGB", (1000, 562), ACCENT)
d = ImageDraw.Draw(im)
d.ellipse((120, 171, 340, 391), fill="#FFFFFF")
d.polygon([(205, 226), (205, 336), (300, 281)], fill=ACCENT)
d.text((400, 170), "成片", font=font(150), fill="#FFFFFF")
d.text((408, 350), "一句话 · 一键搞定", font=font(52), fill="#FBE6DC")
d.ellipse((820, 40, 960, 180), fill=RARE)
d.line([(855, 112), (882, 140), (928, 84)], fill="#FFFFFF", width=16, joint="curve")
im.save(OUT / "done.png")

def bold(size):
    return ImageFont.truetype(BOLD, size)


def lines_img(lines, size, fill, name, gap=24):
    f = bold(size)
    ws = [f.getbbox(t)[2] for t in lines]
    im = Image.new("RGBA", (max(ws) + 40, len(lines) * (size + gap) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text(((im.width - ws[i]) // 2, 10 + i * (size + gap)), t, font=f, fill=fill)
    im.save(OUT / name)


for nm, t in (("niyiwei", "你以为的"), ("shiji", "实际的"), ("ai", "AI"), ("jian", "剪视频"), ("vibe", "Vibe motion"), ("belike", "be like")):
    lines_img([t], 300, INK, f"w_{nm}_k.png")
    lines_img([t], 300, ACCENT, f"w_{nm}_y.png")
lines_img(["POV：别人问我", "你是怎么用 AI 剪视频的？"], 96, ACCENT, "pov.png")
lines_img(["这就是我的", "口喷式 AI 剪辑"], 150, ACCENT, "ending.png")
for n in range(1, 41):
    lines_img([f"第 {n} 版"], 56, "#8C877C", f"ver{n}.png")

# 我说的话：黄底黑字的块
SAY = ["不行", "不行啊！", "你反思一下", "太 cheap 了", "重新设计", "烦死", "好难看", "你是在应付我吗？",
       "不行", "太难看", "重做", "你反思一下啊", "不行", "烦死！", "差劲", "重来", "不行", "不行", "不行！", "不行！！"]
SAY = SAY + SAY[2:12]                                   # v10：越堆越多的那段拉长了，要 30 块
for i, t in enumerate(SAY):
    f = bold(96)
    w = f.getbbox(t)[2]
    im = Image.new("RGB", (w + 120, 180), ACCENT)
    ImageDraw.Draw(im).text((60, 32), t, font=f, fill=INK)
    im.save(OUT / f"say{i}.png")

# 钟面
im = Image.new("RGB", (600, 600), INK)
d = ImageDraw.Draw(im)
d.ellipse((6, 6, 594, 594), fill="#FFFFFF", outline=INK, width=22)
import math
for k in range(12):
    a = math.pi / 6 * k
    r0, r1 = (215 if k % 3 == 0 else 240), 265
    d.line([(300 + r0 * math.sin(a), 300 - r0 * math.cos(a)), (300 + r1 * math.sin(a), 300 - r1 * math.cos(a))], fill=INK, width=14)
im.save(OUT / "clock.png")

# 键帽上的字
(OUT / "keys").mkdir(exist_ok=True)
ROWS = ["1234567890-=", "QWERTYUIOP[]", "ASDFGHJKL;'↵", "ZXCVBNM,./ ↵"]
for r, row in enumerate(ROWS):
    for c, ch in enumerate(row):
        im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        f = bold(54)
        x0, y0, x1, y1 = f.getbbox(ch)
        ImageDraw.Draw(im).text(((96 - (x1 - x0)) / 2 - x0, (96 - (y1 - y0)) / 2 - y0), ch, font=f, fill="#8C877C")
        im.save(OUT / "keys" / f"k{r}_{c}.png")
im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.line([(120, 40), (120, 100), (40, 100)], fill=INK, width=14, joint="curve")
d.polygon([(22, 100), (58, 74), (58, 126)], fill=INK)
im.save(OUT / "keys" / "enter.png")


# 剪辑软件界面（铺在屏幕里）。filled=True：预览窗里有画面、轨道上有片段（第二段用）
def editor(name, filled):
    im = Image.new("RGB", (1232, 792), SCREEN)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1232, 84), fill=HEAD)
    for i, c in enumerate((ACCENT, "#444444", "#444444")):
        d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
    d.text((180, 20), "Vibe motion", font=font(40), fill="#8C877C")
    # 左边素材栏
    d.rounded_rectangle((24, 250, 250, 540), radius=14, fill="#1E1E1E")
    for i in range(3):
        y = 266 + i * 90
        d.rounded_rectangle((40, y, 130, y + 70), radius=8, fill="#2E2E2E")
        d.rounded_rectangle((144, y + 10, 234, y + 22), radius=6, fill="#3A3A3A")
        d.rounded_rectangle((144, y + 36, 204, y + 46), radius=5, fill="#2C2C2C")
    # 中间预览窗
    d.rounded_rectangle((270, 250, 960, 540), radius=14, fill="#0A0A0A", outline="#2E2E2E", width=3)
    if filled:
        th = Image.open(OUT / "clip0.jpg").resize((498, 280))
        im.paste(th, (366, 255))
    else:
        for (x, y, dx, dy) in ((290, 270, 1, 1), (940, 270, -1, 1), (290, 520, 1, -1), (940, 520, -1, -1)):
            d.line([(x, y + 26 * dy), (x, y), (x + 26 * dx, y)], fill=ACCENT, width=5)
        d.polygon([(590, 365), (590, 425), (645, 395)], fill="#3A3A3A")
    # 右边参数栏
    d.rounded_rectangle((980, 250, 1208, 540), radius=14, fill="#1E1E1E")
    for i in range(5):
        y = 276 + i * 52
        d.rounded_rectangle((1000, y, 1188, y + 8), radius=4, fill="#333333")
        k = (0.7, 0.35, 0.55, 0.2, 0.8)[i]
        d.rounded_rectangle((1000, y, 1000 + int(188 * k), y + 8), radius=4, fill=ACCENT if i == 0 else "#6A665E")
        d.ellipse((1000 + int(188 * k) - 9, y - 5, 1000 + int(188 * k) + 9, y + 13), fill=LIGHT)
    # 时间线：刻度 + 三条轨道
    d.rectangle((24, 560, 1208, 768), fill="#1B1B1B")
    for x in range(40, 1200, 20):
        d.line([(x, 566), (x, 580 if (x - 40) % 100 else 590)], fill="#4A4A4A", width=2)
    for i in range(3):
        y = 600 + i * 56
        d.rounded_rectangle((40, y, 1192, y + 44), radius=8, fill="#242424")
    if filled:
        import random
        rnd = random.Random(3)
        for i, col in enumerate((ACCENT, "#5B8DEF", "#6A665E")):
            x = 44
            while x < 1100:
                w = rnd.randint(60, 190)
                d.rounded_rectangle((x, 604 + i * 56, min(1188, x + w), 640 + i * 56), radius=7, fill=col)
                x += w + rnd.randint(4, 30)
        d.line([(700, 560), (700, 768)], fill="#FF4D4D", width=4)
    else:
        for x in range(60, 1180, 9):                      # 声音波形
            h = 4 + abs(math.sin(x * 0.11) * math.cos(x * 0.037)) * 16
            d.line([(x, 734 - h), (x, 734 + h)], fill="#3C3C3C", width=4)
    im.save(OUT / name)


editor("editor.png", False)
editor("editor2.png", True)

# 开头：别人的提问（白底黑字），从手机里冒出来
ASK = ["你怎么用 AI 剪辑的？", "全都是 AI 自动剪的吗？", "十分钟能剪好吗？", "一句话就出片？", "一键搞定吧？", "求教程！！"]
for i, t in enumerate(ASK):
    f = bold(96)
    w = f.getbbox(t)[2]
    im = Image.new("RGB", (w + 120, 180), "#FFFFFF")
    d = ImageDraw.Draw(im)
    d.text((60, 32), t, font=f, fill=INK)
    im.save(OUT / f"ask{i}.png")
# 手机屏幕：评论区通知
im = Image.new("RGB", (400, 840), "#161616")
d = ImageDraw.Draw(im)
d.rounded_rectangle((140, 22, 260, 50), radius=14, fill="#000000")
d.text((40, 90), "评论", font=bold(54), fill=LIGHT)
d.rounded_rectangle((170, 96, 280, 150), radius=27, fill="#FF4D4D")
d.text((184, 98), "99+", font=bold(42), fill="#FFFFFF")
for i in range(6):
    y = 190 + i * 104
    d.rounded_rectangle((28, y, 372, y + 86), radius=18, fill="#242424")
    d.ellipse((42, y + 16, 96, y + 70), fill=ACCENT if i % 2 == 0 else "#5B8DEF")
    d.rounded_rectangle((112, y + 20, 112 + (220, 170, 240, 150, 200, 120)[i], y + 36), radius=8, fill="#8C877C")
    d.rounded_rectangle((112, y + 50, 112 + (150, 210, 110, 190, 90, 160)[i], y + 62), radius=6, fill="#4A4A4A")
im.save(OUT / "phone.png")

# —— 对话段：屏幕里左边是预览、右边是和 AI 的聊天 ——
def chat_bubble(text, name, fill, ink, size=64):
    f = bold(size)
    w = f.getbbox(text)[2]
    im = Image.new("RGBA", (w + 72, size + 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=34, fill=fill)
    d.text((36, 20), text, font=f, fill=ink)
    im.save(OUT / name)


AI_SAY = ["改好了，你看行不行？", "挪好了，这版呢？", "放大了，再看看？", "换好了！满意吗？", "已深刻反思 ✓", "重做了，这版呢？"]
ME_SAY = ["字幕挡脸了，往下挪", "标题太小，放大", "颜色太土，换一个"]
HOT = ["不行，你反思一下", "太 cheap 了", "你是在应付我吗？"]
for i, t in enumerate(AI_SAY):
    chat_bubble(t, f"ai{i}.png", "#333333", LIGHT)
for i, t in enumerate(["收到 ✓", "正在修改…", "已反思 ✓"]):
    chat_bubble(t, f"aif{i}.png", "#333333", LIGHT)
for i, t in enumerate(ME_SAY):
    chat_bubble(t, f"me{i}.png", ACCENT, INK)
for i, t in enumerate(HOT):                              # 会蹦出屏幕的：做成立体小片的正面
    f = bold(96)
    w = f.getbbox(t)[2]
    im = Image.new("RGB", (w + 120, 180), ACCENT)
    ImageDraw.Draw(im).text((60, 32), t, font=f, fill=INK)
    im.save(OUT / f"hot{i}.png")

im = Image.new("RGB", (1232, 792), SCREEN)
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1232, 84), fill=HEAD)
for i, c in enumerate((ACCENT, "#444444", "#444444")):
    d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
d.text((180, 20), "Vibe motion", font=font(40), fill="#8C877C")
d.rounded_rectangle((20, 230, 640, 600), radius=16, fill="#0A0A0A", outline="#2E2E2E", width=3)   # 预览窗
d.rectangle((20, 620, 640, 772), fill="#1B1B1B")                                                  # 时间线
for x in range(34, 630, 16):
    d.line([(x, 626), (x, 636 if (x - 34) % 80 else 644)], fill="#4A4A4A", width=2)
import random as _r
rnd = _r.Random(3)
for i, col in enumerate((ACCENT, "#5B8DEF", "#6A665E")):
    x = 30
    while x < 600:
        w = rnd.randint(40, 130)
        d.rounded_rectangle((x, 652 + i * 40, min(632, x + w), 680 + i * 40), radius=6, fill=col)
        x += w + rnd.randint(4, 20)
d.line([(380, 620), (380, 772)], fill="#FF4D4D", width=4)
d.rounded_rectangle((664, 104, 1212, 772), radius=18, fill="#1E1E1E")                              # 聊天栏
d.ellipse((686, 122, 734, 170), fill=ACCENT)
d.text((750, 124), "AI 剪辑助手", font=bold(36), fill=LIGHT)
d.line([(664, 190), (1212, 190)], fill="#2E2E2E", width=3)
d.rounded_rectangle((684, 692, 1192, 756), radius=32, fill="#2A2A2A")
d.text((712, 706), "说点什么…", font=font(34), fill="#6A665E")
im.save(OUT / "chatui.png")

# 五版“改好了”的图：每版都有新毛病
base = Image.open(OUT / "clip0.jpg").convert("RGB").resize((640, 360))
def pv(n, draw):
    im = base.copy()
    draw(im, ImageDraw.Draw(im))
    im.save(OUT / f"pv{n}.png")
def v1(im, d):
    d.rectangle((0, 120, 640, 210), fill="#FFFFFF"); d.text((40, 130), "字幕字幕字幕字幕字幕", font=bold(60), fill="#111111")
def v2(im, d):
    d.rectangle((0, 290, 640, 350), fill="#FFFFFF"); d.text((120, 298), "字幕字幕字幕字幕", font=bold(44), fill="#111111")
    d.text((16, 12), "标题", font=bold(18), fill="#FFFFFF")
def v3(im, d):
    d.rectangle((0, 0, 640, 110), fill="#B517C9"); d.text((30, 10), "超大标题！！", font=bold(84), fill="#3CFF6B")
    d.rectangle((0, 290, 640, 350), fill="#FFFFFF"); d.text((120, 298), "字幕字幕字幕字幕", font=bold(44), fill="#111111")
def v4(im, d):
    d.rectangle((0, 0, 640, 100), fill="#111111"); d.text((30, 8), "超大标题！！", font=bold(76), fill=ACCENT)
    for (x, y, c) in ((40, 130, "#FF4D4D"), (470, 120, "#5B8DEF"), (60, 230, "#3CFF6B"), (480, 220, "#FF4F9A"), (270, 170, ACCENT)):
        d.rounded_rectangle((x, y, x + 130, y + 70), radius=14, fill=c)
def v5(im, d):
    d.rectangle((0, 0, 640, 360), fill="#111111")
    for k in range(6):
        d.rounded_rectangle((20 + k % 3 * 205, 30 + k // 3 * 160, 205 + k % 3 * 205, 170 + k // 3 * 160), radius=10, outline="#6A665E", width=6)
    d.text((150, 130), "灰黑框格 ×6", font=bold(56), fill="#8C877C")
for n, fn in enumerate((v1, v2, v3, v4, v5), 1):
    pv(n, fn)

# —— 桌上的故事：手机锁屏（时间在跳、外卖通知、最后又来一条评论）、导出界面、结尾 ——
def lock(name, clock, notif=None):
    im = Image.new("RGB", (400, 840), "#161616")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((140, 22, 260, 50), radius=14, fill="#000000")
    f = bold(120)
    w = f.getbbox(clock)[2]
    d.text(((400 - w) / 2, 110), clock, font=f, fill=LIGHT)
    if notif:
        icon, t1, t2 = notif
        d.rounded_rectangle((24, 330, 376, 470), radius=26, fill="#2A2A2A")
        d.rounded_rectangle((42, 352, 106, 416), radius=16, fill=icon)
        d.text((122, 348), t1, font=bold(40), fill=LIGHT)
        d.text((122, 404), t2, font=bold(26), fill="#8C877C")
    im.save(OUT / name)


for t in ("14:00", "15:20", "16:40", "17:50", "18:30"):
    lock(f"lock_{t.replace(':', '')}.png", t)
lock("lock_waimai.png", "19:40", (ACCENT, "外卖已送达", "已放门口，请尽快取餐"))
lock("lock_new.png", "18:47", ("#FF4D4D", "新评论", "全都是 AI 自动剪的吗？"))

im = Image.new("RGB", (1232, 792), SCREEN)
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1232, 84), fill=HEAD)
for i, c in enumerate((ACCENT, "#444444", "#444444")):
    d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
d.text((180, 20), "Vibe motion", font=font(40), fill="#8C877C")
f = bold(84)
d.text(((1232 - f.getbbox("导出中…")[2]) / 2, 250), "导出中…", font=f, fill=LIGHT)
d.rounded_rectangle((166, 430, 1066, 474), radius=22, fill="#2E2E2E")
im.save(OUT / "export.png")
lines_img(["4 小时 47 分"], 64, LIGHT, "t447.png")

# —— 结尾：她平静的那一句、关注页、光标 ——
chat_bubble("算了，就这么地吧，出片吧", "me_ok.png", ACCENT, INK)
for k, (label, fill, ink) in enumerate((("＋ 关注", ACCENT, INK), ("已关注 ✓", "#2E2E2E", LIGHT))):
    im = Image.new("RGB", (1232, 792), SCREEN)
    d = ImageDraw.Draw(im)
    f = bold(190)
    d.text(((1232 - f.getbbox("关注一下")[2]) / 2, 150), "关注一下", font=f, fill=ACCENT)
    d.rounded_rectangle((396, 460, 836, 600), radius=70, fill=fill)
    f = bold(76)
    d.text(((1232 - f.getbbox(label)[2]) / 2, 482), label, font=f, fill=ink)
    im.save(OUT / f"follow{k}.png")
im = Image.new("RGBA", (160, 220), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
arrow = [(10, 8), (10, 178), (52, 140), (82, 208), (112, 194), (82, 128), (140, 128)]
d.polygon(arrow, fill="#FFFFFF")
d.line(arrow + [arrow[0]], fill="#0E0E0E", width=10, joint="curve")
im.save(OUT / "cursor.png")

# —— 拉扯：预览放大当主角，她圈问题，AI 当场改、每次都改过头 ——
im = Image.new("RGBA", (1232, 792), SCREEN)
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1232, 84), fill=HEAD)
for i, c in enumerate((ACCENT, "#444444", "#444444")):
    d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
d.text((180, 20), "Vibe motion", font=font(40), fill="#8C877C")
d.rounded_rectangle((126, 92, 1106, 640), radius=18, fill="#2E2E2E")
d.rounded_rectangle((136, 100, 1096, 632), radius=10, fill=(0, 0, 0, 0))          # 预览窗是个洞，后面的图层从洞里露出来
d.rounded_rectangle((20, 652, 1212, 778), radius=24, fill="#1E1E1E")                # 聊天条
im.save(OUT / "chatui2.png")
clip = Image.open(OUT / "clip0.jpg").convert("RGB").resize((960, 540))
clip.save(OUT / "pvb.png")
rb = Image.new("RGB", (960, 540))
dr = ImageDraw.Draw(rb)
for k, c in enumerate(("#FF2D2D", "#FF9500", "#FFE600", "#3CFF6B", "#22D3FF", "#7A4DFF", "#FF4FD8")):
    dr.rectangle((k * 138, 0, (k + 1) * 138, 540), fill=c)
Image.blend(clip, rb, 0.6).save(OUT / "pvr.png")
im = Image.new("RGB", (960, 104), "#FFFFFF")
f = bold(66)
t = "这是一行字幕这是一行字幕"
ImageDraw.Draw(im).text(((960 - f.getbbox(t)[2]) / 2, 12), t, font=f, fill="#111111")
im.save(OUT / "sub.png")
im = Image.new("RGBA", (360, 180), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 359, 179), radius=30, fill="#111111")
f = bold(120)
d.text(((360 - f.getbbox("标题")[2]) / 2, 14), "标题", font=f, fill=ACCENT)
im.save(OUT / "ttl.png")


def mark(name, size, strokes):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for width, col in ((44, INK), (26, ACCENT)):
        for kind, pts in strokes:
            if kind == "line":
                d.line(pts, fill=col, width=width, joint="curve")
                for x, y in pts:
                    d.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=col)
            else:
                d.ellipse(pts, outline=col, width=width)
    im.save(OUT / name)


mark("m_down.png", (240, 320), [("line", [(120, 30), (120, 280)]), ("line", [(40, 200), (120, 286), (200, 200)])])
mark("m_up.png", (240, 320), [("line", [(120, 290), (120, 40)]), ("line", [(40, 120), (120, 34), (200, 120)])])
mark("m_x.png", (320, 320), [("line", [(40, 40), (280, 280)]), ("line", [(280, 40), (40, 280)])])
mark("m_o.png", (460, 280), [("ell", (24, 24, 436, 256))])
TUG_AI = ["改好了，你看行不行？", "挪好了 ✓", "挪回来了 ✓", "放大了 ✓", "缩小了 ✓", "又放大了 ✓", "换好了 ✓"]
TUG_ME = ["字幕挡脸了，往下挪", "字幕没了！往上", "标题太小，放大", "太大了！", "看不见了！！", "颜色太土"]
for i, t in enumerate(TUG_AI):
    chat_bubble(t, f"tai{i}.png", "#3A3A3A", LIGHT)
for i, t in enumerate(TUG_ME):
    chat_bubble(t, f"tme{i}.png", ACCENT, INK)

# —— 「你以为的」结尾：DONE → 发社媒 → 点赞暴涨 ——
import math as _m
DIM = "#8C877C"


def _brackets(d, box, n=90, w=9, fill=ACCENT):
    x0, y0, x1, y1 = box
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.rectangle((min(cx, cx + sx * n), min(cy, cy + sy * w), max(cx, cx + sx * n), max(cy, cy + sy * w)), fill=fill)
        d.rectangle((min(cx, cx + sx * w), min(cy, cy + sy * n), max(cx, cx + sx * w), max(cy, cy + sy * n)), fill=fill)


# DONE 整屏（也是之后抖音页里的视频封面）：HUD 取景框 + 大字 + 满格进度
im = Image.new("RGB", (1232, 792), SCREEN)
d = ImageDraw.Draw(im)
_brackets(d, (56, 56, 1176, 736))
f = bold(34)
d.text((96, 84), "RENDER COMPLETE", font=f, fill=DIM)
tw = f.getbbox("100%")[2]
d.text((1136 - tw, 84), "100%", font=f, fill=ACCENT)
f = bold(300)
d.text(((1232 - f.getbbox("DONE")[2]) / 2, 170), "DONE", font=f, fill=ACCENT)
for i in range(24):                                     # 满格进度条
    d.rectangle((236 + i * 32, 520, 236 + i * 32 + 22, 548), fill=ACCENT)
f = bold(52)
tt = "用时 3 秒 · 一句话出片"
d.text(((1232 - f.getbbox(tt)[2]) / 2, 600), tt, font=f, fill="#F4F1EA")
im.save(OUT / "done_big.png")

# 发布以后封面换成「精品成片」的一帧：人物剪影 + HUD 环 + 大标题 + 字幕条（环和音柱在 scene 里另外做成会动的）
im = Image.new("RGB", (1232, 792), "#101010")
d = ImageDraw.Draw(im)
for gx in range(0, 1232, 77):
    d.line([(gx, 0), (gx, 792)], fill="#1B1B1B", width=2)
for gy in range(0, 792, 77):
    d.line([(0, gy), (1232, gy)], fill="#1B1B1B", width=2)
d.ellipse((330 - 250, 330 - 250, 330 + 250, 330 + 250), fill="#1E1A0C")
d.ellipse((330 - 105, 300 - 105, 330 + 105, 300 + 105), fill="#F4F1EA")                      # 头
d.rounded_rectangle((330 - 215, 440, 330 + 215, 900), radius=150, fill="#F4F1EA")             # 肩
_brackets(d, (36, 36, 1196, 756), n=70, w=8)
f = bold(150)
d.text((640, 150), "高端", font=f, fill=ACCENT)
d.text((640, 310), "大气", font=f, fill="#F4F1EA")
d.rounded_rectangle((640, 492, 1130, 572), radius=14, fill=ACCENT)
f = bold(54)
d.text((664, 502), "上档次 · 4K 60 帧", font=f, fill=INK)
d.rounded_rectangle((250, 640, 982, 720), radius=18, fill="#000000")                          # 字幕条
f = bold(50)
tt = "一句话，直接出精品"
d.text((616 - f.getbbox(tt)[2] / 2, 652), tt, font=f, fill="#F4F1EA")
for sx, sy, r in ((590, 120, 26), (1150, 420, 20), (110, 560, 18)):                             # 小星星
    d.polygon([(sx, sy - r), (sx + r * 0.28, sy - r * 0.28), (sx + r, sy), (sx + r * 0.28, sy + r * 0.28), (sx, sy + r), (sx - r * 0.28, sy + r * 0.28), (sx - r, sy), (sx - r * 0.28, sy - r * 0.28)], fill=ACCENT)
im.save(OUT / "fine.png")

# HUD 生成过程（代替「思考中」转圈）：取景框、两圈刻度环、进度数字、四个打勾、「精品」章
im = Image.new("RGBA", (1232, 792), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
_brackets(d, (40, 112, 1192, 760), n=70, w=7)
for gx in range(154, 1232, 154):
    for gy in range(190, 760, 114):
        d.line([(gx - 7, gy), (gx + 7, gy)], fill="#3A3A3A", width=2)
        d.line([(gx, gy - 7), (gx, gy + 7)], fill="#3A3A3A", width=2)
f = bold(26)
d.text((70, 128), "VIBE MOTION  //  AUTO EDIT", font=f, fill=DIM)
tw = f.getbbox("REC  00:03")[2]
d.ellipse((1162 - tw - 34, 716, 1162 - tw - 14, 736), fill="#FF4D4D")
d.text((1162 - tw, 712), "REC  00:03", font=f, fill=DIM)
im.save(OUT / "hud_frame.png")

im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
for i in range(72):
    a = i * _m.tau / 72
    r0 = 262 if i % 6 else 248
    d.line([(300 + r0 * _m.cos(a), 300 + r0 * _m.sin(a)), (300 + 290 * _m.cos(a), 300 + 290 * _m.sin(a))], fill=ACCENT if i % 6 == 0 else "#6E5A1A", width=5 if i % 6 == 0 else 3)
im.save(OUT / "hud_ring_a.png")
im = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((300 - 212, 300 - 212, 300 + 212, 300 + 212), outline="#3A3A3A", width=3)
for a0 in (0, 120, 240):
    d.arc((300 - 236, 300 - 236, 300 + 236, 300 + 236), a0, a0 + 78, fill=ACCENT, width=12)
    d.arc((300 - 236, 300 - 236, 300 + 236, 300 + 236), a0 + 90, a0 + 104, fill="#F4F1EA", width=12)
im.save(OUT / "hud_ring_b.png")
HUD_PCT = [3, 9, 17, 26, 34, 45, 53, 62, 71, 80, 88, 95, 99]
for k, p in enumerate(HUD_PCT):
    im = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc((30, 30, 390, 390), 0, 360, fill="#2E2E2E", width=30)
    d.arc((30, 30, 390, 390), -90, -90 + 3.6 * p, fill=ACCENT, width=30)
    f = bold(120)
    tt = f"{p}%"
    bb = f.getbbox(tt)
    d.text((210 - (bb[0] + bb[2]) / 2, 210 - (bb[1] + bb[3]) / 2), tt, font=f, fill="#F4F1EA")
    im.save(OUT / f"hud_pct{k}.png")
for i, tt in enumerate(["画质 4K", "节奏卡点", "高级质感", "爆款预定"]):
    f = bold(54)
    im = Image.new("RGBA", (f.getbbox(tt)[2] + 110, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 12, 64, 72), radius=12, fill=ACCENT)
    d.line([(17, 43), (30, 57), (52, 27)], fill=INK, width=9, joint="curve")
    d.text((88, 12), tt, font=f, fill="#F4F1EA")
    im.save(OUT / f"hud_ck{i}.png")
im = Image.new("RGBA", (360, 360), (0, 0, 0, 0))             # 「精品」章：白色锯齿圆章，略歪
d = ImageDraw.Draw(im)
pts = [(180 + (170 if j % 2 else 148) * _m.cos(j * _m.tau / 48), 180 + (170 if j % 2 else 148) * _m.sin(j * _m.tau / 48)) for j in range(48)]
d.polygon(pts, fill="#F4F1EA")
d.ellipse((180 - 128, 180 - 128, 180 + 128, 180 + 128), outline=INK, width=6)
f = bold(112)
bb = f.getbbox("精品")
d.text((180 - (bb[0] + bb[2]) / 2, 180 - (bb[1] + bb[3]) / 2), "精品", font=f, fill=INK)
im.rotate(12, resample=Image.BICUBIC).save(OUT / "hud_badge.png")


def heart_pts(cx, cy, r):
    import math as _m
    return [(cx + r * 16 * _m.sin(a) ** 3 / 17, cy - r * (13 * _m.cos(a) - 5 * _m.cos(2 * a) - 2 * _m.cos(3 * a) - _m.cos(4 * a)) / 17)
            for a in [i * 2 * _m.pi / 60 for i in range(60)]]


def post(name, count=None):
    im = Image.new("RGB", (400, 840), "#161616")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((140, 22, 260, 50), radius=14, fill="#000000")
    d.rounded_rectangle((30, 90, 370, 300), radius=22, fill="#0A0A0A", outline="#2E2E2E", width=3)     # 视频封面
    f = bold(84)
    d.text(((400 - f.getbbox("DONE")[2]) / 2, 140), "DONE", font=f, fill=ACCENT)
    for k, w in enumerate((300, 220)):
        d.rounded_rectangle((30, 330 + k * 34, 30 + w, 348 + k * 34), radius=9, fill="#3A3A3A")
    if count is None:
        d.rounded_rectangle((50, 660, 350, 770), radius=55, fill=ACCENT)
        f = bold(64)
        d.text(((400 - f.getbbox("发布")[2]) / 2, 678), "发布", font=f, fill=INK)
    else:
        d.polygon(heart_pts(200, 500, 90), fill="#FF4D4D")
        f = bold(110 if len(count) < 5 else 92 if len(count) < 6 else 80)
        d.text(((400 - f.getbbox(count)[2]) / 2, 620), count, font=f, fill=LIGHT)
    im.save(OUT / name)


post("post0.png")
for k, c in enumerate(("1", "328", "2.6万", "100万+", "500万+", "1000万+"), 1):
    post(f"post{k}.png", c)

# —— 「你以为的」v7：一句话发出去 → AI「收到」→ 转两圈 → DONE → 电脑上发抖音 → 点赞 ——
chat_bubble(PROMPT, "c_me.png", ACCENT, INK, 52)
chat_bubble("收到！", "c_ai.png", "#FFFFFF", INK, 72)
f = bold(64)
im = Image.new("RGBA", (f.getbbox("思考中…")[2] + 72 + 90, 120), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, im.width - 1, 119), radius=34, fill="#FFFFFF")
d.text((36 + 90, 20), "思考中…", font=f, fill=INK)
im.save(OUT / "c_think.png")
im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))            # 转圈：缺一段的圆环
d = ImageDraw.Draw(im)
d.arc((16, 16, 144, 144), 0, 360, fill="#D9D4C8", width=22)
d.arc((16, 16, 144, 144), -90, 20, fill=INK, width=22)
im.save(OUT / "spin.png")


def douyin(name, count=None, red=True, pressed=False):
    im = Image.new("RGB", (1232, 792), SCREEN)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1232, 84), fill=HEAD)
    for i, c in enumerate((ACCENT, "#444444", "#444444")):
        d.ellipse((30 + i * 44, 28, 58 + i * 44, 56), fill=c)
    d.text((180, 20), "抖音 · 发布作品" if count is None else "抖音 · 我的作品", font=font(40), fill="#8C877C")
    d.rounded_rectangle((48, 138, 712, 572), radius=22, fill="#0A0A0A", outline="#3A3A3A", width=4)      # 视频（DONE 那张会缩进这里）
    for k, w in enumerate((520, 380)):
        d.rounded_rectangle((56, 620 + k * 50, 56 + w, 646 + k * 50), radius=13, fill="#3A3A3A")
    if count is None:
        for k, w in enumerate((400, 330, 240)):
            d.rounded_rectangle((770, 170 + k * 60, 770 + w, 200 + k * 60), radius=15, fill="#3A3A3A")
        if pressed:                                     # 按下去：按钮缩一圈、变白
            d.rounded_rectangle((800, 450, 1140, 570), radius=60, fill="#FFFFFF")
            f = bold(74)
            d.text((970 - f.getbbox("发布")[2] / 2, 464), "发布", font=f, fill=INK)
        else:
            d.rounded_rectangle((780, 440, 1160, 580), radius=70, fill=ACCENT)
            f = bold(84)
            d.text((970 - f.getbbox("发布")[2] / 2, 458), "发布", font=f, fill=INK)
    else:
        d.polygon(heart_pts(970, 300, 125), fill="#FF4D4D" if red else "#4A4A4A")
        f = bold(150 if len(count) < 4 else 118)
        d.text((970 - f.getbbox(count)[2] / 2, 450), count, font=f, fill=LIGHT)
    im.save(OUT / name)


douyin("dyup.png")
# 结尾：输入框里一段一段打出来；最后一张 = 抠像 +「这就是 Vibe Motion」+ 点击关注
for k, t in enumerate(("算了，", "算了，就这么地吧，", "算了，就这么地吧，出片吧"), 1):
    im = Image.new("RGBA", (1016, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 1015, 127), radius=64, fill="#2A2A2A")
    f = font(68)
    d.text((56, 26), t, font=f, fill=LIGHT)
    x = 56 + f.getbbox(t)[2] + 10
    d.rectangle((x, 24, x + 8, 104), fill=ACCENT)          # 光标
    im.save(OUT / f"type{k}.png")
lines_img(["这就是"], 110, LIGHT, "fin_a.png")
lines_img(["我的AI剪辑"], 170, ACCENT, "fin_b.png")
for k, (label, fill, ink) in enumerate((("点击关注", ACCENT, INK), ("已关注 ✓", "#3A3A3A", LIGHT))):
    f = bold(88)
    im = Image.new("RGBA", (520, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 519, 149), radius=75, fill=fill)
    d.text(((520 - f.getbbox(label)[2]) / 2, 22), label, font=f, fill=ink)
    im.save(OUT / f"fin_btn{k}.png")
# 窗外：太阳、月亮
im = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
ImageDraw.Draw(im).ellipse((10, 10, 290, 290), fill=ACCENT)
im.save(OUT / "sun.png")
im = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((10, 10, 290, 290), fill="#FFFFFF")
d.ellipse((90, -20, 370, 250), fill=(0, 0, 0, 0))
im.save(OUT / "moon.png")
# 现实的开头：「思考中…」一直转，旁边的用时一跳一跳
for k, t in enumerate(("1 分钟", "10 分钟", "1 小时", "3 小时")):
    lines_img([t], 84, "#FFFFFF", f"tm{k}.png")
# 转场：评论区一问一答，她回的「Vibe motion」留下来变成标题
chat_bubble("博主，这是怎么做的？", "cm_ask.png", "#FFFFFF", INK, 64)
chat_bubble("Vibe motion", "cm_vm.png", ACCENT, INK, 120)
lines_img(["实际的"], 170, ACCENT, "t_real.png")
lines_img(["be like"], 170, ACCENT, "t_belike.png")
douyin("dyup_p.png", pressed=True)
im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))            # 点击的波纹圈
ImageDraw.Draw(im).ellipse((14, 14, 386, 386), outline="#FFFFFF", width=20)
im.save(OUT / "ring.png")
for k, c in enumerate(("0", "328", "2.6万", "100万+")):
    douyin(f"dy{k}.png", c, red=k > 0)
print("ok", len(SAY))

# ============ v9（2026-12-08）：评论区像抖音、拉扯段以对话为主角（不放真人）、逐字打字 ============
def bubble(text, name, fill, ink, size, tail):
    """圆角带小尾巴的对话框，800 px/m。tail: 'l' 左下 / 'r' 右下 / None"""
    f = bold(size)
    w = f.getbbox(text)[2]
    H0 = size + 64
    im = Image.new("RGBA", (w + 96, H0 + 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, H0 - 1), radius=44, fill=fill)
    if tail == "r":
        d.polygon([(im.width - 110, H0 - 4), (im.width - 46, H0 + 24), (im.width - 50, H0 - 4)], fill=fill)
    elif tail == "l":
        d.polygon([(110, H0 - 4), (46, H0 + 24), (50, H0 - 4)], fill=fill)
    d.text((48, 22), text, font=f, fill=ink)
    im.save(OUT / name)
    return im


def mock(draw):
    """AI 发来的那一版：一张示意图（灰色小人 + 标题 + 字幕），不用真人画面。880x496"""
    im = Image.new("RGB", (880, 496), "#2B2B2B")
    d = ImageDraw.Draw(im)
    d.ellipse((250, 330, 630, 760), fill="#555555")
    d.ellipse((350, 120, 530, 300), fill="#6E6E6E")
    draw(im, d)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 879, 495), radius=36, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle((2, 2, 877, 493), radius=36, outline="#FFFFFF", width=6)
    return out


def _sub(d, box, size, text="这是一行字幕"):
    d.rectangle(box, fill="#FFFFFF")
    f = bold(size)
    d.text(((box[0] + box[2] - f.getbbox(text)[2]) / 2, (box[1] + box[3]) / 2 - size * 0.62), text, font=f, fill="#111111")


def _ttl(d, box, size):
    d.rounded_rectangle(box, radius=max(4, size // 5), fill=ACCENT)
    if size >= 20:
        f = bold(size)
        d.text(((box[0] + box[2] - f.getbbox("标题")[2]) / 2, (box[1] + box[3]) / 2 - size * 0.62), "标题", font=f, fill=INK)


def _rainbow(im, d):
    for k, c in enumerate(("#FF2D2D", "#FF9500", "#FFE600", "#3CFF6B", "#22D3FF", "#7A4DFF", "#FF4FD8")):
        d.rectangle((k * 126, 0, (k + 1) * 126, 496), fill=c)
    d.ellipse((250, 330, 630, 760), fill="#FFFFFF")
    d.ellipse((350, 120, 530, 300), fill="#FFFFFF")


MOCKS = [
    lambda im, d: (_ttl(d, (700, 30, 850, 100), 44), _sub(d, (0, 150, 880, 270), 84)),                     # 第 1 版：字幕挡脸
    lambda im, d: (_ttl(d, (700, 30, 850, 100), 44), _sub(d, (0, 470, 880, 560), 60)),                     # 挪过头：字幕掉出画面
    lambda im, d: (_ttl(d, (700, 30, 850, 100), 44), _sub(d, (0, 110, 880, 210), 70), _sub(d, (0, 220, 880, 320), 70)),   # 加回来：两行都挡脸
    lambda im, d: (_ttl(d, (700, 30, 850, 100), 44), _sub(d, (400, 440, 480, 456), 10, "")),               # 缩小：小到看不见
    lambda im, d: (_sub(d, (0, 0, 880, 496), 250, "字幕字"),),                                              # 放大：字幕盖满
    lambda im, d: (_sub(d, (120, 400, 760, 470), 50), _ttl(d, (40, 30, 840, 380), 280)),                    # 标题放大：盖住人
    lambda im, d: (_sub(d, (120, 400, 760, 470), 50), _ttl(d, (820, 40, 834, 54), 8)),                      # 标题缩小：成了一个点
    lambda im, d: (_ttl(d, (-60, -40, 940, 540), 420),),                                                    # 又放大：只剩标题
    lambda im, d: (_rainbow(im, d), _sub(d, (120, 400, 760, 470), 50), _ttl(d, (640, 30, 850, 130), 70)),   # 换颜色：彩虹
    lambda im, d: (_ttl(d, (700, 30, 850, 100), 44), _sub(d, (0, 150, 880, 270), 84)),                     # 改回第 1 版
]
CHAT_AI = ["第 1 版，做好了！", "挪好了 ✓", "加回来了 ✓", "缩小了 ✓", "放大了 ✓",
           "放大了 ✓", "缩小了 ✓", "又放大了 ✓", "换了个颜色 ✓", "改回第 1 版了 ✓", "收到！", "已反思 ✓"]
CHAT_ME = ["字幕挡脸了", "字幕呢？？", "又挡脸了！", "看不清！",
           "标题太小", "太大了！", "看不见了！！", "？？？", "谁让你换颜色了",
           "改回去", "……", "不是这个", "重做", "不行"]
for i, t in enumerate(CHAT_AI):
    b = bubble(t, f"_tmp.png", "#FFFFFF", INK, 76, "l")
    if i < len(MOCKS):
        c = mock(MOCKS[i])
        im = Image.new("RGBA", (max(c.width, b.width), c.height + 28 + b.height), (0, 0, 0, 0))
        im.paste(c, (0, 0))
        im.paste(b, (0, c.height + 28))
    else:
        im = b
    im.save(OUT / f"ca{i}.png")
(OUT / "_tmp.png").unlink()
for i, t in enumerate(CHAT_ME):
    bubble(t, f"cm{i}.png", ACCENT, INK, 100, "r")
for i, t in enumerate(["收到 ✓", "正在修改…", "已反思 ✓"]):
    bubble(t, f"caf{i}.png", "#FFFFFF", INK, 76, "l")
bubble("算了，就这么地吧，出片吧", "me_ok.png", ACCENT, INK, 100, "r")
Image.open(OUT / "screen.png").crop((0, 0, 1232, 84)).save(OUT / "chat_head.png")

# 输入条（2.9m x 0.22m，800 px/m）：空的 + 一个字一个字打出来的 12 张
TYPED = "算了，就这么地吧，出片吧"
for k in range(len(TYPED) + 1):
    im = Image.new("RGBA", (2320, 176), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 2319, 175), radius=88, fill="#2A2A2A")
    d.ellipse((2320 - 160, 16, 2320 - 16, 160), fill=ACCENT if k else "#444444")
    d.line([(2232, 120), (2232, 56)], fill=INK, width=14)
    d.line([(2204, 86), (2232, 54), (2260, 86)], fill=INK, width=14, joint="curve")
    f = font(92)
    if k == 0:
        d.text((400, 36), "说点什么…", font=f, fill="#6A665E")
    else:
        t = TYPED[:k]
        d.text((400, 36), t, font=f, fill=LIGHT)
        x = 400 + f.getbbox(t)[2] + 12
        d.rectangle((x, 34, x + 10, 142), fill=ACCENT)
    im.save(OUT / f"bar{k}.png")

# 评论区（抖音那种从下面升起来的抽屉）：3.08m x 1.44m，400 px/m
im = Image.new("RGBA", (1232, 576), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 1231, 700), radius=44, fill="#242424")
d.rounded_rectangle((566, 16, 666, 26), radius=5, fill="#555555")
f = bold(34)
t = "1.2 万条评论"
d.text(((1232 - f.getbbox(t)[2]) / 2, 44), t, font=f, fill=LIGHT)
d.line([(1150, 50), (1178, 78)], fill="#8C877C", width=5)
d.line([(1178, 50), (1150, 78)], fill="#8C877C", width=5)
im.save(OUT / "cm_drawer.png")
# 第一条：别人的提问（头像 + 昵称 + 白字 + 时间/回复 + 小红心）
im = Image.new("RGBA", (1140, 190), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((0, 8, 84, 92), fill="#5B8DEF")
d.ellipse((26, 22, 58, 54), fill="#DCE7FF")
d.pieslice((12, 54, 72, 124), 180, 360, fill="#DCE7FF")
d.text((108, 0), "爱剪视频的小王", font=font(30), fill="#8C877C")
d.text((108, 42), "博主，这是怎么做的？", font=bold(64), fill="#FFFFFF")
d.text((108, 138), "2 分钟前 · 上海    回复", font=font(28), fill="#6A665E")
d.polygon(heart_pts(1070, 70, 26), outline="#8C877C", fill=None)
d.line(heart_pts(1070, 70, 26) + heart_pts(1070, 70, 26)[:1], fill="#8C877C", width=4)
d.text((1046, 104), "328", font=font(28), fill="#8C877C")
im.save(OUT / "cm_row1.png")
# 第二条：她（作者）的回复，回复内容就是那块黄色的「Vibe motion」
im = Image.new("RGBA", (560, 84), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.ellipse((0, 4, 72, 76), fill=ACCENT)
f = bold(40)
d.text((36 - f.getbbox("你")[2] / 2, 14), "你", font=f, fill=INK)
d.text((92, 18), "你的名字", font=font(30), fill="#8C877C")
x = 92 + font(30).getbbox("你的名字")[2] + 16
d.rounded_rectangle((x, 20, x + 70, 56), radius=8, fill="#FF4D4D")
d.text((x + 9, 22), "作者", font=bold(26), fill="#FFFFFF")
im.save(OUT / "cm_row2.png")
