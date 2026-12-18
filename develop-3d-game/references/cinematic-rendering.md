# 电影级渲染与交付

先明确目标硬件、画幅、帧率、时长和互动要求。保留玩家控制的游戏先测帧时间，预渲染镜头先锁路径和节奏。两种交付共用单位、资产、灯光关系、天气事件和固定对照机位，分别保存渲染配置与验收结果。

## 运镜与对焦

- 先用低清预演确定起幅、揭示地标、近距离遮挡与落幅。沿弧长控制移动，减速看水面时自然缩短步幅。步态相位取累计路程，站定后收住起伏，足音与落脚点同步。转向、俯仰和持机漂移分开调，不让摄像机直接复制每级台阶的高度跳变。
- 用视线目标引导注意，提前引入关注点，转弯限制角速度与加速度。焦距改变视角，对焦距离决定清晰平面，光圈控制虚化。用相机前轴上的目标深度而非斜距对焦，正值区间可在对数距离上平滑。检查焦点跨遮挡物是否跳变。出林仰视、闪电和暗处过渡用有恢复时间的曝光曲线。
- 游戏保留输入响应，谨慎使用强摇晃、景深和动态模糊。运动镜头在实际速度下检查碰撞、翻转与视觉舒适度，UI 在镜头后处理之后合成。

## 实时路径

1. 在同一设备和分辨率分别测冷启动、着色器预热后、最密植被、近水转身和雷击。记录 CPU、GPU、帧时间中位数和 p95/p99、显存或纹理占用。60 fps 预算约 16.7 ms，30 fps 约 33.3 ms。说明采样窗口与浏览器或引擎，无法实测的指标留空。
2. 缓存常用材质变体，剔除不可见实例，稳定阴影投影范围与阴影纹素。为形变叶片补上前帧位置或降低历史权重。运动矢量、深度不一致、反射换面与闪电会造成历史拖影，按置信度拒绝或重置历史。
3. 预算紧时依次实测降低远处阴影、微小植被密度、反射步数或分辨率、体积雾步数。保留主景剪影、近景透光、真实水线和交互反馈。每次改单项并在同一段路复测。录制回放与实时跑出的帧率分开汇报。

## 离线路径

Blender 优先使用相机对焦对象、光圈、快门、运动模糊和渲染采样，检查变形运动是否被引擎记录。用脚本固定种子和场景帧率，必要时用 `scene.frame_set` 和 `subframe` 读取子帧。自建 Three.js 渲染器可复制 [shot-sampling.mjs](../assets/shot-sampling.mjs)。下例的场景求值和 HDR 累加函数由项目实现。

```js
import {shotSamples, sampleCamera} from "./shot-sampling.mjs";
const shot = {frame:120, fps:60, count:16, shutter:180, apertureRadius:.004, seed:9};
clearLinearTarget();
for (const s of shotSamples(shot)) {
  const {scene, camera, focus} = evaluateAt(s.time);
  const view = sampleCamera(camera, s, focus, 1920, 1080);
  accumulateLinear(scene, view, s.weight);
}
resolveDisplayOnce();
```

- `frame` 从 0 起。`shutter` 用角度，180° 在 60 fps 下曝光约 1/120 秒。采样以帧时刻为中心，首帧前要预留时间或明确边界处理。`apertureRadius` 按场景米制指定镜头采样盘半径。固定种子和样本顺序，单样本用中央针孔预览。多样本分别采快门时间、像素内位置和均匀光圈圆盘。
- `evaluateAt` 以绝对时间更新相机、运动物体、风雨、闪电、蒙皮和阴影。提供无父节点、已更新投影的透视相机及正的对焦深度。每个样本从原相机构造平移与偏轴投影，避免旋转镜头去追焦。不要在样本相机上再次调用 `updateProjectionMatrix()` 覆盖偏移。复核近、焦、远三层的弥散程度。
- 需要柔和天光时按天空分区轮换方向，对冠层光隙分配更多样本并按立体角和抽样概率校正能量。阴影投影随样本更新，深度预通道、透空和动画一致。分开保存历史颜色和深度，避免同一缓冲同时读写。考虑雾的透过和入散射，反射、透明与雨层按实际深度合成。
- 用线性浮点 HDR 目标累加，样本权重和为 1。设定并记录极亮异常点的处理，保留闪电和高光层次。统一处理曝光、泛光、AgX 或项目色调映射、显示转换和一次细颗粒。不要平均已经压缩的 sRGB 截图。先试最近、最快和最亮帧，以加倍采样对照噪点、雨丝和阴影收敛，再决定全片参数。

## 可续渲交付

记录版本、种子、分辨率、帧率、预期首帧和总数、采样及音频起点。按左闭右开区间分批出图，临时文件完整写入后改名。续渲前核对参数与可解码性，复算历史预热段，跨批检查相同帧和接缝。以 60 fps、30 秒、六位编号 PNG 和已对齐的音轨为例，按真实工程替换以下参数。

```sh
S="."  # 在 develop-3d-game 目录中运行
uv run --with pillow python "$S/scripts/review_frames.py" sequence frames \
  --start 0 --count 1800 --digits 6 --size 1920 1080
ffmpeg -n -framerate 60 -start_number 0 -i 'frames/%06d.png' -i mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -t 30 film.mp4
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,avg_frame_rate,nb_read_frames,start_time,duration -of json film.mp4
ffmpeg -v error -xerror -i film.mp4 -map 0:v:0 -map '0:a?' -f null -
```

- [序列检查](../scripts/review_frames.py)支持 `--prefix`、`--suffix .jpg` 等，按显式范围查缺首尾、坏图与尺寸错误，异常返回非零。以 `--jump 0.12` 调相邻帧平均显示亮度跳变提示阈值。它适用于常规显示图，线性 EXR 用原渲染工具检查并另出预览。修复错误后再编码。无声片移除音轨输入和映射。使用准确分数帧率，按实际帧数求时长，确认有意裁切的音尾。
- 查突变帧前后的小段，排除有意剪切与雷击。镜头抖动可在静态背景区域用相位相关估计相邻帧平移，与预定轨迹比较。亮度检查不检测重复帧、穿插和音画错位。按目标速度看全片，检查起落幅、运动拖尾、色彩、雷声传播、脚步和尾音。记录实际帧数与音视频时长。

## 案例依据

Rainforest 的 `forest/take.js`、`forest/light.js`、`forest/render.js` 展示相机时序、天空采样和成像，`forest/cut.js`、`cloud/render.py`、`cloud/check.py`、`cloud/encode.py` 展示分段和编码。该片发布参数为 1920×1080、60 fps、30 秒、每帧 96 个子帧。60 fps 描述成片播放速度，不能据此推算游戏实时性能。
