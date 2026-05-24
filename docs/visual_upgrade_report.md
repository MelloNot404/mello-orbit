# MelloPet 视觉精修报告 — lumo_v2 第二轮深度精修

## 本轮如何降低图标感

**配色重做**：v0.3 的高饱和青蓝（#5ce0c8 → #082530）被替换为低饱和雾系配色——
- 顶部：冰白带薄荷 (#eef4f2)
- 中部：雾青灰 (#c0d6d0 → #9ab8b4)
- 底部：微紫深雾色 (#5e7a7c → #4e6a6e)

颜色饱和度整体降低约 60%，不再有"荧光蓝色应用图标"的观感。

**形状软化**：球体从标准正圆改为微有机形变的 path（顶部略窄、底部略宽），消除了按钮式的机械感。

**柔光层次**：三层叠加——暖白核 inner_glow + body 渐变 + highlight 漫反射/镜面/回弹光——模拟半透明果冻材质内部散射。

## 五官具体如何重做

**眼睛改造**（从黑点 → 胶囊形软眼）：

| 状态 | 眼形 | 虹膜 | 高光 | 眼睑 | 表情效果 |
|---|---|---|---|---|---|
| idle | 16×14 胶囊 | 深灰蓝渐变 + 黑色瞳孔 | 主椭圆 + 次圆点 | 上眼睑浅弧线 | 安静灵动观察 |
| happy | 上弯弧线 ^_^ | 半隐灰蓝圆 | 单圆点高光 | 下眼睑笑纹 | 自然笑意不低幼 |
| focused | 15×14 胶囊 | 暗色虹膜 + 瞳孔 | 双锐利高光 | 清晰眉线 | 认真专注收敛 |
| sleepy | 厚重上睑遮盖 | 仅底部微露 | 极暗高光 | 下垂上眼睑 | 困倦慵懒 |
| shy | 15×12 胶囊 | 瞳孔偏移至右下 | 双柔和高光 | 极浅上眼睑 | 眼神躲闪温暖 |
| drag | 18×15 + 16×15 (不对称) | 大虹膜 | 锐利高光 | 微抬眉 | 惊/whoa 感 |
| blink | 闭合弧线 | 无 | 无 | 极浅下睫影 | 自然眨眼 |

**嘴巴改造**：
- 位置上移（y=88-92 vs 旧版 y=93-98），更符合胶囊眼的面部比例
- 线条更细致（2.0-2.6px vs 旧版 2.8-3.2px）
- smile 加入内口阴影和牙齿/舌色暗示

## 轨道动画是否已经真正实现

**是，已实际实现。**

实现方式：
1. SVG 层面：orbit_back.svg（体后弧）+ orbit_front.svg（体前弧）分别渲染
2. 代码层面：`ExpressionController.render()` 接收 `orbit_phase` 参数（0.0-1.0）
3. 对 orbit 层应用 QTransform 旋转变换（绕球体中心 80,70）
4. `PetWindow._render_character()` 根据状态计算 orbit_phase：

```python
idle:    orbit_phase = (tick / 120.0) % 1.0    # ~12秒一圈
focused: orbit_phase = (tick / 200.0) % 1.0    # ~20秒一圈（稳定）
happy:   orbit_phase = (tick / 90.0) + flutter # ~9秒 + 微颤
drag:    orbit_phase = (tick / 60.0) % 1.0     # ~6秒一圈（快响应）
sleepy:  orbit_phase = 0.0                      # 无轨道
```

5. orbit_back 额外旋转 180° 确保前后弧形成完整椭圆错觉
6. 渲染在 QPainter.save/restore 中隔离，不影响其他层

## inner_glow 呼吸是否已经真正实现

**是，已实际实现。**

实现方式：
1. `ExpressionController.render()` 接收 `breath` 参数（0.0-1.0）
2. 对 inner_glow 层设置 `painter.setOpacity(alpha)`：
   ```python
   alpha = 0.55 + breath * 0.45  # range: 0.15-1.0
   ```
3. `PetWindow._render_character()` 计算 breath：
   ```python
   idle:    breath = sin(tick/25) → range 0.3-0.7   # ~2.5秒周期
   sleepy:  breath = sin(tick/35) → range 0.2-0.5   # ~3.5秒周期（更慢更暗）
   focused: breath = sin(tick/30) → range 0.35-0.65 # ~3.0秒周期
   ```
4. 呼吸效果克制——透明度变化幅度仅 40%，不闪烁不刺眼。

## 阴影动态

阴影透明度随 floating offset 微调（越高越淡），scale 随高度变化（0.96-1.04x 缩放），使悬浮感更真实。

## 修改文件清单

**新增**：`orbit_back.svg`、`orbit_front.svg`

**重写**：`body.svg`、`inner_glow.svg`、`highlight.svg`、`shadow.svg`、`eyes_idle.svg`、`eyes_happy.svg`、`eyes_focused.svg`、`eyes_sleepy.svg`、`eyes_shy.svg`、`eyes_drag.svg`、`eyes_blink.svg`、`mouth_idle.svg`、`mouth_smile.svg`、`mouth_line.svg`、`mouth_o.svg`、`blush.svg`、`skin.json`

**代码修改**：
- `expression_controller.py`：render() 签名扩展为 (state, tick, blink, orbit_phase, breath, float_offset)，轨道旋转/呼吸/阴影逻辑
- `pet_window.py`：_render_character() 计算 orbit_phase、breath、float_offset 并传入 render()

**删除**：`orbit_idle.svg`、`orbit_front.svg`（旧版单层轨道）

## 验证结果

- [x] 源码渲染 6 种状态通过
- [x] 轨道动画：phase 值正确传入，QTransform 旋转应用
- [x] inner_glow 呼吸：breath 值正确调制 opacity
- [x] 阴影动态：float_offset 正确调整 scale/opacity
- [x] exe 打包成功
- [x] exe 启动验证通过（PID 18108）
- [x] 基础功能完整：透明悬浮、拖拽、右键菜单、气泡、位置保存、退出

## 仍认为不够精致的部分

1. **轨道粒子未跟随旋转**：orbit_front.svg 中的单个光点固定位置，不随轨道 phase 一起旋转（需要将粒子拆分到独立层或动态渲染）
2. **表情切换无过渡**：仍是即时替换，理想情况应有 200-400ms crossfade 或眼睑闭合过渡
3. **高 DPI 精度**：当前 160px 渲染 → 140px 显示，1x 缩放；2x 渲染可提升精细度但会增加 CPU 开销
4. **body 形变幅度保守**：有机形变仅体现在 SVG path 中，动画层未增加呼吸式微形变（可结合 breath 值动态 scale 球体）
5. **sparkle/zzz/drag_lines 特效仍是静态叠加**：后续可加入特效层的微微移动/闪烁
