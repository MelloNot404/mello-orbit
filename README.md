# Mello Orbit

Mello Orbit 是一个使用 Python 3.11+ 和 PySide6 开发的 Windows 桌面桌宠项目。角色名称为 Lumo，定位是安静、有呼吸感的桌面数字生命体伙伴。当前版本为 `v0.2.0-stable-baseline`：稳定离线 MVP，不接入任何大模型、在线 API、账号系统、埋点、广告、云同步或自动更新。

## 当前文件结构

```text
MelloPet/
  assets/
    dialogue/zh_cn.json          本地气泡文本
    skins/lumo_v2/               默认原创 Lumo v2 皮肤
      skin.json                  皮肤配置
      base/                      身体、阴影、外环
      expressions/               眼睛、嘴巴、腮红
      effects/                   光点、专注环、困倦提示、拖拽反馈
  config/                        默认配置模板
  scripts/                       本地素材生成和 GUI 烟测脚本
  src/mellopet/
    core/                        状态机
    character/                   皮肤加载和表情渲染
    services/                    本地对话、偏好、AI 服务编排
    providers/                   none/local/api Provider 接口预留
    pet_window.py                桌宠窗口、菜单、拖拽、交互
    bubble.py                    气泡窗口
    config.py                    位置配置
    ai_config.py                 模型配置
  tests/                         单元测试
  MelloPet.spec                  PyInstaller 打包配置
```

## 原创角色 Lumo

Lumo 是当前默认皮肤：一个小巧、圆润、软弹的智能小圆球生命体。它的定位是安静陪伴学习和工作的桌面小助手，气质偏温和、聪明、简洁，并带有轻微未来科技感。

配色为低饱和薄荷青绿和青蓝渐变，表情使用深蓝灰，辅助光效使用低透明浅青色，害羞和开心状态使用轻微暖色腮红。角色由圆润球体、柔和高光、半透明状态环、简洁五官和少量光点组成。

这个角色是为 Mello Orbit 创建的原创占位形象，没有复制、描摹或复刻任何品牌 logo、官方图标、标志性纹样、官方吉祥物或特定产品视觉结构。尤其没有仿制 OpenAI、ChatGPT、Codex 或其他 AI 产品图标。

## 当前功能概况

- 透明悬浮桌宠窗口，置顶显示，无普通窗口边框。
- 左键拖拽并保存位置，下次启动恢复。
- 右键菜单：打招呼、待机动作、安静模式、恢复默认位置、表情预览、开发工具、重置本地偏好、暂时隐藏、退出程序。
- Lumo v2 本地 SVG 分层皮肤，包含 orbit、inner_glow、shadow、blink、表情与状态效果。
- 本地中文语言库，当前为 203 条，带最近文本防重复机制。
- 基础 AI 架构预留为 `none/local/api` Provider，当前实际模式为 `none`，不联网、不需要 API Key。

## 表情与状态系统

当前已实现或预留以下状态：

- `idle`：默认待机，轻微浮动，偶尔眨眼。
- `happy`：单击触发，开心表情、轻微压缩回弹，并弹出本地气泡。
- `excited`：右键表情预览触发，未来可用于打卡或任务完成。
- `thinking`：右键表情预览触发，未来可用于模型思考中。
- `confused`：右键表情预览触发，用于验收疑惑表情。
- `sleepy`：长时间无操作后进入，点击后唤醒。
- `focused`：右键表情预览触发，未来用于番茄钟或陪学。
- `drag`：按住并拖动时触发。
- `shy`：短时间连续点击触发。
- `sad`：右键表情预览触发，温和低落状态。
- `quiet`：右键菜单开启安静模式，降低动作幅度和打扰感。

状态优先级：拖拽优先于普通表情；临时状态结束后回到 `idle` 或 `quiet`；`sleepy` 可被点击打断；安静模式不阻止用户主动点击反馈。

## 本地素材和皮肤规范

默认皮肤位于：

```text
assets/skins/lumo_v2/
```

每套皮肤建议包含：

```text
assets/skins/<skin_id>/
  skin.json
  base/
    body.svg
    glow_ring.svg
    shadow.svg
  expressions/
    eyes_idle.svg
    eyes_blink.svg
    eyes_happy.svg
    eyes_excited.svg
    eyes_thinking.svg
    eyes_confused.svg
    eyes_sleepy.svg
    eyes_focused.svg
    eyes_drag.svg
    eyes_shy.svg
    eyes_sad.svg
    mouth_idle.svg
    mouth_smile.svg
    mouth_happy.svg
    mouth_confused.svg
    mouth_sleepy.svg
    mouth_sad.svg
    blush.svg
  effects/
    sparkle.svg
    thinking_indicator.svg
    focus_ring.svg
    sleepy_indicator.svg
    drag_effect.svg
```

`skin.json` 需要声明皮肤名称、作者、素材路径、状态使用的素材层和默认缩放参数。新增皮肤时复制 `lumo_v2` 文件夹，改名为新的 `skin_id`，替换 SVG 和 `skin.json` 即可。资源缺失或配置损坏时，程序会回退到默认 Lumo v2；如果默认皮肤也不可用，会使用程序绘制的简易回退形象。

打包后的 exe 会优先读取 `MelloPet.exe` 同级目录下的 `assets` 文件夹，便于直接替换皮肤；如果外部 `assets` 不存在，则使用打包内置素材。

## 本地配置与偏好记录

运行时用户配置保存在本机用户目录，例如 Windows 的 `%LOCALAPPDATA%\MelloPet\`。当前记录：

- 桌宠窗口上次位置；
- 当前选择的皮肤；
- 是否启用安静模式；
- 动画开关和动画强度预留；
- 气泡风格；
- 点击、拖拽、预览等简单互动次数；
- 最近一次使用时间；
- 学习计时和连续陪学天数字段预留。

这些记录只保存在本地，不上传、不联网、不采集不必要的隐私信息。当前所谓“越用越顺手”只来自本地偏好和状态记录，不是 AI 自动训练，也不是云端学习。

右键菜单提供“重置本地偏好”。也可以手动删除 `%LOCALAPPDATA%\MelloPet\` 下的配置文件进行清理。

## 离线运行说明

当前版本运行时不会访问网络，不需要 VPN，不需要账号登录，不需要 API Key。程序只读取本地代码、素材和配置。第三方依赖只在开发安装或打包前使用，exe 运行时不需要在线服务。

## 未来模型接入架构

MelloPet 将基础桌宠层和智能能力层解耦：

- 基础桌宠层：UI、动画、表情、状态机、拖拽、菜单、气泡、本地配置、本地素材加载。
- 智能能力层：`services/ai_service.py` 和 `providers/`，用于未来接入模型。

当前支持的模型模式设计：

- `none`：默认模式，当前实际使用。只使用本地语句库，不启用模型。
- `local`：未来连接用户本机模型服务。当前仅预留接口，不真实调用。
- `api`：未来连接用户自行配置的 OpenAI 兼容 API。当前仅预留接口，不真实调用。

模型配置保存在本地 `model_settings.json`，包含 `mode`、`model_name`、`base_url`、`api_key_env`。当前不需要任何 API Key；未来也不应把 API Key 硬编码进代码，应从环境变量或本地安全配置读取。

即使未来出现模型未安装、服务未启动、断网、API Key 错误、响应超时或调用失败，基础桌宠也应继续启动并回退到本地语句和基础互动。

## 当前路线图

1. 动态与语言优化：继续打磨 orbit、呼吸、眨眼、漂浮节奏和本地语言库。
2. 外观精修：在保持 Lumo 原创方向的前提下微调皮肤层次、表情过渡和高 DPI 显示。
3. Activity Awareness：未来可选加入本地活动感知，但不在当前稳定基线中实现。
4. 未来可选 DeepSeek API 对话：通过 `api` Provider 接入用户自行配置的兼容 API；默认仍保持 `none` 离线模式。

## 安装依赖

建议使用 Python 3.11 或更高版本：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

## 运行

```powershell
python -m mellopet
```

## 打包 exe

```powershell
pyinstaller MelloPet.spec --noconfirm --clean --distpath dist --workpath build
Copy-Item -Recurse -Force assets dist\MelloPet\assets
Copy-Item -Recurse -Force config dist\MelloPet\config
```

打包成功后入口通常位于：

```text
dist/MelloPet/MelloPet.exe
```

## 常见问题

- 角色不显示：检查 `assets/skins/lumo_v2/skin.json` 和 SVG 是否存在。缺失时程序会尝试回退。
- 替换皮肤后异常：先确认 `skin.json` 中的素材路径与文件名一致。
- 想清空本地偏好：右键选择“重置本地偏好”，或删除 `%LOCALAPPDATA%\MelloPet\`。
- 不想被打扰：右键开启“安静模式”。
- 模型状态为 none：这是当前版本的默认设计，不会联网，也不需要 API Key。
