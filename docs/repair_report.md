# MelloPet 工程复核与收口报告

日期：2026-05-24

## 本次复核范围

- 读取 CHANGELOG、视觉升级报告、动态与语言升级报告、README。
- 检查源码启动、exe 启动、PyInstaller 配置、assets/skins/config 加载、lumo_v2 结构、动画接入、语言库接入、退出残留和离线边界。
- 只做稳定性修复和文档/测试对齐，不新增功能。

## 已修复

- 测试仍按旧默认皮肤 `lumo/Lumo` 断言，已同步为当前默认 `lumo_v2/Mello`。
- GUI 烟测仍按英文表情预览项断言，已同步为当前中文菜单项。
- 默认配置模板 `config/user_preferences.json` 仍写 `lumo`，已改为 `lumo_v2`。
- README 仍有旧 `assets/skins/lumo` 路径，已同步为 `assets/skins/lumo_v2`。
- `sleepy` 状态已有眨眼计时，但渲染层只在 `idle` 时替换 blink 眼睛，已修复为 `idle` 与 `sleepy` 都可使用 blink 层。
- PyInstaller 从非项目目录执行时会输出到当前目录的 `dist`，已在 README 中固定推荐使用 `--distpath dist --workpath build`。

## 验证结果

- 单元测试：17 项通过。
- GUI 烟测：通过。
- 源码启动：通过。
- exe 启动：通过。
- 退出残留：未发现 MelloPet 残留进程。
- 本地素材引用：lumo_v2 的 skin.json 引用文件均存在。
- 表情渲染：全部状态均能渲染出非空透明 pixmap。
- 离线边界：src/scripts 未发现 socket、requests、urllib、http、aiohttp、openai 等网络相关导入。

## 仍需关注

- `MelloPet.spec` 为打包稳定性显式包含 `PySide6.QtNetwork`，运行代码未调用网络；如后续要极致减包，可单独评估移除风险。
- README 和报告内容已基本对齐，但旧 `lumo` 皮肤仍保留在 assets 中作为历史/兼容素材，后续可决定是否归档。
