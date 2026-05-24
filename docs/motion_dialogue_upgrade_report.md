# MelloPet 动态与语言升级报告

## 本轮目标

在不改变角色外观风格的前提下，强化桌宠的"动态生命感"和"本地语言陪伴感"。

## 修改文件清单

### 代码（3 个）

| 文件 | 改动 |
|---|---|
| `src/mellopet/pet_window.py` | 全面重写动画系统：参数化 ANIM 配置、自然眨眼(含双眨)、有机浮动(双频叠加)、轨道相位、呼吸联动、开发工具菜单 |
| `src/mellopet/character/expression_controller.py` | render() 新增 `orbit_brightness` 参数；body 层加入呼吸联动 scale 调制；轨道/glow/shadow 效果增强 |
| `src/mellopet/services/dialogue_service.py` | 新增 8 条历史防重复队列；`random_line()` 支持 `avoid_repeat` 参数；`recent_lines()` 查询接口 |

### 素材（2 个）

| 文件 | 改动 |
|---|---|
| `assets/skins/lumo_v2/layers/orbit_back.svg` | line 0.9→1.5px，opacity +60%，新增 glow filter |
| `assets/skins/lumo_v2/layers/orbit_front.svg` | line 1.0→1.6px，opacity +75%，主粒子 1.8→3.0r，新增次粒子 |

### 数据（1 个）

| 文件 | 改动 |
|---|---|
| `assets/dialogue/zh_cn.json` | 从 42 句扩充至 211 句，新增 greeting / task_complete 两类 |

## 一、轨道动画增强

### 问题
v0.4 轨道虽然代码写了旋转，但正常尺寸下几乎看不到运动（1px 线宽 + 过低 opacity + 过慢速度）。

### 修复

| 手段 | 改动 | 效果 |
|---|---|---|
| 线宽 | 0.9→1.5 (back), 1.0→1.6 (front) | 正常尺寸下肉眼可见纤细弧线 |
| 透明度 | 整体 +60~75%，最高 opacity 0.22→0.55 | 明暗对比增强 |
| 速度 | idle 120→77 ticks/圈 (~7.7s) | 明显但不过快 |
| 轨道光点 | 1 个→2 个，主粒子 3.0r | 光点沿轨道运动更易被察觉 |
| 动画差异 | focused 减速 (142 ticks)、drag 加速 (40 ticks)、happy 颤动 | 各状态轨道路径不同 |

### 各状态轨道速度

| 状态 | 周期 | 特点 |
|---|---|---|
| idle | ~7.7s | 安静优雅环绕 |
| happy | ~5.5s + sin 颤动 | 点击后短暂波动 |
| focused | ~14s | 更慢更稳 |
| sleepy | 无轨道 | 光感减弱 |
| drag | ~4s (+滞后倾斜) | 更快、有失重感 |
| shy | ~10s | 比 idle 略慢、收敛 |

### 开发验证工具
右键菜单 → 开发工具 → "轨道增强预览: ON"
- 速度 ×2.5，亮度 +40%
- 方便肉眼确认轨道确实在动
- 正式运行默认 OFF

## 二、呼吸与内部光感

### 问题
v0.4 的 inner_glow 呼吸幅度太小（0.3-0.7），正常观察时几乎不可见。

### 修复

| 手段 | 改动 |
|---|---|
| 呼吸幅度 | idle 0.28-0.78（原来 0.3-0.7），sleepy 0.15-0.38 |
| 平滑曲线 | `ease_sin()` 带轻微极值展平，避免线性机械感 |
| body 联动 | body 层随 breath 值 scale 1.0±1.5%，形成微呼吸感 |
| 各状态差异化 | happy 更快更深 (0.35-0.85)，focused 更克制 (0.30-0.65)，sleepy 更缓更暗 (0.15-0.38) |

各状态呼吸周期：idle 2.2s, happy 1.8s, focused 2.8s, sleepy 3.5s, drag 2.0s, shy 2.4s。

## 三、漂浮与阴影

### 问题
v0.4 的上下浮动是简单 sin 波，看起来机械。阴影几乎不变化。

### 修复

- **双频叠加浮动**：主波 sin + 二次谐波 (2.3× 周期、0.35× 幅度)，打破规律感
- **浮动幅度差异化**：idle 4px, happy 5px, focused 1.5px, sleepy 2px
- **阴影联动**：opacity 随 float_offset 微调，scale 随高度变化（越高越宽越淡）
- **body scale**：呼吸同步 scale 变化，悬浮感更完整

## 四、眨眼与微动作

### 问题
v0.4 只有 idle 时固定频率眨眼，其他状态不眨眼。

### 修复

- **idle + sleepy 都支持自然眨眼**
- **随机间隔**：idle 38-95 ticks, sleepy 60-150 ticks
- **双眨**：18% 概率执行双次快速眨眼
- **sleepy 慢眨眼**：blink duration 4 ticks (vs 2)，模拟倦意
- **shy 腮红**：进入 shy 状态后 tick 驱动的自然显示（通过 state machine preview 触发）
- **happy 弹跳**：点击后身体轻盈回弹

## 五、动画参数化

所有动画参数集中在 `pet_window.py` 顶部的 `ANIM` 字典中：

```python
ANIM = {
    "idle": {
        "orbit_speed": 0.013,     # phase/tick
        "breath_period": 22,      # ticks/cycle
        "breath_min": 0.28,
        "breath_max": 0.78,
        "float_period": 7.5,
        "float_amp": 4.0,         # pixels
        "blink_min": 38,
        "blink_max": 95,
        "blink_dur": 2,
        "orbit_brightness": 1.0,
    },
    "happy": { ... },
    "focused": { ... },
    ...
}
```

每个状态有独立的一套参数。后续 Codex 只需修改这些数值即可调整所有动画行为。

## 六、语言库扩充

### 分类与句数

| 分类 | 旧版 | 新版 | 说明 |
|---|---|---|---|
| idle | 4 | **31** | 轻松自然日常陪伴 |
| happy | 4 | **20** | 被点击后轻微开心 |
| shy | 3 | **15** | 连续点击害羞反馈 |
| focused | 3 | **31** | 简短安静陪学 |
| sleepy | 3 | **16** | 困倦安静等待 |
| drag | 2 | **12** | 被拖动轻微惊讶 |
| quiet | 3 | **15** | 安静不打扰 |
| greeting | 0 | **15** | 启动/初次见面 |
| task_complete | 0 | **20** | 任务完成预留 |
| excited | 3 | 8 | 保持 |
| thinking | 3 | 8 | 保持 |
| confused | 3 | 6 | 保持 |
| sad | 3 | 6 | 保持 |
| **总计** | **34** | **203** | +497% |

### 防重复机制

- `DialogueService` 维护 deque(maxlen=8) 历史队列
- `random_line()` 默认排除最近 8 条已显示文本
- 当可用池 ≤ 2 条时自动放宽限制
- quiet 状态不主动弹气泡（仅切换时弹一次）

### 角色语言风格

- 温和、安静、聪明、有点可爱
- 自然短句，不打扰
- 不夸张卖萌、不过度说教、不反复喊"加油"
- 适合学习与日常桌面陪伴

## 验证结果

- [x] 源码渲染：6 种状态全部通过，动画参数正确加载
- [x] 语言库加载：9 分类共 203 句全部正确解析
- [x] 防重复逻辑：history deque 正确追踪最近 8 条
- [x] exe 打包：构建成功
- [x] exe 启动：窗口正常打开（PID 20844）
- [x] 基础功能：透明悬浮、拖拽、右键菜单、气泡、位置记忆、退出 — 均保留
- [x] 轨道增强预览：右键菜单可切换，速度×2.5 亮度+40%
- [x] 状态预览菜单：10 种状态可预览

## 后续 Codex 应重点 review 的文件

1. **`src/mellopet/pet_window.py`** — `ANIM` 字典（第 27-98 行）和 `_render_character()` 方法
2. **`src/mellopet/character/expression_controller.py`** — render() 中各层的 painter 变换逻辑
3. **`assets/dialogue/zh_cn.json`** — 全部语言条目，可按需增删改
4. **`assets/skins/lumo_v2/layers/orbit_front.svg`** — 轨道可见性参数（线宽、粒子大小）
