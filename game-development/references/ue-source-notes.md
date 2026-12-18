# UE 开发参考资料

参考 [Rewind 教程](https://x.com/rewind02/status/2107063404691132663) 了解从只读验证、灰盒到角色与玩法的顺序。具体能力以所用版本和实际工具清单为准。

## 交叉核对与采用范围

| 来源 | 用于本 skill 的内容 |
| --- | --- |
| [Epic Unreal MCP，UE 5.8](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8) | 官方 Experimental 插件、服务与工具集分工、Codex 配置、工具发现、连接与调用约束 |
| [OpenAI MCP 配置](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) | 本地 Codex 的 Streamable HTTP 支持、项目/用户配置作用域。可核对 `codex mcp add --help` |
| [Epic PCG + LLM](https://dev.epicgames.com/documentation/unreal-engine/working-with-pcg-and-llms-using-unreal-mcp-in-unreal-engine?lang=en-US) | 加载 PCG 工具集和图生成技能，参考现有图，小步验证 |
| [Epic Packaging](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project) | 原生构建阶段、Game Default Map 与运行产物验证 |
| [Epic Pixel Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/pixel-streaming-in-unreal-engine) | 服务端运行 UE，WebRTC 向网页传输音视频与输入 |
| [Pixel Streaming 硬件与版本](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-pixel-streaming-reference?application_version=5.8) | 编码器/OS 要按当前版本核对，含 Mac VideoToolbox 路线；Pixel Streaming 2 参数差异 |
| [Pixel Streaming Infrastructure](https://dev.epicgames.com/documentation/unreal-engine/pixel-streaming-infrastructure) | 前端/服务基础设施与引擎版本匹配 |
| [FBX 骨骼导入](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine)、[IK Retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine) | Skeletal Mesh/Skeleton 与重定向验证 |

“官方文档支持”不等于“当前用户机器已连接”。实际执行时仍需验证已启用插件、真实 endpoint、工具 schema、当前关卡、编辑器可操作状态和打包产物。UE 内置 MCP 没有为本项目自动完成权限、登录或发布配置。

参见 [Unreal MCP 工作流](unreal-mcp-workflow.md) 和 [本地客户端](../scripts/unreal_mcp.py)。
