# 键帽小剧场
键帽、台阶、小机器人的 3D 小剧场。样片：`起步/stage.mp4`。

1. 装依赖：`pip3 install numpy opencv-python pillow`，还要 ffmpeg。
2. 试跑 1 秒：`python3 起步/出片.py --width 640 --seconds 1 --out 试片.mp4`
3. 换字：改 `起步/内容.json`（每一项有字数上限，超了会提示）
4. 换颜色：`--palette 风格/薄荷与橘.json`，或照着它自己写一份
5. 出整段：`python3 起步/出片.py --width 1920 --out 成片.mp4`

`节拍卡/` 讲了三段动作是怎么设计的，想学手法先看它。自带的 `vendor/` 只支持 M 系列芯片的 Mac 加 Python 3.9；别的电脑或别的 Python 版本，多装一个：`pip3 install moderngl`。
