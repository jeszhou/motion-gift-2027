"""平涂3D 起步：用 ../engine/ 里原样冻结的两份原片脚本出片，这一期要换的东西只写在 内容.py 里。

    python3 跑.py tex                                         # 出贴图 → 本目录 texh/
    /opt/homebrew/bin/blender -b -P 跑.py -- scene --pal A黑黄经典 --draft --still 300,700
    /opt/homebrew/bin/blender -b -P 跑.py -- scene --pal A黑黄经典   # 整片 1080 → 本目录 frames_h/

怎么换内容：内容.py 里写 {常量名: 新值}。跑的时候把 engine 脚本里「顶格写的那一行赋值」换成新值，
其余一个字不动。值只能是数字、文字、列表、元组、字典；
要写 Vector(...) 这类式子，就写成字符串并以「式:」开头，比如 "式:Vector((2.75, 0.95, 0))"。
"""
import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "engine"
FILES = {"tex": "make_tex_h.py", "scene": "scene_h.py"}
SECTION = {"tex": "贴图", "scene": "画面"}
# 原片的符号字体放在别的工程里（相对路径），这里换成绝对路径，包挪到哪都能跑
DEFAULTS = {"tex": {"SYM": str(HERE.parent / "fonts/SarasaUiSC-Bold.ttf")}}


def value_node(v):
    if isinstance(v, str) and v.startswith("式:"):
        return ast.parse(v[2:], mode="eval").body
    return ast.parse(repr(v), mode="eval").body


def patch(tree, over):
    hit = set()
    for st in tree.body:
        if not isinstance(st, ast.Assign) or len(st.targets) != 1:
            continue
        t = st.targets[0]
        if isinstance(t, ast.Name) and t.id in over:
            st.value = value_node(over[t.id])
            hit.add(t.id)
        elif isinstance(t, ast.Tuple) and isinstance(st.value, ast.Tuple) and len(t.elts) == len(st.value.elts):
            for i, e in enumerate(t.elts):
                if isinstance(e, ast.Name) and e.id in over:
                    st.value.elts[i] = value_node(over[e.id])
                    hit.add(e.id)
    miss = set(over) - hit
    if miss:
        sys.exit(f"内容.py 里这些名字在 engine 脚本里找不到顶格赋值：{sorted(miss)}")
    return ast.fix_missing_locations(tree)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if not argv or argv[0] not in FILES:
        sys.exit(__doc__)
    mode, rest = argv[0], argv[1:]
    sys.argv = [sys.argv[0], "--", *rest]             # 原片脚本自己解析 -- 后面的参数
    ns = {}
    exec((HERE / "内容.py").read_text(encoding="utf-8"), ns)
    over = {**DEFAULTS.get(mode, {}), **ns.get(SECTION[mode], {})}
    clip = HERE / "texh" / "clip0.jpg"
    if mode == "tex" and not clip.exists():           # 原片这张是往期口播截图，只进了旧版拉扯段的几张贴图（成片里没上画面），这里放灰色占位
        from PIL import Image
        clip.parent.mkdir(exist_ok=True)
        Image.new("RGB", (960, 540), "#3A3A3A").save(clip)
    if mode == "scene" and not (HERE / "texh" / "person.png").exists():
        print("⚠️  texh/person.png 没有：结尾贴纸人像要自己放一张抠好的人像（透明底 PNG），见 README「贴纸人像」")
    src = ENGINE / FILES[mode]
    tree = patch(ast.parse(src.read_text(encoding="utf-8")), over)
    # __file__ 指到本目录：原片脚本里的 texh/、frames_h/、stills_h/、mix.wav 都落在这里，不写进 engine/
    g = {"__name__": "__main__", "__file__": str(HERE / FILES[mode])}
    exec(compile(tree, str(src), "exec"), g)


main()
