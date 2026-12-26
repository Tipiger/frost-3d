# 霜誓 04 · 可复现构建

成品可以直接打开。以下步骤用于从源代码重建。请在项目根目录使用独立 Python 进程，构建器会在该进程中重置场景。

本次使用 Python 3.11、bpy 4.5.3 和 NumPy 1.26.4。主工程和分件构建无需 JavaScript 工具。下面的命令将结果放在新的 `rebuild` 目录。

```sh
python frost.py rebuild --render --threads 8
```

省略 `--render` 只构建工程。已有工程时可以用 `python frost.py rebuild --render-only --threads 8` 重新渲染。每次保存后，`check.py` 会重开工程，切换剑尾并检查分件变换。以下命令可单独复查。

```sh
python craft/check.py Frost.blend
python craft/check.py Parts/02-Sword.blend blade
```

## 重新打包网页

需要支持 C++17 的编译器、Node.js、Three.js 0.180.0 和 esbuild 0.25.10。图片预览在 macOS 使用系统 sips 编码。用独立目录安装构建依赖，可避免 npm 找到父目录的项目。使用已有依赖目录时，直接把对应路径传给 `--modules`。

```sh
mkdir -p rebuild/web-deps
cp craft/package.json rebuild/web-deps/package.json
npm install --prefix "$PWD/rebuild/web-deps" --no-audit --no-fund
python viewer.py rebuild --modules rebuild/web-deps/node_modules --threads 4
```

`payload.py` 提取控制器、分材质的三角网格、分裂法线和面部顶点色。精雕数据来自总装，流畅网格按较低采样率重建。顶点坐标以 32 位浮点数保存，按字节重排和无损压缩。`ambient.cpp` 为各个控制组计算局部遮蔽，网页可在离线环境渲染。浏览器中的 GLB 保留控制层级，程序化着色网络保留在原生工程。

## 修改入口

| 文件 | 调整范围 |
| --- | --- |
| `layout.py`、`scene.py` | 转轴、相机、灯光 |
| `portrait.py`、`sculpt.py` | 脸、眼睛、口腔、手足 |
| `locks.py`、`headpiece.py`、`filigree.py` | 分缝、发束、花冠、头纱与银饰 |
| `costume.py` | 婚纱、衣袖和裙摆刺绣 |
| `blade.py` | 贯穿大剑与两套剑尾 |
| `rampart.py`、`stone.py`、`plinth.py` | 石盾、凿痕与分块地台 |
| `rime.py` | 冰晶曲线、切面、分叉和冲击核 |
| `core.py`、`palette.py` | 网格工具与材质 |
| `build.py`、`pack.py`、`plates.py`、`extras.py` | 总装、分件、机位及渲染 |
| `studio.html`、`viewer.js`、`webglb.js` | 离线三维界面、布局与模型导出 |

后续调整应保留大剑贯穿头部的造型。两种剑尾只切换末端，人物、剑、盾、冰晶和地台维持独立控制。
