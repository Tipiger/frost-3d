# 霜誓 · 手办试作 01

双击 Frost.html，左右拖动或用方向键切换 36 个预渲染角度。可离线单独使用。Frost.png、Back.png 和 Top.png 为 Cycles 静帧。

Frost.blend 在 Blender 4.5.3 中生成，按部件分 10 个集合，使用程序化材质。正面以图 2 为主，剑柄采用图 1 的棱锥尾。工程用于静态展示，未绑定、未按打印要求封闭网格。剑和头纱、头发有交叠，蕾丝、盾面与握持细节为简化造型。

## 从脚本重建

需 Python 3.11 和 bpy 4.5.3，本次配合 numpy 1.26.4。请在空文件夹运行，避免覆盖当前成品。以下命令分别生成工程及三张静帧、转台帧、离线预览。

```sh
python frost.py final
python frost.py spin
python viewer.py
```

脚本会重置当前 Blender 场景，建议通过独立的 Python 进程运行。
