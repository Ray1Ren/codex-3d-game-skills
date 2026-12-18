# Unreal Engine：GPT / Codex + 官方 MCP

适用：选择 UE 的编辑器开发任务。依据 UE 5.8 官方文档；Unreal MCP 仍标为 Experimental。先核实实际引擎、插件和工具版本，旧版本不自动视为具备此接口。

## 连接前的最小检查

确认 `.uproject` 绝对路径、引擎版本、当前关卡、版本快照和是否存在未保存修改。需要创建新项目时可先用 Third Person 模板提供基本移动/镜头，其他题材按已有模板或控制器继续。

确认 GPT 所在的宿主支持 MCP 并能访问该机器。优先让同机 Codex 连接编辑器；研究或修改 skill 本身不需要安装 UE、改变 MCP 配置或启动服务。实际开发任务需要的安装与访问按会话授权执行。

配置开发环境时，先核对官方安装渠道、引擎版本、可用磁盘和目标平台工具链。在 macOS 上读取当前 [UE Mac 开发要求](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine?lang=en-US)，检查 Xcode 选择路径与首次启动状态，并分别实际编译一个 C++ 和 Metal 小样。`xcrun --find metal` 找到入口仍可能缺少 Metal Toolchain；仅当实际诊断要求时使用 `xcodebuild -downloadComponent MetalToolchain` 补装。不要仅为追新而升级到引擎尚不兼容的 Xcode。

在会话授权范围内自行完成下载、组件和安装路径选择。桌面工具不可用时，先检查正常连接配置，并通过官方 CLI 支持的步骤继续；确有账号、协议或系统权限环节需要用户处理时，再说明具体窗口、原因和完成标志。保留真实安装/编译结果，未启动编辑器或未调用 MCP 的阶段不能记为环境联调通过。

首次启动可能长时间编译基础着色器和载入插件。先看日志是否推进、工作进程是否存在，必要时做进程采样区分编译与卡住。端口开始监听可能早于编辑器完成初始化，以 MCP 握手和正确关卡的返回值确认可用。独立环境验证工程可使用轻量空地图，避免默认开放世界模板增加首轮初始化成本。

## 官方连接参数

以下是 [Epic Unreal MCP 文档](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8) 中核实的配置要点：

| 项目 | 当前文档约定 |
| --- | --- |
| 服务插件 | Unreal MCP，内部标识 `ModelContextProtocol` |
| 默认工具 | `AllToolsets`；也可只启用所需 toolset；Toolset Registry 为依赖 |
| 本机 endpoint | 默认 `http://127.0.0.1:8000/mcp`，实际值以 Output Log 为准 |
| 手动启动 | `ModelContextProtocol.StartServer`；端口冲突时可带端口参数 |
| 自动启动 | Editor Preferences → General → Model Context Protocol → Auto Start Server |
| Codex 配置生成 | `ModelContextProtocol.GenerateClientConfig Codex` |
| 更新工具描述 | `ModelContextProtocol.RefreshTools`，随后视需要重连客户端 |

启用所需插件并按提示重启，在 Output Log 核实启动结果。配置生成后检查日志报告的实际文件位置；已有 Codex TOML 时，生成器可能拒绝覆盖，先读现有配置并只合并所需服务项，不删除整份配置。

将 MCP 作为编辑器开发工具时，可在 `.uproject` 的插件条目上设置 `"TargetAllowList": ["Editor"]`。UE 5.8 的 `ModelContextProtocol`、`AllToolsets` 描述含实验性/NoRedist 标记，后续必须真实验证目标平台构建。`AllToolsets` 会带入多个子系统；空工程若报告缺少 `GameFeatureData` 资产管理规则，使用编辑器提供的修复或 ConfigSettingsToolset 补齐该条目，保留原有资产类型。若 GameFeatures 只因编辑器工具而启用，该规则也应标为 `bIsEditorOnly=True`；否则运行包可能因缺少 `/Script/GameFeatures.GameFeatureData` 触发 ensure。游戏实际使用 Game Features 时，应按其运行时插件与资产加载需求配置。项目只需要部分工具时也可启用相应 toolset。

自动启动属于 `EditorPerProjectUserSettings`。UE 5.8 的示例分段为 `[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]`，关键字段为 `bAutoStartServer=True`、`ServerPortNumber=8000`、`ServerUrlPath=/mcp`。优先通过编辑器设置或已发现的 ConfigSettingsToolset 修改，读回后重开工程验证；后续版本以实际设置类与 schema 为准。

Codex 支持项目级 `.codex/config.toml`（受信任项目）和用户级配置。按所需作用域添加以下服务项，保留其他设置；不要同时重复注册多份同名服务：

```toml
[mcp_servers.unreal-mcp]
url = "http://127.0.0.1:8000/mcp"
```

需要用户级注册时，当前 CLI 也支持：

```sh
codex mcp add unreal-mcp --url http://127.0.0.1:8000/mcp
codex mcp list
```

先核对实际端口与 `codex mcp --help`。从项目/工作区启动客户端；`codex mcp list` 仅证明存在配置，仍需一次 UE 只读调用证明连通。具体传输和作用域参见 [OpenAI MCP 文档](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)。原教程的 Claude Code 插件命令只适用于对应宿主，不能原样当作 Codex 命令。

宿主尚未载入新服务时，使用其正常 MCP 重载入口。需要本地诊断或当前会话无法直接调用新工具时，可使用附带的 [本机 MCP 客户端](../scripts/unreal_mcp.py)：它通过标准 HTTP 握手访问 loopback，保留服务端错误，不自动启动或修改编辑器。

```sh
python3 scripts/unreal_mcp.py --method tools/list --output ./tools.json
# 按已发现的工具 schema 将 tools/call 参数写入 JSON 文件，再调用：
python3 scripts/unreal_mcp.py --method tools/call \
  --params-file ./request.json --output ./result.json
```

这里的脚本路径相对本 skill 目录。图像或大 schema 使用 `--output` 留存文件后按需读取。HTTP 实测通过与客户端原生工具目录已刷新分别记录。

## 先发现能力，再读一次真实场景

默认工具搜索模式可能只列出 `list_toolsets`、`describe_toolset`、`call_tool`。先取所需 toolset 的实际 schema，再调用其中的工具；工具未铺开显示不等于服务没有能力。不同版本/第三方桥接器的工具名和参数不混用。

只读确认当前关卡、主要 Actor、Player Start、玩家类/输入映射、可用资产和新日志，结果必须对应真实工程。接着在独立测试地图中做一次可恢复的小修改，读回属性、保存并重新检查，确认命令真正作用于编辑器。不要把网页视频里其他插件的自动游玩能力算在当前 MCP 上。

部分版本的返回是 `content[].text` 中的 JSON；属性查询的 `returnValue` 还可能是一段 JSON 字符串。按实际结构解析。`CaptureViewport` 的 schema 将姿势和标注列为可选，部分版本可能需要显式传入 `captureTransform: null`、`annotations: null`、`bShowUI: false`；遇到 `needs a default value` 时根据服务端诊断补全参数。

独立空工程需要建立首张地图而现有工具集未提供创建功能时，可通过官方编辑器 Python 入口调用 `LevelEditorSubsystem.new_level` 和 `save_current_level`，再接回 MCP 继续操作。`-ExecutePythonScript` 默认在脚本结束后关闭编辑器；需要继续联调时，可按版本检查 `unreal.EditorPythonScripting.set_keep_python_script_alive(True)`。脚本应检查并复用已有地图，避免重建覆盖。

## 修改与验证节奏

- 编辑场景或蓝图前确认已退出 PIE/Simulate，且相关编译/资产导入已结束。运行时测试只用当前工具明确支持的能力。
- 同一编辑器的工具调用默认顺序执行，先读结果再提交依赖操作。特别是同一资产、关卡、编译/保存不能重叠；并发能力随版本变化，不据一篇教程推断可任意并行。
- 查看 MCP 的 `isError` 及结果内的状态/编译消息；请求返回不代表工作成功。属性批量修改失败可能已写入部分字段，失败后先读回再恢复。蓝图需要编译、检查结果并保存；C++ 反射声明变化按构建要求重编译/重启，不把 Live Coding 当作所有变化的保证。
- 普通关卡中的 Actor 随地图保存，`save_actor` 仅适用于独立外部 Actor 资产。保存返回值之外，重新加载地图并读回对象与属性；某些版本中 `AssetTools.save_assets([])` 的实现调用保存脏包后直接返回 true，因此尤其需要检查文件与重载结果。
- 每个小批次留下修改对象清单、起点或互动机位截图、新 Output Log、实际 Play 检查结果。无需为每个摆放动作添加一套测试框架。
- 重复失败时保留复现、日志和差异，先定位原因再缩小任务或恢复本轮改动。编辑器 Undo 不是二进制资产恢复方案。

开发 MCP 默认用于本机控制，官方实现没有认证层。保持 loopback，不把它当作玩家入口、Pixel Streaming 服务或直接公开的 API。若需要远程/运行时 MCP，作为独立连接设计处理。

提交工程前检查自动生成的 Config：例如 Android File Server 可能写入本机 `SecurityToken`。按项目平台保留所需插件和配置，访问凭据按既有方式留在本机；日志与配置检查只输出所需字段。

## 按需求逐个实现系统

| 阶段 | UE 工作对象 | 实际通过条件 |
| --- | --- | --- |
| 行走灰盒 | Level、Player Start、GameMode、Character、碰撞、Camera/Spring Arm | 从出生点走到目标，镜头和碰撞正常 |
| 一个规则闭环 | Blueprint/C++、Enhanced Input、UMG、状态/SaveGame | 互动改变状态，提前结束受限，重开能恢复初态 |
| 同伴或敌人（需要时） | 导航、AI Controller、Behavior Tree/StateTree 或项目既有方案 | 跟随/巡逻/追逐符合需求，不卡路线，状态可结束 |
| 角色与正式外观 | Skeletal Mesh、Skeleton、AnimBP、IK Retargeter、材质 | 待机/移动/转向/互动通过，原有玩法保持 |
| 构建 | 默认地图、目标平台、Cook/Package | 实际打包游戏从开始到结束可玩 |

不把文章中的收集球、战斗和敌人当作所有项目必做功能。每项需求采用项目适合的系统，不以技术名词数量衡量完成度。

## PCG 必须验证真实图

需要程序化植被/道路/场景时，先发现并加载 PCG Toolset 和项目提供的 `Skill_PCGGraphGeneration`，阅读与任务接近的例图，再做小范围图修改。需要属性检查时使用可用的 Data View 工作流，避免把全部点数据塞入上下文。[Epic PCG 指南](https://dev.epicgames.com/documentation/unreal-engine/working-with-pcg-and-llms-using-unreal-mcp-in-unreal-engine?lang=en-US)

完成证据应包括 PCG 图资产路径、关键规则/节点、生成结果，以及修改输入后可以再生成的结果。道路和互动区域采用明确排除规则。缺少图工具/技能时说明所缺能力，保留现有实现；用户同意改为手动布景后才更改验收目标。

## 单功能任务写法

给出当前项目/关卡、对象与资产路径、允许改动的系统、应保留的已验收行为、完成条件和验证方式。例如：

> 使用 UE 与当前可用 MCP，在指定灰盒关卡实现路标互动。先核对玩家、输入与路标对象；靠近时显示提示，互动后更新任务并保存进度。保持现有移动和镜头。读取每次编译结果，报告变更资产，并验证靠近/离开、重复互动、重开与读档。若缺少必要工具，指出缺口与下一步。

错误报告按“复现步骤、预期、实际、日志/截图、当前版本”组织。先找原因，再针对受影响模块修正。
