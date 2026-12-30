# 用终端生成可编辑的水岸场景

[返回首页](../README.md) · [下载 Skill ZIP](https://raw.githubusercontent.com/yuanyang749/yuanmingyuan/main/skills/blender-architectural-restoration.zip) · [游戏道具示例](../skills/blender-architectural-restoration/references/game.md)

以下为 macOS/Linux shell 示例。使用 Python 3.10+。从 ZIP 解压后的上级目录开始，进入含 `SKILL.md` 的目录，先查看实际 Blender 版本。

```sh
cd blender-architectural-restoration
export BLENDER="$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)"
"$BLENDER" --version
python3 scripts/workshop.py doctor
```

本项目在 **Blender 5.2.1** 测试。如果可执行文件在其他位置，手动设置 `BLENDER`。旧版 Blender 4.3.2 实测不支持本项目所需的天空纹理模式（`MULTIPLE_SCATTERING`），遇到该报错请更换到推荐版本。其他 Blender 版本兼容性未逐一验证。

```sh
mkdir -p demo
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/garden.py -- "$PWD/demo/waterside.blend"
"$BLENDER" -b --factory-startup --disable-autoexec "$PWD/demo/waterside.blend" --python-exit-code 1 -P scripts/check.py
```

第一条 Blender 命令会创建含四个机位的 `demo/waterside.blend`，第二条运行数据检查，两步均不渲染。在 Blender GUI 打开工程并查看终端的检查结果，随后可在副本中调整机位、材质和组件。生成器拒绝覆盖已有文件，重试请换新文件名或新输出目录。制作滑动对比短片另需 FFmpeg 和 ffprobe。

## 对照检查图

![水岸样例的荷花、游鱼、桃枝与林木](../public/article/media/18-garden-check.png)

上图是已有水岸样例的诊断图。需要输出这类图片时，在 [光影研习室](../skills/blender-architectural-restoration/references/workshop.md) 里，可以固定机位，依次查看线框、灰模、材质、灯光、环境和最终效果。把两轮诊断图放进离线案例库，拖动分割线就能对比修改前后的细节。

> 使用 $blender-architectural-restoration 检查窗前的青釉瓶。固定机位，先用灰模检查瓶口厚度，再对比参考光和原场景灯光下的釉面高光。只输出诊断图和离线对比页。
