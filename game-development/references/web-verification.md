# Unity Web 构建、输入与验证

仅用于 `engine=unity` 的浏览器本地运行路线；UE 原生应用和 Pixel Streaming 参见 [UE 交付](unreal-delivery.md)。

## 构建与加载壳

1. 检查当前 Editor、Web 模块、场景列表、目标平台与具体 Quality 的渲染资产。CLI 连接成功不等于脚本没有错误，构建窗口消失也不等于成功。
2. 从 BuildReport 和实际输出确认结果，保存错误/警告数。区分报告总大小、实际传输文件大小、ZIP 大小；ZIP 压缩不会自动成为 HTTP 传输压缩。
3. 加载壳保留进度、失败信息与重试，canvas 随 viewport 变化，阻止游戏区默认右键菜单和触屏滚动。DPR 上限依据清晰度与目标设备表现选择，不能固定当成通用最佳值。
4. Unity 重新构建可能覆盖 index.html。用模板或可重复脚本恢复自定义壳；实际引用的 loader/framework/data/wasm 文件从当前输出发现，兼容当前压缩后缀，不能盲猜旧文件名。
5. 给资源 URL 加内容指纹，避免重载旧缓存。若用 productVersion 参与缓存隔离，另外验证存档位置和迁移，不能为清缓存意外丢掉存档。
6. 本地基线可以使用未压缩文件。公开托管时，根据服务器的 Content-Encoding、MIME 与 Unity 解压 fallback 配置验证 gzip/Brotli；未配置相应响应头的静态服务器不能直接当作压缩已通过。

## Web 输入与初始化

WebGL 中 `Touchscreen.current != null` 可能在桌面也成立，不应单独用于判断手机。可由网页的 pointer coarse / maxTouchPoints 提供提示，并支持显式触屏预览开关。触屏设备仍可能接键鼠，应按产品需要支持输入切换。

`createUnityInstance(...).then(...)` 可能早于某个 MonoBehaviour 的 Start/UI 初始化。网页 SendMessage 的接收方法先存状态，待 UI 就绪再布局；或者由 Unity 在初始化完成后调用桥接函数。不要在组件尚为空时立即刷新布局。

uGUI 摇杆先用 RectTransformUtility 转换坐标，再以矩形中心为零点，不能假定 pivot 必然是中心：

```csharp
RectTransformUtility.ScreenPointToLocalPointInRectangle(rect, e.position, e.pressEventCamera, out var local);
local -= rect.rect.center;
var value = Vector2.ClampMagnitude(local / radius, 1);
```

对每根手指保存 pointerId；放开、禁用、暂停与失去焦点时复位。右侧镜头区避免遮挡互动按钮。手机真机检查边走边转镜头的多指行为，鼠标模拟不证明多指已通过。

字体用真实中文字符串验证，保留字体许可。短流程可按所有 UI/对白字符做静态子集；动态输入或后续内容需 fallback/动态覆盖策略，不能只让开场不缺字。

## 画面为空时按证据定位

- 等 Unity splash 结束，再检查场景；加载遮罩隐藏可能早于实际场景就绪。
- 先读异常。再检查相机启用、位置/朝向、裁剪层、可见 Renderer、材质/Shader、当前图形 API、实际 Quality 及其 RenderPipelineAsset。
- URP 的桌面资产和 Web/Mobile 质量资产可能不同。设置了某个资产不代表构建正在使用它。
- 若证据指向上采样/后处理路径，可临时用 renderScale=1、Linear 上采样等简化基线隔离；再次观察真实世界是否出现。FSR 被裁剪的提示可能在没有使用该效果时也出现，不应一概当作所有空白画面的根因。
- 先缩小问题，再修改配置；不要同时改 API、管线、材质与后处理而失去因果依据。

## 分层验证

| 层级 | 实际行为 | 证据 |
| --- | --- | --- |
| Editor | 帧数变化、移动、互动范围、状态限制、同伴、保存/继续/重置 | Console、状态记录、截图 |
| 桌面浏览器 | 真实 canvas 从菜单到结束；键鼠、镜头、刷新恢复 | 构建指纹、操作路径、网页截图、控制台 |
| 手机尺寸预览 | 如 390×844 / 844×390；摇杆、镜头、按钮、对话与旋转 | 实际 CSS viewport、canvas 尺寸、截图；标记模拟输入 |
| 手机真机 | 型号/系统/浏览器、触控、多指、安全区域、音频、加载/帧率/内存 | 真机实测记录；用户反馈也标明来源 |
| 托管网页 | 实际 HTTPS URL 加载、文件类型/压缩、存档与刷新 | 部署 URL、版本、访问与错误记录 |

使用当前环境支持的浏览器工具进行真实 UI 操作。编辑器中的测试入口可验证状态机，但浏览器通关不要靠注入隐藏游戏状态替代操作。

浏览器缩放会影响尺寸模拟与坐标。遇到截图边缘留白或点击偏移，核对 CSS viewport、canvas client/buffer 尺寸和浏览器缩放；不要立刻改游戏布局。临时视口结束后恢复。

新构建必须重载；控制台可能跨刷新保留日志，按指纹/来源 URL/时间区分旧错误与新错误。记录警告与例外，不把“0 个运行时错误”写成“没有任何警告”。

## 交付记录建议

记录 buildFingerprint、Editor/API、构建结果/错误/警告、测试设备与输入方式、每项通过/失败/未测、截图路径、控制台文件、传输大小与性能测量条件。没有数据的性能项保持未测。

本机审阅服务可仅绑定 loopback。需要同 Wi-Fi 手机测试时，单独以构建目录启动 LAN 服务，发现当前局域网 IP，并说明电脑与服务需保持运行；不要把包含账号或源码的整个项目根目录直接暴露到 LAN。

PlayerPrefs/浏览器存储按来源与持久化路径隔离，换域名、端口、浏览器或托管路径后要重新验证。localhost 成功不能代替公网 URL 成功。

## Unity Web ZIP 打包

在 skill 目录运行，或使用脚本绝对路径：

```sh
python3 scripts/package_web.py /absolute/path/to/WebBuild --output /absolute/path/to/releases/demo.zip
```

此脚本只打包常见自包含 Unity Web 输出；要求根目录 `index.html`、`Build/` 和 WebAssembly 文件。额外根级运行时依赖用 `--include` 显式列出，覆盖已有 ZIP 需 `--overwrite`。自定义路径、Addressables 或 CDN 项目先审查实际依赖，再调整清单。脚本不会编译工程、部署网站，也不生成 UE 的原生包或 Pixel Streaming 服务。
