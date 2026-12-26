# 湖边山谷

![秋夜木屋](pictures/秋夜木屋.png)

**在线打开：<https://kslkey18-alt.github.io/lake-valley/>**（往下滑先走一圈；直接进作品是 [play.html](https://kslkey18-alt.github.io/lake-valley/play.html)，要下载约 28 MB）

**安卓安装包：[Releases](https://github.com/kslkey18-alt/lake-valley/releases/latest)**（约 26 MB，Android 7 以上，不联网、不要任何权限）。下载后从手机的「文件管理」里安装；如果存下来的名字变成 `.bin`，改回 `.apk` 就能装。画面用 Vulkan 和硬件光线追踪来画，手机不支持时自动换成普通 Vulkan 或网页引擎。还没有在真手机上量过帧率和发热。

| | |
|---|---|
| ![瀑布和水潭](pictures/瀑布和水潭.jpg) | ![秋天湖岸](pictures/秋天湖岸.png) |
| ![冬日松林](pictures/冬日松林.png) | ![夜里篝火](pictures/夜里篝火.png) |

第一人称漫步的风景场景：640 米见方的湖谷，约 1.3 公里环形步道，11 处可去的地方，10 个能坐的位置。网页自己写的 WebGL 2 引擎，没有用外部模型、贴图、录音或三维库，全部由这里的代码生成。

## 怎么改
- 页面与引擎：`play.html`、`style.css`、`js/`（不打包、不压缩，直接改）。
- 开场页：根目录的 `index.html` 和 `intro/`。里面的画面都是用作品自己的引擎拍的，每张带着远近，滑动时镜头在相邻两张之间往前走（`intro/walk.js`）。
- 模型、贴图、地形：`tools/`（Python），结果写进 `data/`，中间文件在 `build/`（没有存在这里，要重新生成）。顺序：
  1. 地形：`terrain.py`，另存一份为 `build/terrain_v1.npz`，再跑 `bed.py`（河床、水潭、崖边）→ `place.py`（树的位置）。
  2. 树叶和树：`leaves.py`（单片叶子）→ `foliage_tex.py`（枝条图和 `twigs.pkl`）→ `rebuild_trees.sh`。
  3. 贴图：`ground_tex.py <名字>`、`craft_tex.py <名字>` 各画一层，不带名字则合成一张。
  4. 模型和摆放：`assemble.py`（木屋在 `cabin.py`，屋里用品在 `homeware.py`，营地、桥、船、花草在 `props.py`，崖壁在 `cliff.py`）。
  5. 水：`water.py 95`（浅水方程算到稳定，约 1 分半钟）→ `current.py`（水位、流速、泡沫，瀑布水滴的轨迹）。
  6. `pack.py` → `node verify/bake_imp.mjs`（远树的八面图，只有树变了才要）→ 再 `pack.py`。
- 看效果：`sh verify/tour.sh out.jpg 列数 帧数 宽 高 "x,+1.62,z,朝向,俯仰 hour=11 season=autumn" …`；`tools/compare.py` 拼前后对比图。
- 安卓包：`app/build.sh`（2.0 版）。画面由 `native/` 里的 C 引擎用 Vulkan 画在下层，按钮和世界的运转仍是网页，盖在上层，每帧把一串数字交给下层。
  - 着色器只有一份：改 `js/glsl_*.js` 后跑 `node native/shaders.mjs` 转成 Vulkan 格式；改了 `data/` 就再跑 `node native/scene.mjs`（场景表）和 `node native/images.mjs`（只给电脑上测试用的原图）。硬件光追的两个函数在 `native/rt_hw.glsl`。
  - `native/app.c` 是窗口、画图线程和 Java 的接口；`Engine.java` 记住哪种画法在这台手机上行得通：硬件光追 → 普通 Vulkan → 网页引擎，打不开或崩溃就退一级，用户也能在「画面」里自己选。
  - `native/android.sh` 用 clang 和 lld 直接编出手机的库，不需要 NDK（要用的声明在 `native/ndk/`）。
- 发布：把 `play.html`、`style.css`、`title.woff2`、`poster.jpg`、`js/`、`data/`、`licenses/` 一起发布；要带开场页就再加上 `index.html` 和 `intro/`。推到 `main` 后 GitHub Pages 会自动更新。安装包放 Releases，不进仓库。

## 哪些是真的光线追踪
在着色器里逐像素发射光线，走 128×128 的网格，碰撞树木（枝叶密度体）、房屋和岩石（三角形 BVH）、地形（高度场）：太阳和月亮的阴影、环境遮蔽、最近一盏灯的影子、湖面水洼溪流的倒影、间接光探针。
水面：溪流和瀑布的形状由浅水方程和自由落体轨迹事先算好，运行时水位固定，流动、泡沫和人踩出的水纹是实时的。
不是光线追踪的：草叶和小花自身的影子只用屏幕空间短射线；远处树木的影子取自预先追踪的日照图；云是体积光线步进；倒影里的远山来自一张实时更新的全景；雾和光束是采样日照图得到的。

## 检查
`verify/t_app.mjs`：网页在 app 里时和手机的全部往来；`verify/vk_cmp.sh`：同一处画面网页引擎和 Vulkan 引擎并排；`verify/app_run.sh`：从 Java 驱动 C 引擎，打开 Vulkan 官方检查层；`verify/arm.sh`：在模拟的 ARM 处理器上跑安装包里的那个库（显卡是假的，不出画面）。软件显卡在 Vulkan 下不做各向异性过滤，所以并排图里 Vulkan 的地面偏糊，真手机会做。

`verify/all.sh` 用软件显卡和 jsdom 跑页面的真实代码，结果在 `verify/results.txt`。没有在真手机、真浏览器上量过帧率。

## 在别的电脑上运行
- 只看效果：在项目文件夹里开一个本地网页服务，例如 `python3 -m http.server`，再用新一点的 Chrome、Edge 或 Safari 打开。
- 重新生成或打包：`tools/`、`verify/`、`app/build.sh` 里写着原来那台机器的路径（`/home/user/…`），要先改成你自己的。需要 Python（numpy、Pillow）、Node、clang、lld、aapt、apksigner。
- 签名密钥没有放进仓库。自己打的包签名不同，要先卸载手机上的旧版才能装。

## 许可
标题字体取自思源宋体（Noto Serif CJK SC）的子集，SIL OFL 1.1，见 `licenses/`。
