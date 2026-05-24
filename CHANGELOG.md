# Changelog

## v0.2.0-stable-baseline — Mello Orbit 稳定基线 (2026-05-24)

- 项目对外名称同步为 **Mello Orbit**，角色名称为 **Lumo**。
- 确认当前稳定离线 MVP：透明置顶桌宠、拖拽、右键菜单、气泡文本、位置记忆、表情状态、Lumo v2 皮肤、本地语言库和 PyInstaller 打包均已验证。
- 仓库基线不包含构建产物、虚拟环境、日志、密钥、本地用户偏好或私有调试配置。
- 未来路线保留：动态与语言优化、外观精修、Activity Awareness、可选 DeepSeek API 对话。

## v0.5.0 — 动态生命感 + 本地语言库 (2026-05-24)

### 动画系统重调

- **轨道动画肉眼可见**：orbit SVG 线宽 +60%、opacity +75%、速度 idle 7.7s/圈、双光点
- **呼吸可感知**：inner_glow 幅度扩大 (0.28-0.78)、body scale 联动 ±1.5%、ease_sin 平滑曲线
- **漂浮自然化**：双频叠加 sin 波消除机械感、各状态幅度差异化
- **阴影联动**：opacity + scale 随漂浮高度变化
- **自然眨眼**：idle + sleepy 支持、双眨 18%、sleepy 慢眨眼
- **全部参数化**：ANIM 字典集中管理（orbit_speed / breath_period / float_amp / blink_min/max 等）

### 语言库扩充

- dialogue.json 从 34 句 → 203 句 (+497%)
- 新增 greeting (15)、task_complete (20) 两类
- 防重复队列 (最近 8 条不重复)
- 角色语言风格：温和、安静、自然短句

### 开发工具

- 右键 → 开发工具 → 轨道增强预览（速度 ×2.5 亮度 +40%）
- 完善状态预览菜单（10 种状态）

### 修改文件

`pet_window.py`、`expression_controller.py`、`dialogue_service.py`、`orbit_back.svg`、`orbit_front.svg`、`zh_cn.json`

## v0.4.0 — lumo_v2 深度精修

- 配色去图标化（低饱和雾青白 + 微紫底调）
- 胶囊形眼睛 + 双高光 + 眼睑
- 前后分层轨道 + 动画
- inner_glow 呼吸 + 阴影动态

## v0.3.0 — lumo_v2 首次皮肤

## v0.2.0 — 视觉精修 + DLL 修复

## v0.1.0 — 初始版本
