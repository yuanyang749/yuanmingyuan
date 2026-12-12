# 圆明三园 · 画中行

## 本地生成 4K 视频

在支持 Metal 的 Mac 上安装 Blender 5.2、Google Chrome、Node.js 22（含 npm）、Python 3.12 和 FFmpeg（含 ffprobe），并确保系统提供宋体 Songti SC。打开终端执行以下脚本。

```sh
git clone https://github.com/yuanyang749/yuanmingyuan.git
cd yuanmingyuan
sh render-4k.sh
```

[查看完整生成脚本](./render-4k.sh)　·　[在线观看 1080p](https://yuanyang749.github.io/yuanmingyuan/)　·　[直达「坦坦荡荡」](https://yuanyang749.github.io/yuanmingyuan/?chapter=10)

输出为 `grand-tour/Yuanmingyuan-Grand-Tour-4K.mp4`，分辨率 3840 × 2160，24 帧/秒，全长 7 分钟，含双声道配乐与 71 个章节。渲染完成后打开 `grand-tour/Guide.html`，即可在本机按景播放 4K 全片。

脚本在项目内安装依赖、生成地形和模型、渲染底图、合成动画与配乐，并核对帧数和章节。首次安装依赖需要联网。中间文件和成片会占用十余 GB，重复运行会重建同名输出。**4K 视频只保存在本地。** GitHub Pages 使用独立发布的 [1080p 版本](https://github.com/yuanyang749/yuanmingyuan/releases/tag/tour-v1)。

## 随片读图

从《圆明园四十景图》出发，按图册次序游览四十景，再进入 [长春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=41) 和 [绮春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=58)。每章附景点说明和史料入口。图册、铜版画和文字记载分属不同时期，片中距离、动植物、光照和水流含有艺术推演。

[![《圆明园四十景》三维复原总览](./public/Forty-Views.jpg)](https://yuanyang749.github.io/yuanmingyuan/Forty-Views.jpg)

| 场景或步骤 | 对应源码 |
| --- | --- |
| 景点顺序、时长与史料 | [路线表](grand-tour/route.tsv) · [导览文案](grand-tour/src/reading.tsv) · [导览生成器](grand-tour/src/guide.py) |
| 三园地形与建筑 | [基础场景](blender/src/) · [各景设计](grand-tour/src/designs.py) · [西洋楼](grand-tour/src/europe.py) |
| 鱼群、喷泉和树叶 | [游鱼](grand-tour/src/goldfish.mjs) · [水面](grand-tour/src/surface.mjs) · [喷泉](grand-tour/src/water.mjs) · [风动](grand-tour/src/wind.mjs) |
| 逐帧合成、配乐和封装 | [Three.js 渲染](grand-tour/render.mjs) · [配乐](grand-tour/score.py) · [FFmpeg 合片](grand-tour/assemble.sh) |

## 站点更新

`public/` 存放网页和小型素材。修改导览模板、路线或文字后，在仓库根目录执行 `python3.12 grand-tour/src/guide.py --pages public`。向 `main` 推送更新后，[GitHub Actions](.github/workflows/pages.yml) 从 Releases 下载 1080p 全片，校验 SHA-256 后连同网页发布。替换在线影片时需同步更新工作流中的版本号和校验值。

鸟瞰平面依据 Kallgan 的 [Yuanmingyuan plan](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg) 简化改绘，并添加地形、建筑和中文标注。改编地图部分沿用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
