# 圆明三园 · 画中行

以 Blender 与 Three.js 复原清代圆明、长春、绮春三园的艺术推演：全片 7 分钟，71 章、78 个镜头。除了可复现的完整影片，本项目还提供**可以独立使用的建筑与园林制作 Skill**，适合独立游戏开发者、古建建模与 3D 创作者。

A cinematic reconstruction of the Old Summer Palace and a reusable Blender toolkit for buildings, gardens and cinematic look development. Start with an editable sample scene rather than the full film.

**[在线观看 / Watch the film](https://yuanyang749.github.io/yuanmingyuan/)　·　[下载 Skill V3.1 / Download ZIP](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip)　·　[许可说明 / Licensing](LICENSE.md)**

[![圆明三园 · 画中行，片头鸟瞰](public/Preview.jpg)](https://yuanyang749.github.io/yuanmingyuan/)

片头为艺术推演，改绘地图部分依据 Kallgan 的 [Yuanmingyuan plan](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg)，沿用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。

## 第一次来到这里？ / Start here

| 你想做什么 | 从哪里开始 |
| --- | --- |
| 只想看效果 | [直接在线漫游](https://yuanyang749.github.io/yuanmingyuan/)，也可以直达[海晏堂 · 十二辰](https://yuanyang749.github.io/yuanmingyuan/?chapter=53) |
| 想做自己的建筑、园林或游戏场景 | [下载独立 Skill](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip)（约 100 KB），按下面的快速步骤生成可编辑 .blend |
| 想复现整部影片 | 见下方「本地生成 4K 视频」；需支持 Metal 的 Mac 和数十 GB 临时空间 |

如果这些工具对你的创作有帮助，欢迎 Star，也欢迎在 [Issues](https://github.com/yuanyang749/yuanmingyuan/issues) 交流使用经验、分享自己的场景或反馈问题。

## Blender 建筑与物体精修 Skill V3.1

**无需下载原工程或影片。** 独立样例包含五开间样殿、四机位水岸和双机位静物，输出可编辑 Blender 工程；本地生成与数据检查无需付费视频服务、网络调用或 API 密钥。示例是制作方法演示，包含艺术推演。

[下载独立安装包](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip) · [技能源码与使用说明](skills/blender-architectural-restoration/SKILL.md) · [园林组件](skills/blender-architectural-restoration/references/garden.md) · [光影研习室](skills/blender-architectural-restoration/references/workshop.md) · [检查方法](skills/blender-architectural-restoration/references/quality.md)

[![四机位水岸样例的历史诊断预览：荷花、游鱼、桃枝、林木](public/article/media/18-garden-check.png)](public/article/media/18-garden-check.png)

上图为已有的园林案例预览；建模和数据检查可以先不渲染，待检查通过后再输出静帧。

### 方式 A：在 Codex 中使用

1. 安装 Blender **5.2.1**（项目已测试版本）和 Python 3.10+。
2. 下载 ZIP 并解压，将整个 `blender-architectural-restoration` 目录（包括 `SKILL.md`、scripts 与 references）放入当前项目的 `.agents/skills/`，或个人技能目录 `~/.agents/skills/`。[Codex 技能安装参考](https://learn.chatgpt.com/docs/build-skills)。
3. 在目标项目中新建 Codex 会话，输入以下任务：

> 使用 $blender-architectural-restoration 生成水岸示例，检查荷花、游鱼、桃枝和林木四个机位。保留可编辑工程，只做数据检查，先不渲染。

### 方式 B：不使用 Codex，直接在终端生成

以下为 macOS/Linux shell 示例。解压后进入含 `SKILL.md` 的目录，先查看实际 Blender 版本：

```sh
cd blender-architectural-restoration
export BLENDER="$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)"
"$BLENDER" --version
python3 scripts/workshop.py doctor
```

确认使用 **Blender 5.2.1** 后再继续；如果可执行文件在其他位置，手动设置 `BLENDER`。旧版 Blender 4.3.2 实测不支持本项目所需的天空纹理模式（`MULTIPLE_SCATTERING`），遇到该报错请更换到推荐版本。其他 Blender 版本兼容性未逐一验证。

```sh
mkdir -p demo
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/garden.py -- "$PWD/demo/waterside.blend"
"$BLENDER" -b --factory-startup --disable-autoexec "$PWD/demo/waterside.blend" --python-exit-code 1 -P scripts/check.py
```

第一条 Blender 命令会创建含四个机位的 `demo/waterside.blend`，第二条运行数据检查；两步均不渲染。在 Blender GUI 打开工程并查看终端的检查结果，随后可在副本中调整机位、材质和组件。生成器拒绝覆盖已有文件，重试请换新文件名或新输出目录。制作滑动对比短片另需 FFmpeg 和 ffprobe。

在光影研习室里，可以固定机位，依次查看线框、灰模、材质、灯光、环境和最终效果。把两轮诊断图放进离线案例库，拖动分割线就能对比修改前后的细节。

> 使用 $blender-architectural-restoration 检查窗前的青釉瓶。固定机位，先用灰模检查瓶口厚度，再对比参考光和原场景灯光下的釉面高光。只输出诊断图和离线对比页。

## 本地生成 4K 视频

```sh
git clone https://github.com/yuanyang749/yuanmingyuan.git
cd yuanmingyuan
sh render-4k.sh
```

[查看完整生成脚本](./render-4k.sh)　·　[在线观看 1080p](https://yuanyang749.github.io/yuanmingyuan/)　·　[直达「坦坦荡荡」](https://yuanyang749.github.io/yuanmingyuan/?chapter=10)　·　[海晏堂 · 十二辰](https://yuanyang749.github.io/yuanmingyuan/?chapter=53)

全片 7 分钟，3840 × 2160，24 帧/秒，共 71 章、78 个镜头。生成后可在 `grand-tour/` 打开 `Guide.html` 按景观看，或播放 `Yuanmingyuan-Grand-Tour-4K.mp4`。**4K 成片只保存在本地。** [下载 1080p 全片](https://github.com/yuanyang749/yuanmingyuan/releases/download/tour-v2/Yuanmingyuan-Grand-Tour-1080p.mp4)　·　[查看发布说明](https://github.com/yuanyang749/yuanmingyuan/releases/tag/tour-v2)

脚本面向支持 Metal 的 Mac，需安装 Blender 5.2、Google Chrome、Node.js 22 及 npm、Python 3.12、FFmpeg、ffprobe、curl 和宋体 Songti SC。首次运行会安装依赖、下载三幅 Poly Haven 天空图，并校验发布版双语混音。请预留数十 GB 临时空间。重复执行会覆盖同名输出，不同设备、字体和采样会带来细微差异。

## 双语解说

[在线漫游](https://yuanyang749.github.io/yuanmingyuan/)可分别切换界面语言与旁白。页首选择「中文 / English」，播放器上方选择「普通话 / English」。普通话使用 Algenib，英语使用 Kokoro。切换旁白会从当前进度继续，画面左下方始终显示中英字幕。[直接打开英文界面和英文旁白](https://yuanyang749.github.io/yuanmingyuan/?lang=en&voice=en)

下载的 1080p 版和本地生成的 4K 版均含两条音轨，可通过播放器的音轨菜单切换。

[中英解说稿](grand-tour/src/narrative.tsv)　·　[双语字幕](grand-tour/narration/Guide.zh-en.srt)　·　[中文](grand-tour/narration/Guide.zh-Hans.srt)　·　[English](grand-tour/narration/Guide.en.srt)　·　[字幕样式](grand-tour/narration/Guide.zh-en.ass)

[合片脚本](grand-tour/narrate.sh)直接使用 [两条 48 kHz 立体声混音](https://github.com/yuanyang749/yuanmingyuan/releases/download/tour-v2/Yuanmingyuan-Narration.m4a)，均含旁白、配乐与环境声。渲染无需语音服务密钥。配乐与环境声版另存于 `grand-tour/work/Music-4K.mp4`。

<details>
<summary>重新录制一段普通话旁白</summary>

[录音脚本](grand-tour/src/algenib.py)保留本片的分段、提示词和 Algenib 音色。单独运行它会调用 Vertex AI 并可能产生费用。请在本地配置应用默认凭据和 `GOOGLE_CLOUD_PROJECT`，不要把密钥放进仓库。

例如在仓库根目录执行以下命令，可以试录第 59 至 62 句海晏堂解说。

```sh
.venv/bin/python -m pip install google-genai==2.33.0
cd grand-tour
../.venv/bin/python src/algenib.py 59
```

干声保存在 `work/algenib/59.wav`。本片按段连读，再依照镜头剪辑停顿、平衡响度，旁白进入时降低配乐。重新生成的语速和停顿会有差异，需按字幕时间重新剪辑和混音。试录不会替换发布版音轨。

</details>

## 随片读图

从《圆明园四十景图》出发，按图册次序游览四十景，再进入 [长春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=41) 和 [绮春园](https://yuanyang749.github.io/yuanmingyuan/?chapter=58)。每章附景点说明和史料入口。图册、铜版画和文字记载分属不同时期，片中距离、动植物、光照和水流含有艺术推演。

[![《圆明园四十景》三维复原总览](./public/Forty-Views.jpg)](https://yuanyang749.github.io/yuanmingyuan/Forty-Views.jpg)

## 檐下的匾，池畔的钟

- 从正大光明殿敞开的明间望入，黑漆横匾位于内檐。九洲清晏前殿的“圓明園”三字采用竖式。前者参考[故宫博物院刊载的研究](https://www.dpm.org.cn/Uploads/File/2023/02/15/u63ec3acd177b7.pdf#page=9)，后者参考[清史研究所收录的档案研究](https://iqh.ruc.edu.cn/old/qdhjylyjzx/xszl/wxda/b28da7543d124b48957b833abbb765a3.htm)。字体、竖排、角度和雕饰均有推演。
- 海晏堂从卯兔切到辰龙，再由午马退回正午全景。中间略过了时辰。两侧石阶、贝壳和石台参照[故宫藏《海晏堂西面》](https://www.dpm.org.cn/collection/paint/370850.html)，按[园方解说](https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231507.html)表现齐喷。龙首和其他生肖均为重新建模，缺乏实物参照的部分采用艺术想象。
- [分镜表](TREATMENT.md)列出全片运镜与转场。导览中的“细看”可以直接跳到匾额和喷泉特写。

![梁下匾额及海晏堂四机位](public/Tablets-Haiyantang.jpg)

## 修改镜头

在完成全片准备工作后，可以只改一个景点。在 `grand-tour/` 下执行下面的命令可检查海晏堂两个章节，每章取三帧。机位编号与影片章节在 `prep.py` 里对应，51 和 52 章串起 52、82、85、51 四个机位。

```sh
node render.mjs proof 51,52 1920 0.18,0.62,0.84
```

如需本地编辑两块匾及海晏堂的 Blender 基础场景，运行 `sh bake.sh model 81,83,52,82,85,51`。文件写入 `models/`。单个 Blender 文件包含静态模型与机位。动态喷流、鱼鸟、枝叶、山景、光色和字幕在后续合成，单独在 Blender 中打开时会与成片不同。

修改模型后先用 `sh bake.sh final 82` 之类的命令重绘对应机位。若改变了西洋楼的程序几何，先运行 `node src/bronze.mjs` 导出外立面和喷口。变更了某一章开头的机位，也要重编前一章的交接画面。最后用 `node render.mjs render 55,51,52` 之类的命令重编受影响的章节，再用 `sh assemble.sh` 封装配乐版，用 `sh narrate.sh` 添加字幕与双语解说。需要 1080p 时，执行 `sh compress-1080p.sh`。

## 源码索引

| 场景或步骤 | 对应源码 |
| --- | --- |
| 景点顺序、时长与史料 | [路线表](grand-tour/route.tsv) · [导览文案](grand-tour/src/reading.tsv) · [导览生成器](grand-tour/src/guide.py) |
| 三园地形与建筑 | [基础场景](blender/src/) · [各景设计](grand-tour/src/designs.py) · [西洋楼](grand-tour/src/europe.py) |
| 鱼群、喷泉和树叶 | [游鱼](grand-tour/src/goldfish.mjs) · [水面](grand-tour/src/surface.mjs) · [喷泉](grand-tour/src/water.mjs) · [风动](grand-tour/src/wind.mjs) |
| 逐帧合成、配乐和封装 | [Three.js 渲染](grand-tour/render.mjs) · [配乐](grand-tour/score.py) · [FFmpeg 合片](grand-tour/assemble.sh) |
| 花草、湖石与天空 | [荷花、牡丹、稻田](grand-tour/src/botany.py) · [草地](grand-tour/src/grass.mjs) · [叠石](grand-tour/src/rockery.py) · [天空图](grand-tour/src/sky_probe.py) |
| 题签与转场 | [标题](grand-tour/src/titles.mjs) · [转场](grand-tour/src/edit.mjs) · [机位](grand-tour/film.mjs) |
| 远山与细部 | [山谷和林线](grand-tour/src/hills.py) · [匾额与彩画](blender/src/ornament.py) · [生肖造型](grand-tour/src/zodiac.mjs) · [海晏堂](west.mjs) |
| 声音与字幕 | [弦乐与打击乐](grand-tour/src/ensemble.py) · [逐镜解说](grand-tour/src/narrative.tsv) · [字幕生成](grand-tour/src/captions.py) · [普通话录音](grand-tour/src/algenib.py) |

## 站点更新

`public/` 存放网页和小型素材。修改导览模板、路线或导览文字后，在仓库根目录执行 `python3.12 grand-tour/src/guide.py --pages public`。向 `main` 推送更新后，[GitHub Actions](.github/workflows/pages.yml) 从 Releases 下载 1080p 全片，校验 SHA-256 后，为网页封装两份单音轨影片并一同发布。替换在线影片时需同步更新工作流中的版本号和校验值。修改解说稿后，在已生成路线数据的 `grand-tour/` 目录中执行 `../.venv/bin/python src/captions.py`，重新生成字幕。

鸟瞰平面依据 Kallgan 的 [Yuanmingyuan plan](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg) 简化改绘，并添加地形、建筑和中文标注。改编地图部分沿用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。

## 许可与版权 / License & Copyright

© 2026 Delroy（X: [@Delroy715](https://x.com/Delroy715)）。

本项目采用分层许可：列明的原创程序代码适用 GPL-3.0-or-later，列明的独立工具适用 MIT；原有成片、原创美术及独立文案等非代码作品的自有版权保留。地图改编部分继续采用 CC BY-SA 3.0，其他第三方素材沿用各自许可。详情请见 [许可说明](LICENSE.md)、[代码许可清单](CODE-LICENSES.md) 与 [第三方材料声明](THIRD_PARTY_NOTICES.md)。

欢迎使用、学习和改进明确开源的代码。使用代码生成自己的场景，不因使用该代码而自动要求将自己的作品开源。若需商业使用本项目现成的作品或其他未明确开放的自有材料，可以通过 GitHub Issue 或 X 联系我申请许可。

This repository uses mixed licenses. Listed original program code is GPL-3.0-or-later; listed standalone tools are MIT. Rights in original published films, standalone artwork and prose are reserved, except where otherwise expressly licensed. The adapted map remains CC BY-SA 3.0, and other third-party material retains its own terms. See [Licensing](LICENSE.md), [Code license inventory](CODE-LICENSES.md) and [Third-party notices](THIRD_PARTY_NOTICES.md). For reuse of existing reserved works beyond applicable exceptions or permissions, open an issue or contact [@Delroy715](https://x.com/Delroy715).
