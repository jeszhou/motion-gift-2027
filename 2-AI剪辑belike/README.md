# AI 剪辑 be like
黑黄平涂 3D 短片，39 秒，1080P。样片：`起步/stage.mp4`（无声）。

1. 改内容：只动 `起步/内容.py`，每一项旁边都写了是什么。
2. 出贴图：`cd 起步 && python3 跑.py tex`（要装 Pillow：`pip3 install pillow`）
3. 先看几张静帧：`blender -b -P 跑.py -- scene --pal A黑黄经典 --draft --still 300,700`
4. 出整片：`blender -b -P 跑.py -- scene --pal A黑黄经典`，画面在 `起步/frames_h/`
5. 合成视频：`ffmpeg -framerate 24 -i frames_h/%04d.png -pix_fmt yuv420p 成片.mp4`（文件名以实际生成的为准）

`起步/texh/person.png` 是占位人像，换成你自己的抠像。`engine/` 里是动画本体，想改动作再动它。
