# 3D 游戏开发 · Codex Skills

从一段故事、一张参考图，或一个已经能跑的工程开始。用中文告诉 Codex 你想做的场景、能提供的素材，以及最后要亲手试哪一个动作。

比如「雨夜，玩家走到废弃灯塔，装上电池，点亮远处的航标」。第一轮可以只做能走、能拿、能通电的简单场景。下一轮再比对灯具轮廓、雨水落点、玻璃反射和握持动作。每轮都留下一条可以重走的测试路线。

[安装](#安装) · [第一次使用](#第一次使用) · [功能与输入](#功能与输入) · [提示词示例](#提示词示例) · [脚本实操](#脚本实操) · [常见问题](#常见问题)

| 先选一个 Skill | 最适合的任务 | 建议从这里开始 |
| --- | --- | --- |
| [`$develop-3d-game`](develop-3d-game/SKILL.md) | 3D 场景、建模、实景重建、角色、材质、天气、镜头 | 有故事、图片、模型或画面问题时，单独安装这个即可 |
| [`$game-development`](game-development/SKILL.md) | Unity / Unreal Engine 工程、玩法、版本管理、测试与构建，也适用于 2D 和 2.5D | 要把场景做成能玩的关卡，或继续维护现有工程时加装 |

**仓库包含两套工作说明、11 篇专题资料、5 个 Python 脚本、4 个 JavaScript 模块和一份虚构数据。** 规划和读文档无需启动引擎。生成图片、修改工程、训练 3D 高斯或打包游戏，需要当前环境具备相应工具、权限和素材。游戏引擎、模型库、第三方插件及服务额度需自行准备。

## 安装

### 方法一 · 让 Codex 安装

在 GitHub 复制本仓库首页的网址，替换下方的 `<仓库网址>`，把整段发给支持 `$skill-installer` 的 Codex。只想用一个时删去另一条路径。

```text
请用 $skill-installer 从 GitHub 仓库 <仓库网址> 的 main 分支安装以下两个目录。
- develop-3d-game
- game-development
如果已有同名 Skill，先告诉我版本差异，不覆盖现有文件。安装后列出识别到的名称。
```

### 方法二 · 手动复制

1. 点仓库首页绿色 **Code → Download ZIP**，解压。在 `README.md` 旁找到两个 Skill 文件夹。
2. 把需要的**整个文件夹**复制到下表任一位置。没有 `.agents/skills` 时先创建。保留文件夹里的 `references`、`agents`、`scripts` 和已有的 `assets`。
3. 打开新的 Codex 会话，输入 `$` 选择对应名称。仍未识别时重启 Codex，再检查目录层级。

| 作用范围 | 放置位置 |
| --- | --- |
| Windows 当前用户 | 在资源管理器地址栏输入 `%USERPROFILE%\.agents\skills` |
| macOS / Linux 当前用户 | `~/.agents/skills/` |
| 仅当前项目 | `<项目根目录>/.agents/skills/` |

正确层级示例为 `.agents/skills/develop-3d-game/SKILL.md`。如果使用安装器，实际目录以安装器返回为准，同名 Skill 只保留一个生效副本。更多说明见 [Codex Skills 官方文档](https://developers.openai.com/codex/skills/)。

## 第一次使用

先试一轮纯文字规划，检查能否调用 Skill。下面这段不需要图片、引擎或付费服务。

```text
使用 $develop-3d-game，为“雨夜点亮航标”设计 3 分钟第一人称关卡。
只做文字规划，不改工程、不出图。列出起点、可走路线、可复用物件、
触发条件、玩家看见和听见的反馈，以及两条失败测试。
```

一份可执行的结果应能回答下面这些问题。

| 玩家操作 | 场景应该怎样反应 | 怎样发现问题 |
| --- | --- | --- |
| 空手按开关 | 提示缺少电池，灯仍熄灭 | 检查是否提前完成任务 |
| 从工具箱取电池 | 电池从箱中消失，手中出现同一件物体 | 再按一次，检查是否复制出第二块 |
| 装好电池并合闸 | 航标亮起，电机声开始，目标更新 | 离开再回来，检查状态和声音有无重复 |

要开始制作，可以在**测试工程或分支**中接着发下面的请求。灰盒指用简单几何体先验证路线和玩法。

```text
使用 $game-development 和 $develop-3d-game，先识别当前工程的引擎和版本。
在独立测试场景实现上表的灰盒，沿用已有移动和相机，不改主关卡。
从实际启动入口走一遍，再测试空手合闸和连续拾取。
列出修改的文件、启动方式、实际测试结果和仍未验证的部分。
```

## 功能与输入

| 想做什么 | 提供什么 | 可以要求的交付与检查 |
| --- | --- | --- |
| 故事变成可玩场景 | 故事片段、视角、目标平台 | 互动路线、灰盒、触发状态表，验证重复操作和离开范围 |
| 保持新模型各面一致 | 主参考图、尺度、关键不对称细节 | 六张正交视图与两张斜视图，核对部件位置、轮廓和白模。同一母型可复用 |
| [实景重建与漫游](develop-3d-game/references/room-reconstruction.md) | 有权使用的多角度照片、视频和实测边长 | 户型图、物件表、机位校准、Blender 可编辑网格或 3D 高斯视图。单列未知尺寸与盲区，检查碰撞与门扇 |
| [排查塑料感](develop-3d-game/references/material-realism.md) | glTF / GLB、参考图、同机位截图 | 核查贴图连接、UV、法线、粗糙度、光照和曝光，单项开关比较 |
| [自然环境](develop-3d-game/references/natural-environments.md)与[天气](develop-3d-game/references/weather.md) | 地形、通道、目标帧率、天气变化 | 分区种植、叶片形变、雨滴遮挡、湿润与干燥、涟漪和雷声延迟 |
| [角色和道具](game-development/references/assets-animation.md) | 骨架、动作片段、出错时间和两个角度 | 动作重定向、蒙皮、手部 IK 和挂点检查，复测拿起、移动和放下 |
| [Blender 长镜头](develop-3d-game/references/cinematic-rendering.md) | 起落构图、时长、帧率、分辨率 | 摄像机路径、低清预演、景深与快门试渲、分批续渲、缺帧与亮度检查 |
| [Unity Web](game-development/references/web-verification.md) 与 [UE 交付](game-development/references/unreal-delivery.md) | 工程、引擎版本、目标设备、输入方式 | 分开验证编辑器、构建、启动和真实设备。UE Pixel Streaming 需要持续运行的渲染主机 |

若要直接操作 UE 编辑器，先看 [Unreal MCP 连接指南](game-development/references/unreal-mcp-workflow.md)。先读回正确关卡和工具列表，再执行修改。UE 版本和插件能力各异，开发控制接口只在本机使用。

## 提示词示例

把场景名、文件名、目标和约束换成自己的。以下请求可以独立使用。

**道具建模前的八视图**

```text
使用 $develop-3d-game，根据我提供的手摇灯草图，先检查现有参考。
缺哪些视图就补哪些。摇柄固定在灯体自身右侧，检查背面是否被错误镜像。
输出视图对照表和有冲突的局部。没有可用图像工具时列出缺项，先不建模。
```

**实拍到可编辑模型**

```text
使用 $develop-3d-game，根据授权的展厅照片和一条实测 4 米的墙边，
先给我等比例俯视图与物件 CSV。标明原点、单位、每个物件的影像依据，
把遮挡处和推算值单列。暂不训练高斯，也不要把素材发往外部服务。
```

**诊断下雨后像塑料的树叶**

```text
使用 $develop-3d-game，检查当前场景的叶片模型和雨天画面。
先固定相机、曝光、随机种子和时间，输出基线。分别关掉法线、透光和水膜，
每次只改一项。对比逆光叶缘、檐下干地和迎雨面的变化，给出帧时间代价。
```

**修复角色握持滑动**

```text
使用 $develop-3d-game，检查角色提灯转身时手掌和提把错开的片段。
先定位出错帧，再分别查骨架映射、挂点切换和 IK 权重。
保留原动作，给出正侧面复测，检查走动、放下和重复拿起。
```

**验证引擎交付**

```text
使用 $game-development，检查这个现有工程能否交付桌面试玩。
先识别引擎、启动地图、输入和构建条件，说明缺失依赖。
在新的输出目录构建。实际启动产物，测试开始、交互、重置、退出。
分别报告编译、打包、启动、玩法的结果，不上传产物。
```

## 脚本实操

用 Python 3.9 或更新版本，在**解压后的仓库根目录**运行。macOS 或 Linux 如有需要把 `python` 换成 `python3`。只安装了单个 Skill 时，按实际安装路径调整命令。

### 直接试一次物件表检查

```sh
python develop-3d-game/scripts/check_room.py --plan sample-objects.csv
```

[样例 CSV](sample-objects.csv) 里有基座、信标灯和出口标牌。运行后应看到下列结果。

```text
物件表结构通过，共 3 条，1 条含空白数值。
请区分待核与不适用项，涉及编号 P03
```

`P03` 的高度特意留空。复制表格，在 `Z高度_m` 填入正数再运行，空白数值应变为 0。把编号改成重复值会触发报错。这个检查只验证数据结构，尺寸精度仍需测量。

### 检查自己的文件

下列文件名都需要换成实际输入。每个脚本都可以加 `--help` 查看参数。

| 工具 | 运行条件与边界 |
| --- | --- |
| [check_materials.py](develop-3d-game/scripts/check_materials.py) | 只读检查 glTF 2.0 / GLB 2 的贴图和 UV 绑定，不联网下载素材 |
| [check_room.py](develop-3d-game/scripts/check_room.py) | 物件 CSV 或单一 vertex、全 float32、小端未压缩的高斯 PLY |
| [review_frames.py](develop-3d-game/scripts/review_frames.py) | 需要 Pillow ≥ 10.1。比较同尺寸画面，或核查编号连续性、尺寸和亮度跳变 |
| [package_web.py](game-development/scripts/package_web.py) | 将已有的常规 Unity Web 构建打包为 ZIP。目录需含 index.html、Build 和 WebAssembly，输出放在构建目录之外 |
| [unreal_mcp.py](game-development/scripts/unreal_mcp.py) | 需要已启动的本地 UE MCP 服务。先检查编辑器日志中的地址，默认操作为查询工具列表 |

```sh
python develop-3d-game/scripts/check_materials.py lamp.glb --json
python develop-3d-game/scripts/check_room.py --ply exhibit.ply
python -m pip install "Pillow>=10.1"
python develop-3d-game/scripts/review_frames.py compare before=before.png after=after.png -o comparison.png
python develop-3d-game/scripts/review_frames.py sequence frames --start 1 --count 120 --digits 6
python game-development/scripts/package_web.py WebBuild --output demo.zip
python game-development/scripts/unreal_mcp.py --method tools/list
```

序列示例检查 `frames/000001.png` 到 `frames/000120.png`。亮度跳变提示需要人工复看，闪电等有意变化也可能被标出。

[JavaScript 示例](develop-3d-game/assets)分别演示材质对照、叶片和种植、天气响应、镜头采样。按需接入项目的 Three.js、渲染循环和相机。比如在支持 ES Modules 的项目里，下面的函数可估算雷声何时播放。

```js
import { thunderStart } from "./develop-3d-game/assets/rain-response.mjs"
console.log(thunderStart(2, 686)) // 第 2 秒闪电，距离 686 米，雷声约在第 4 秒开始
```

## 常见问题

**只有一句故事，可以用吗？** 可以。先明确玩家目标和结束条件，再做灰盒。需要详细例子时看 [Unity 点亮信标练习](game-development/references/unity-example.md)。

**能从单张照片精确还原全部尺寸吗？** 单张照片很难确定深度和遮挡。先提供一条实测尺寸和有重叠的侧面照片，再用另一条独立量测复核。3D 高斯适合复现拍摄视角，需要碰撞和交互时另做几何。

**能调用 Skill，却没法改场景？** 确认在正确的工程目录打开 Codex，编辑器正在运行，适配的连接工具已启用。要求先读回项目名、关卡和可用工具。缺少连接时仍可做设计、脚本和静态文件检查。

**可以直接把项目发到网上吗？** 发布前单独检查资产许可、署名、日志、绝对路径、密钥、照片元数据和可识别内容。对未授权的图像或工程不要调用外部服务。引擎构建、公开托管、付费生成分别确认范围。

## 参考与使用边界

工作流来源和第三方资料见 [3D 主指南](develop-3d-game/SKILL.md) 与 [UE 参考资料](game-development/references/ue-source-notes.md)。外部案例用于说明方法，仓库不分发案例工程、第三方模型、照片或录音。引入素材或代码时请核对各自的授权与署名要求。
