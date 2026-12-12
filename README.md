# 圆明三园 · 画中行

[观看七分钟漫游](https://yuanyang749.github.io/yuanmingyuan/)　·　[临池观鱼](https://yuanyang749.github.io/yuanmingyuan/?chapter=10)

全片 71 章，按《圆明园四十景图》顺序走过圆明园四十景，再进入长春园和绮春园选景。播放时可从目录跳至任一章，随片查看景点说明和史料入口。

本片将不同时期的图册、铜版画和文字记录用于三维艺术推演。景物的尺度、动植物、光照和水流包含创作成分。

鸟瞰平面依据 Kallgan 的 [Yuanmingyuan plan](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg) 简化改绘，并添加地形、建筑和中文标注。改编地图部分沿用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。

本仓库用于 GitHub Pages 发布。页面和播放素材随站点一同构建，渲染工程在本地独立生成。

## 站点更新

网页和小型素材位于 `public/`。向 `main` 推送后，GitHub Actions 从 [tour-v1](https://github.com/yuanyang749/yuanmingyuan/releases/tag/tour-v1) 下载 1080p 全片，核对 SHA-256 后连同目录一起部署。替换影片时需同步更新工作流中的版本号和校验值。
