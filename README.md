# 圆明三园 · 画中行

以《圆明园四十景图》为起点，用 Blender 和 Three.js 重现圆明园、长春园与绮春园。7 分钟，71 章，78 个镜头。

我们把制作影片时用到的建模和光影技巧整理成了 **Blender 精修 Skill 4.0**。这次，你还可以用它搭建游戏场景，制作能拿起、能放回的道具。

**[在线漫游](https://yuanyang749.github.io/yuanmingyuan/) · [看实机开匣](#鹤隐阁实机演示) · [下载 Skill 4.0](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip) · [生成 4K](docs/film.md)**

[English tour](https://yuanyang749.github.io/yuanmingyuan/?lang=en&voice=en) · [1080p MP4](https://github.com/yuanyang749/yuanmingyuan/releases/download/tour-v2/Yuanmingyuan-Grand-Tour-1080p.mp4) · [License](LICENSE.md)

[![圆明三园鸟瞰，点击进入在线漫游](public/Preview.jpg)](https://yuanyang749.github.io/yuanmingyuan/)

## Blender 精修 Skill 4.0

无需下载影片或整座园林。用独立安装包从零生成可编辑的 `.blend`，或在已有工程中调整构件、材质与光影。[观看 75 秒精修对比](https://yuanyang749.github.io/yuanmingyuan/tutorial/#film)

### 鹤隐阁实机演示

做仙侠游戏《鹤隐阁》时，我们用第一人称镜头检查道具近看时的质感。朱漆匣打开，玉璧在双手间升起。随着玉璧从平放转向正面，可以看到金鹤羽纹上的反光和玉石内部的云纹。

![《鹤隐阁》第一人称实机录像，朱漆匣开启，半透明双手托起鹤纹玉璧，再将它放回匣中](docs/heyinge/jade.webp)

动图取自 WebGPU 实机录像的第 14 至 21 秒。下面八组特写裁自同一段 1080p 录像，点击图片可放大。

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/heyinge/burner.webp"><img src="docs/heyinge/burner.webp" width="100%" alt="线装书和画卷旁，三足香炉的镂空炉盖上升起一缕烟"></a><br><strong>镂空三足香炉</strong></td>
    <td width="50%" align="center"><a href="docs/heyinge/porcelain.webp"><img src="docs/heyinge/porcelain.webp" width="100%" alt="梅枝白瓷葫芦瓶、云纹佩剑和红穗映在漆面上"></a><br><strong>梅枝葫芦瓶与佩剑</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/heyinge/sphere.webp"><img src="docs/heyinge/sphere.webp" width="100%" alt="浑仪的铜环刻度和深蓝球面上的星图"></a><br><strong>星图浑仪</strong></td>
    <td width="50%" align="center"><a href="docs/heyinge/furnace.webp"><img src="docs/heyinge/furnace.webp" width="100%" alt="药柜前的双耳铜炉，炉火照亮炉身下缘"></a><br><strong>双耳炼丹炉</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/heyinge/knob.webp"><img src="docs/heyinge/knob.webp" width="100%" alt="朱漆木门上的铜环，门内案上放着青瓷瓶"></a><br><strong>朱漆门与铜环</strong></td>
    <td width="50%" align="center"><a href="docs/heyinge/reading.webp"><img src="docs/heyinge/reading.webp" width="100%" alt="藏经阁的灯光落在线装书和展开的卷轴上"></a><br><strong>案灯与书卷</strong></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/heyinge/lantern.webp"><img src="docs/heyinge/lantern.webp" width="100%" alt="庭院石灯透出暖光，桃枝在石板上投下树影"></a><br><strong>桃枝与石灯</strong></td>
    <td width="50%" align="center"><a href="docs/heyinge/pond.webp"><img src="docs/heyinge/pond.webp" width="100%" alt="水面映着蓝天和栏杆，红白锦鲤从荷叶旁游过"></a><br><strong>荷花与锦鲤</strong></td>
  </tr>
</table>

### 从示例开始

安装包附带轻量版 Three.js 玉匣，方便拆开研究铰链、拾取与复位。完整的《鹤隐阁》场景和手部模型未随包分发。

| 想做的事 | 从这里开始 |
| --- | --- |
| 拾取与归位 | [GLB 交互示例](skills/blender-architectural-restoration/references/game.md) |
| 排查游戏卡顿 | [逐秒检查帧率](skills/blender-architectural-restoration/references/game.md#逐秒检查) |
| 精修五开间样殿 | [构件](skills/blender-architectural-restoration/references/components.md) · [材质与光影](skills/blender-architectural-restoration/references/lookdev.md) |
| 制作荷花与游鱼 | [终端入门](docs/quick-start.md) · [园林水岸](skills/blender-architectural-restoration/references/garden.md) |
| 改善器物质感 | [同机位对比](skills/blender-architectural-restoration/references/workshop.md) |

### 在 Codex 中使用

1. 解压 [独立安装包](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip)，将整个 `blender-architectural-restoration` 文件夹放进项目的 `.agents/skills/` 或个人的 `~/.agents/skills/`。升级时替换原目录，避免同时加载两个版本。
2. 准备 Blender 和 Python 3.10+。本项目使用 Blender 5.2.1 和 Python 3.12 验证。想运行网页交互示例还需要 npm 和支持 WebGL 2 的浏览器。
3. 在目标项目里新建会话，试试下面这条指令。

> 使用 $blender-architectural-restoration 生成可编辑的朱漆玉匣。把匣身、铰链和玉璧分开，导出 GLB。在 Three.js 中验证开盖、取璧、放回和合盖，中途按重置也要能回到初始状态。

[查看随包示例动图](docs/game-prop.gif) · 运行示例后，按 `E` 交互，按 `R` 复位。

[查看生成脚本](skills/blender-architectural-restoration/scripts/game_prop.py) · [查看交互代码](skills/blender-architectural-restoration/assets/game/preview.mjs) · [完整技能说明](skills/blender-architectural-restoration/SKILL.md)

## 随片游园

在线播放器可以独立切换中英文界面和旁白。沿着图册看 [坦坦荡荡](https://yuanyang749.github.io/yuanmingyuan/?chapter=10)，再去 [长春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=41) 看 [海晏堂十二辰](https://yuanyang749.github.io/yuanmingyuan/?chapter=53)，最后进入 [绮春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=58)。

[![圆明园四十景总览，点击查看原图](public/Forty-Views.jpg)](https://yuanyang749.github.io/yuanmingyuan/Forty-Views.jpg)

本片是艺术推演。图册、铜版画和档案来自不同年代，建筑细节、景点距离与动植物有推演成分。[查看匾额和十二兽首的依据](docs/film.md#檐下的匾池畔的钟) · [阅读全园精修手记](https://yuanyang749.github.io/yuanmingyuan/article/)

## 本地生成 4K 视频

在支持 Metal 的 Mac 上准备好[软件和临时空间](docs/film.md)，然后在仓库根目录运行 [渲染脚本](render-4k.sh)。

```sh
sh render-4k.sh
```

全片为 3840 × 2160、24 fps，4K 文件只保存在本地。只想修改一个景点，可以直接查阅[分镜表](TREATMENT.md)、[局部重绘](docs/film.md#修改镜头)和[源码索引](docs/film.md#源码索引)。[双语解说、字幕与音轨](docs/film.md#双语解说) · [站点维护](docs/film.md#站点更新)

## 许可与反馈

© 2026 [Delroy](https://x.com/Delroy715)。列入清单的程序代码分别采用 GPL-3.0-or-later 或 MIT。成片、独立美术与文案等作品保留相应权利。片头地图依据 Kallgan 的 [Yuanmingyuan plan](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg) 简化改绘，添加地形、建筑和中文标注，改编部分沿用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。

[许可说明](LICENSE.md) · [代码许可清单](CODE-LICENSES.md) · [第三方材料](THIRD_PARTY_NOTICES.md) · [反馈问题或联系授权](https://github.com/yuanyang749/yuanmingyuan/issues)
