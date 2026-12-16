# 样殿组件

样殿是建模起点。它采用米制，Z 向上，正面朝负 Y。尺寸、色彩、装饰密度均为示例。替换参考资料后重新定标。在项目副本里修改脚本，保持模块同目录，每个新工程启动一次独立进程。

- studio.prepare(cfg, samples, width) 清空后台场景并建立 Cycles、AgX、太阳和天空。样例用 CPU 方便跨机器运行，正式制作按可用硬件选设备。cfg 内 eye、aim 用米，lens 用毫米，sun 指向太阳。
- architecture.Carpenters(p).hall(x,y,z,w,d,h,bays,style,tile,angle,quality) 以台基底中心定位，h 是局部檐枋高度，角度用弧度。style 可选 hall、scroll、tower、gallery、kiosk。tile 可选 tile、green、amber、clay。quality 为 0 时只建远景，1 或 2 需在全部 hall 创建后调用一次 facade.build() 补正面，2 增加细节。立面以示例尺度为准，极窄开间或特殊制式重新排门扇。joinery.py 提供旋转体、槅心和卷云雀替，ornament.py 提供彩画。
- 既有资产先复制材质并分配给目标对象。materials.surface(材质名, 三个六位十六进制色号, 三轴频率, 粗糙度区间, metal, coat, relief) 会清空目标节点树。lookdev.finishes() 按模板的固定名称批量替换，限在模板场景用。例用朱漆粗糙度 0.30–0.48、清漆权重 0.245，鎏金金属度 0.89，依实物校准。
- lookdev.water(first,last,near=True) 需要一个已启用节点的“湖面”材质及承载网格。鸟瞰可用 near=False。lookdev.sky(scene,first,last) 使用样例天空节点。两者均会写入动画。wind.tree(obj,wind.coords(obj.data),times) 以树根局部原点和约九米树高为基准，叶片数据名含“叶”。仅对无既存形态键的同一网格执行一次。wind.flowers 配合 flower_offsets 给分离花头和茎梗同相摆动。不要直接套用到骨骼绑定的资产。
- hall.track(cam,eye,target,lens,start,end) 创建九个轨迹采样点，适用于固定目标短镜头。跨越极轴或大幅绕行改用连续四元数并检查翻转。check.py 在独立进程中列举各相机标记区间首中尾的活动相机状态，物体数按场景，材质与网格面数按文件。序列、UDIM 与库资产另核对实际依赖。通过此检查不能证明画面质量。
