# 实测工作坊

Python 3.10+ 与 Blender 5.2.1。以下命令在技能根目录运行。设置 BLENDER 为可执行文件路径，或将 blender 放进 PATH。使用独立输出目录，已有文件不覆盖。示例只需本地工具，不联网。

## 从一句话到可检查的工程

```sh
export BLENDER="$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)"
python3 scripts/workshop.py doctor
python3 scripts/workshop.py brief "窗前漆木长案上摆一只青釉瓶，侧光，检查瓶口" demo --minutes 30
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/still_life.py -- demo/objects.blend
python3 scripts/workshop.py run demo/objects.blend demo/r1 --width 800 --samples 8 --minutes 10
python3 scripts/workshop.py gallery demo/show demo/r1
```

打开 demo/show/index.html。点缩略图和模式，勾选拖动对照查看本帧第一种模式与当前模式。brief 仅按中文关键词生成任务书草稿。由执行者补全参考图、尺寸、材质依据、光向、机位及授权范围，再调整模板，例如另外搭建窗棂。样例没有考证含义。

|生成脚本|中帧|观察重点|
|---|---|---|
|hall.py|72|五开间样殿，檐口、承托与柱脚|
|garden.py|18、54、90、126|荷花、游鱼、桃枝、树木，分别查花丝、折射、接枝、树根|
|still_life.py|36、108|长案和釉瓶，查接榫、底足、瓶口和高光|

新物体先按实物尺度定剖面和支点。器物旋转剖面包括内壁、口沿和足圈，家具分别建腿、枨、牙板与案面，顺木纹布置。用掠射光看倒角，用反射带看曲率。framing.py 仅在新建静物样例设置透视相机时辅助构图，既有机位由人决定是否重构图。

## 诊断与复测

仅加载可信的工程副本。已有工程跳过生成器。run 先全工程检查，再用活动场景单个启用视图层按相机标记取样。默认 --frames mid 每镜头中帧，check 取首中尾，或指定 --frames 36,108。默认宽 640、6 采样、种子 42、15 分钟。预算在每张图之前检查，单张可能超时，检查和启动另计。未完成时查看 report.json，缩小范围另开目录。只查数据时按 SKILL.md 单独运行 check.py。

- wire 为 Cycles 三角线框，clay 为灰模，material 恢复材质，前三项用统一参考光。线框不能用来统计原始四边面。
- light 恢复原灯光与世界照明，尽量保留中性背景。environment 恢复环境物件及背景。final 还原原景深和运动模糊。诊断图不含合成器、序列编辑器和局部裁切。
- 可给环境物体添加字符串自定义属性 study_group，给相机添加 study_subject。前四种模式隐藏组名与主体不符的标记物体。未标记物体保留。玻璃、体积、发光体及依赖驱动或模拟的场景另做针对性检查，先烘焙缓存并锁定随机种子。

```sh
# 修改副本并另存 demo/revised.blend 后，沿用基线设置
python3 scripts/workshop.py run demo/revised.blend demo/r2 --width 800 --samples 8 --baseline demo/r1
python3 scripts/workshop.py gallery demo/compare demo/r1 demo/r2
python3 scripts/workshop.py budget demo/r2 144 --extra 20
```

run 自动生成 audit.json、report.json 与 QA.md。只需少数模式可加 --passes clay,final。直接用 Blender 执行 render_passes.py 生成的目录可单独运行 python3 scripts/workshop.py review 目录 --baseline 基准目录。QA.md 已存在时不覆盖。亮度告警退出码为 2。预算取 final 耗时中位数，按同设备同设置同类镜头估计，示例另留 20% 返工。4K 需另取实际 4K 样帧，编码前执行 doctor --video。

## 独立验收

先不看改动说明，逐张记录帧号、画面区域、可见问题与严重度，再对照基线和工程告警。文件变化只触发复核。相机或曝光等参数变动时只并排说明，参数相同也要看三个固定角点。静帧不能确认连续性。记录每轮耗时、遗留风险和建议停止点。脚本负责检测和归档，执行者负责看图、修改模型与复验。

多人协作须有授权。按证据与尺度、建模与材质、灯光与相机、独立验收分工，约定帧段和文件所有者，只由一人合并同一个工程。单人可依次执行。对外分享前检查图片、场景名称和报告中的个人信息。
