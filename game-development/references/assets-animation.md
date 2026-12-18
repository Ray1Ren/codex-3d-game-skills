# 视觉资产与动画验收

按游戏维度选用本文件；2D 项目无需默认进入三维建模和人形绑骨流程。

## 2D、界面与帧动画

精灵图、图集、瓦片、UI 和音频先各验证一个代表样本，检查透明边缘、尺寸、锚点、图层和游戏中的实际显示/播放。像素画才采用对应的整数缩放/像素对齐策略，高清 2D 不强制像素画设置。

碰撞或点击区域与可见图案分别验证，尤其注意缩放、翻转、屏幕适配和 UI 遮挡输入。帧动画检查状态切换与游戏事件同步，不将录制动画当作可交互系统。

Unity 按需要使用 Sprite、Tilemap、2D 物理与对应 UI 技能；UE 按当前工程启用的 Paper2D/Sprite/Flipbook 或 UMG 方案执行，不自动安装额外付费/第三方插件。2.5D 项目单独明确视觉维度和实际移动/物理维度。

## 3D：从概念图到空间

场景参考至少能解释俯视路线、物体高度、尺度、背面和侧面结构。标明起点、可达区域、互动点和视线焦点；矛盾的参考图先统一，再做 3D。

角色四视图共用身份、比例、服饰和 T/A-pose 约定，检查左右、背面附件是否一致。四张各自漂亮但不一致的图会把歧义传递给建模。

## 单资产验收后再扩量

资产台账保留：ID、用途、来源/授权、参考版本、生成任务、积分、下载文件、实际三角面/顶点数、材质数、纹理尺寸、单位、正面朝向、原点、LOD/碰撞、通过状态。候选文件与生产文件分开，保留可追溯版本。

Blender 检查重复/多余几何、非流形面、法线、UV、贴图、透明材质、比例、轴向和应用变换。按目标引擎约定导出，并先用已知尺寸的物体做导入对照，不靠每个场景里的临时旋转/缩放补救错误导出。

| 项目 | Unity 常用约定 | Unreal Engine 默认约定 |
| --- | --- | --- |
| 空间尺度 | 1 单位按 1 米使用 | 长度单位厘米，1 米对应 100 单位 |
| 上/前方向 | Y 向上，Z 向前 | Z 向上，X 向前 |
| 骨骼与动画接入 | Avatar/Humanoid、Animator | Skeleton、Skeletal Mesh、AnimBP，必要时 IK Rig/IK Retargeter |

跨引擎导出时检查 root transform、导入缩放和朝向；不要在模型、骨骼和 Actor 上重复做单位补偿。UE 依据：[坐标系](https://dev.epicgames.com/documentation/en-us/unreal-engine/coordinate-system-and-spaces-in-unreal-engine)、[度量单位](https://dev.epicgames.com/documentation/en-us/unreal-engine/units-of-measurement-in-unreal-engine)。

- 角色和骨骼交换通常先验证 FBX。
- GLB 只有在所选引擎的具体项目有实际可用的导入方案时才进入管线；按版本核实 importer/Interchange 支持和材质结果。
- 可见网格、简化碰撞和互动锚点分别维护。重复件复用网格/材质；面数与贴图预算由镜头距离和目标设备测量决定，不照抄生成服务默认参数。

## 动作与接触

先核对骨架映射、静止姿态、骨骼缩放、原地动作或 root motion；再接 idle/walk/turn/interact。Unity 核对 Avatar/Humanoid；UE 核对 Skeleton、Skeletal Mesh、AnimBP 和动画兼容性。模型能播放动作不等于动作适合交互。

UE 角色先导入独立资产目录，确认导入结果是 Skeletal Mesh；后续动作使用确实兼容的既有 Skeleton，不能强选骨架消除报错。供应商的 UE5 Mannequin 预设是候选目标，不保证免重定向。骨架、比例或 T/A-pose 不同，使用 IK Rig/IK Retargeter 并检查动作与手脚接触。[Epic FBX 骨骼导入](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine)、[IK 重定向](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine)。

生成服务提供 UV/贴图处理时，先稳定 UV 再做贴图；改 UV 后重新检查贴图对应。若支持去除烘焙光照，用目标引擎中的动态光照检查是否仍有固定高光和阴影。先预览真实运动，再批量生成角色和动作。

握持、救援、推物等动作先约定共同参考坐标：手部接触点、道具枢轴、附着/释放帧、角色脚底与物体运动。必要时用 IK、手指修形、约束或专门动作解决，不能只随机调骨骼位置。

验证正面、侧面、背面、转身、地面高度差，以及暂停/中断/重进。检查手物分离、脚滑、穿模、悬空和状态重复触发。灰盒的简化位移只证明流程，不记为正式接触动画通过。

## 场景迭代

固定相机用于比较比例、布局、材质与光照；自由游玩用于检查遮挡、碰撞、引导和性能。截图好看不能替代路线通畅。

当用户需要专家评审或明确授权独立评审时，可让独立评审者拿参考图、实际场景截图和验收表找差异；普通流程不自动增加多代理任务。
