# UE 原生构建与浏览器试玩

按目标平台选择交付。Unreal MCP 帮助开发者操作引擎；玩家如何运行游戏由构建/部署路线决定。

## 原生应用

核对目标 OS、引擎版本、SDK/工具链、插件支持、默认地图与所需资源。不要把 Mac 上的编辑器测试记作 Windows 或手机包已通过。

先交付 Development 测试构建，通过完整流程后再按发布需求选择 Shipping。UE 的 Build、Cook、Stage、Package 分别负责代码编译、资源转换、暂存和产物封装；保存相应日志和退出结果。通过编辑器 Platforms 菜单或当前项目支持的 AutomationTool/BuildCookRun 执行，不凭印象拼接跨平台参数。

确认 **Game Default Map**、玩家/GameMode、输入、UI、资源引用和退出方式。输出目录存在后还要真正启动打包应用，测试开始、互动、结束、重开与存档；黑屏先查默认地图与日志。依据：[Epic Packaging](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project)。

macOS 的小工程验证可用当前 `RunUAT.sh BuildCookRun -Help` 核对参数；示例可核对 `-platform=Mac -SpecifiedArchitecture=arm64 -clientconfig=Development` 和 Build/Cook/Stage/Package/Archive。从产物 `Info.plist` 找到真实可执行文件，检查 Mach-O 架构、签名和实际运行结果。本机运行签名与对外发行的签名、公证分别按交付目标处理。

App Sandbox 构建的日志可能位于 `~/Library/Containers/<bundle-id>/Data/Library/Logs/<project>/`。程序初启但窗口尚未就绪时，先检查进程和该日志，再读取窗口画面。实际输入可用运行时位置读回佐证；开发构建的 `BugIt` 可保存截图和坐标，`BugItGo` 可恢复测试机位，使用前核实该版本的控制台命令。

## 网页访问：先明确运行位置

如果用户要求下载静态资源后在浏览器本地运行，先说明所选 UE 版本/扩展是否有已经验证的构建链。UE 原生包不能作为 Unity WebGL/wasm 包处理，本技能附带 `package_web.py` 不适用于它。社区 HTML5/WebGPU 分支若被明确选用，要单独验证版本、维护状态和可运行样本，不默认承诺标准 UE 工程可直接静态导出。

UE 的官方浏览器交付路线可评估 **Pixel Streaming**：UE 在主机运行和渲染，浏览器通过 WebRTC 接收音视频并回传输入。手机浏览器由此访问的是运行在主机上的游戏。依据：[Epic Pixel Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/pixel-streaming-in-unreal-engine)。

### 准备与连接

1. 明确当前引擎使用 Pixel Streaming 还是 Pixel Streaming 2，并匹配其基础设施版本；不要混用旧前端的配置和新插件。参考 [Infrastructure](https://dev.epicgames.com/documentation/unreal-engine/pixel-streaming-infrastructure)。
2. 核实主机 OS、GPU/编码器和浏览器。UE 5.8 文档包括 NVENC、AMF、Mac VideoToolbox 路径；按实机判断，不能沿用“所有 Mac 均不支持”的旧结论。参考 [版本化硬件说明](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-pixel-streaming-reference?application_version=5.8)。
3. 先让本机打包游戏可玩，再配置对应串流插件、信令/网页服务和前端。先做 loopback/LAN 验证，记录实际地址、端口、版本和启动命令。
4. 外网再处理 HTTPS、WebRTC 连通、STUN/TURN 和必要网络设置，使用项目/服务商实际支持的配置。[官方入门](https://dev.epicgames.com/documentation/en-us/unreal-engine/getting-started-with-pixel-streaming-in-unreal-engine)

### 成本与隔离

在使用付费主机前给出可检查的配置与估算：GPU 运行时长、编码/带宽、同时在线数、每位玩家独立会话还是共享实例。按既有预算和发布授权执行。免费静态托管不能替代持续运行的 UE 主机。

多人打开同一 stream 不等于每个人拥有独立游戏。确定输入控制权、会话分配、SaveGame 身份隔离和退出清理；不能把一个共享进程的存档描述成自动按浏览器隔离。编辑器 MCP 的本机控制端口不用于公网试玩。

### 真正的验收

- 记录 UE 构建、串流插件和前端版本，打开目标 URL 后从开始玩到结束。
- 电脑键鼠、手机多指、互动按钮、浏览器音频解锁与横竖屏分别实测。
- 测量首次可操作时间、游戏帧率、编码/网络延迟、画质与带宽；串流主要测延迟/带宽，不用 Unity 静态 ZIP 大小作为替代指标。
- 测试刷新、断连重进、实例重启、存档恢复，以及并发玩家的输入和状态是否串扰。
- 区分“播放器网页已打开”“已收到流”“可以交互”“公网/真机验收通过”。

## 交付清单

原生路线交付可执行包及其运行环境；串流路线另交付真实 URL、主机/信令/前端的版本与启动说明、停止方法、会话策略和运行成本。开发用 `.uproject`、源码和密钥不混进公开静态网页目录。

实际运行或权限条件不齐备时，交付已验证的本地部分与精确缺项，不把文档中的能力写成已在用户机器跑通。
