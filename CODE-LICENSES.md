# Code license inventory / 代码许可范围

Based on the file tree reviewed on 2026-12-28 (tree 6869c45b12374b9945d26cdd5e229bf13ea592da). The listed paths specify the original program code eligible for the stated license; third-party and already separately licensed material is excluded. Newly added files should carry an explicit license notice.

基于 2026-12-28 的仓库文件树。以下路径仅对有权授权的原创代码生效；排除已有独立许可或第三方内容。新增文件应主动注明适用许可。

The lists below also include the Skill 4.0 tools. / 下列清单已补入 Skill 4.0 工具。

## GPL-3.0-or-later

- `.github/workflows/pages.yml`
- `air.mjs`
- `assemble.sh`
- `barge.mjs`
- `blender/assemble.sh`
- `blender/bake.sh`
- `blender/film.mjs`
- `blender/proof.sh`
- `blender/render.sh`
- `blender/src/architecture.py`
- `blender/src/bake.py`
- `blender/src/check_models.py`
- `blender/src/cruise.mjs`
- `blender/src/garden.py`
- `blender/src/landform.py`
- `blender/src/motion.mjs`
- `blender/src/ornament.py`
- `blender/src/overview.py`
- `blender/src/pack.py`
- `blender/src/plaque.py`
- `blender/src/prepare.mjs`
- `blender/src/sets.py`
- `blender/src/studio.py`
- `blender/src/surface.mjs`
- `blender/src/titles.mjs`
- `details.mjs`
- `film.mjs`
- `grand-tour/assemble.sh`
- `grand-tour/bake.sh`
- `grand-tour/compress-1080p.sh`
- `grand-tour/film.mjs`
- `grand-tour/models.sh`
- `grand-tour/narrate.sh`
- `grand-tour/prep.py`
- `grand-tour/preview.sh`
- `grand-tour/render.mjs`
- `grand-tour/src/algenib.py`
- `grand-tour/src/bake.py`
- `grand-tour/src/book1.py`
- `grand-tour/src/book2.py`
- `grand-tour/src/book3.py`
- `grand-tour/src/book4.py`
- `grand-tour/src/book5.py`
- `grand-tour/src/botany.py`
- `grand-tour/src/bronze.mjs`
- `grand-tour/src/captions.py`
- `grand-tour/src/closeups.py`
- `grand-tour/src/cruise.mjs`
- `grand-tour/src/cues.mjs`
- `grand-tour/src/designs.py`
- `grand-tour/src/edit.mjs`
- `grand-tour/src/europe.py`
- `grand-tour/src/extract.py`
- `grand-tour/src/goldfish.mjs`
- `grand-tour/src/grass.mjs`
- `grand-tour/src/guide.py`
- `grand-tour/src/hills.py`
- `grand-tour/src/inspect_models.py`
- `grand-tour/src/motion.mjs`
- `grand-tour/src/rockery.py`
- `grand-tour/src/sky_probe.py`
- `grand-tour/src/surface.mjs`
- `grand-tour/src/titles.mjs`
- `grand-tour/src/water.mjs`
- `grand-tour/src/wind.mjs`
- `grand-tour/src/zodiac.mjs`
- `grand-tour/stills.py`
- `halls.mjs`
- `landscape.mjs`
- `render-4k.sh`
- `render.mjs`
- `scenes.mjs`
- `skills/blender-architectural-restoration/scripts/architecture.py`
- `skills/blender-architectural-restoration/scripts/bank.py`
- `skills/blender-architectural-restoration/scripts/boat.py`
- `skills/blender-architectural-restoration/scripts/check.py`
- `skills/blender-architectural-restoration/scripts/facade.py`
- `skills/blender-architectural-restoration/scripts/fish.py`
- `skills/blender-architectural-restoration/scripts/framing.py`
- `skills/blender-architectural-restoration/scripts/game_export.py`
- `skills/blender-architectural-restoration/scripts/game_prop.py`
- `skills/blender-architectural-restoration/scripts/garden.py`
- `skills/blender-architectural-restoration/scripts/hall.py`
- `skills/blender-architectural-restoration/scripts/joinery.py`
- `skills/blender-architectural-restoration/scripts/lookdev.py`
- `skills/blender-architectural-restoration/scripts/lotus.py`
- `skills/blender-architectural-restoration/scripts/materials.py`
- `skills/blender-architectural-restoration/scripts/ornament.py`
- `skills/blender-architectural-restoration/scripts/peach.py`
- `skills/blender-architectural-restoration/scripts/render_passes.py`
- `skills/blender-architectural-restoration/scripts/still_life.py`
- `skills/blender-architectural-restoration/scripts/studio.py`
- `skills/blender-architectural-restoration/scripts/timeline.py`
- `skills/blender-architectural-restoration/scripts/trees.py`
- `skills/blender-architectural-restoration/scripts/water.py`
- `skills/blender-architectural-restoration/scripts/wind.py`
- `west.mjs`

## MIT

- `skills/blender-architectural-restoration/assets/game/index.html`
- `skills/blender-architectural-restoration/assets/game/preview.mjs`
- `skills/blender-architectural-restoration/scripts/frame_report.py`
- `skills/blender-architectural-restoration/scripts/wipe.py`
- `skills/blender-architectural-restoration/scripts/workshop.py`

## Mixed files not yet granted a new blanket code license / 暂不授予新的整文件开源许可

- `atlas.mjs`: contains adapted map data; the map adaptation remains CC BY-SA 3.0. Separate the map data and license original program logic independently before adding this file to a code allowlist. / 含地图改编数据，维持地图的 CC BY-SA 3.0；先拆分数据，后为原创程序逻辑单独标注许可。
- `score.py`, `grand-tour/score.py`, `grand-tour/src/ensemble.py`: contain or generate musical expression; separate composition-specific material from reusable audio tooling before licensing whole files as code. / 涉及原创音乐表达；拆分作品和通用音频程序后再明确代码许可。
- HTML files, prose, subtitles, TSV files, media and archives: excluded from the new code grant until explicitly marked, except where an existing or external license applies. No rights are withdrawn. / HTML 混合页面、文本、字幕、TSV、媒体和压缩包不自动进入新增代码许可；已有及第三方许可继续适用。
- The ZIP package under `skills/` includes a package-relative code inventory, license texts, and notices; keep those in sync when rebuilding. / Skill ZIP 安装包内含独立路径的代码清单、许可证正文和声明；以后更新安装包时须同步。

Note: some listed scene-building source contains scene layouts, model-generation recipes and camera parameters. Those expressions are included insofar as they are part of code expressly licensed under the GPL. The license allows reuse of the scripts, including creation of similar results; it does not automatically permit copying the project's existing film and standalone assets. / 代码中内嵌的场景布局、建模方案、机位参数属于被列明授权的代码时，其相应表达也获授权；开源代码允许他人运行、修改并生成相似效果，但不自动许可复制现有成片和独立素材。
