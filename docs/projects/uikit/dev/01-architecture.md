---
layout: DocLayout
sidebar: false
title: '架构与模块'
tagline: 'crate 结构、模块组织、令牌主题、图标三方案、字体三级回退与调用链路'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit（crate `egui-ui-kit`，lib 名 `egui_ui_kit`）是基于 egui 0.37 的纯组件库。设计核心是令牌化主题 + 纯函数组件 + 按需编译。本篇面向维护者，讲清代码怎么组织、主题与图标字体怎么落地、一次调用怎么走完，便于定位问题和扩展组件。版本与依赖见[依赖页](/projects/uikit/deps.html)，组件清单见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。

## 核心特性

### crate 与模块组织

- `src/lib.rs` 只有一行 `pub mod kit;`——统一入口就是 `kit` 模块。
- `src/kit/mod.rs` 集中声明 57 个 `#[cfg(feature = "...")] pub mod`，并 `pub use` 各组件的类型与函数，外部调用统一走 `kit::*`。
- `theme` 模块无 feature 门控，始终编译；每个组件模块名与原子 feature 同名。
- 组件按 foundation / basic / forms / data / overlay / feedback 六组划分，分组 feature 是原子的快捷集合。

### 目录与职责

| 路径 | 职责 |
| --- | --- |
| `src/lib.rs` | crate 根，仅导出 `kit` |
| `src/kit/mod.rs` | 模块声明与公共 re-export，API 真源 |
| `src/kit/theme.rs` | 设计令牌常量、`Tokens` 运行时令牌、`install()` / `get` / `store` |
| `src/kit/season.rs` | 十二节气 × 明暗 24 套主题、`SeasonShade` / `SeasonTheme` / `ThemeSelection` |
| `src/kit/fonts.rs` | 内嵌正文字体与三级回退 |
| `src/kit/font_icon.rs` | PUA 图标字体（26 枚，U+E800 起） |
| `src/kit/icon.rs` / `svg_icon.rs` | painter 自绘图标 / 编译期 SVG 图标 |
| `src/kit/container/` | 布局容器：header / aside / main / footer / layout |
| `src/kit/test_util.rs` | 交互级测试工具（时间注入、绘制形状断言），仅 `#[cfg(test)]` |
| `tests/container_layout.rs`、`tests/interaction.rs` | 集成测试，要求 `full` feature |
| `fontgen/` | 图标字体生成脚本，exclude 不进发布包 |

### 主题系统

- `theme.rs` 顶部是编译期常量（颜色、圆角、尺寸、字号、间距、动画时长），作为 `Tokens::default()` 的初始值。
- `Tokens` 是可 `Copy` 的运行时令牌集合，存在 `egui::Context` 数据里；`Tokens::get(ctx)` 读取，`Tokens::store(ctx)` 写入并即时生效。
- `install(ctx)` 按背景亮度 `set_theme(Dark/Light)`，再用 `ctx.all_styles_mut(...)` 同时写明暗两套样式——0.37 的 `Options` 分开保存两套，避免切系统主题掉回默认色。
- `ThemePreset`（经典 / 提案）与 `season::ThemeSelection`（节气 × 明暗）提供成组换肤。

### 图标与字体方案

- **三套图标**：`icon` 用 painter 自绘、零依赖；`svg_icon` 编译期 SVG、适合多色与任意尺寸（依赖 `egui_extras` 的 `svg` feature → resvg / usvg / tiny-skia）；`font_icon` 用 PUA 字体、便于统一管理与文字混排。
- **正文字体三级回退**：`fonts::install_embedded` 幂等，依次尝试内嵌字节 → 磁盘 `fonts/` 目录 → 系统字体；内嵌 HarmonyOS Sans SC 三字重。

### 调用链路

```text
App::ui(ui, frame)
  → kit::button::button(ui, Kind, label)        // 纯函数组件
      → Tokens::get(ui.ctx())                    // 从 Context 取运行时令牌
      → 按 Kind 取色 / 圆角 / 高度令牌绘制         // 不写死色值
      → 返回 egui::Response                       // 调用方 .clicked() 判断交互
  → kit::toast(&ctx, ...)                        // 需要 ctx 的浮层类另走 Context
```

数据没有落盘、没有网络请求；组件完全无副作用，唯一共享状态是存在 `Context` 里的 `Tokens` 与字体 / 图标注册。

## 技术栈

- egui 0.37（已移除 eframe，避免把 glow / glutin 带进下游依赖树）
- edition 2024，`rust-version = 1.99.1`
- `egui_extras` 仅启用 `svg` feature，供 `svg_icon` 使用

完整版本与协议见[依赖页](/projects/uikit/deps.html)。

## Tokens 的运行时存储与生效机制

ui-kit 的主题不是编译期常量切换，而是**存在 egui Context 数据里的运行时令牌**——理解这点才明白为什么"改了常量没反应"：

```text
编译期常量（theme.rs 顶部 DEFAULT_*）
   │  仅作 Tokens::default() 的初始值
   ▼
Tokens::get(ctx)  ──从 ctx.data 取（OnceLock<Id> 作 key）
   │
   ├─ Tokens::fs(base)   统一取缩放后字号
   ├─ Tokens::effective_border()  算实际边框色
   │
   ▼
Tokens::store(&self, ctx)  ──写回 ctx.data，即时生效
   │
   ▼
Tokens::apply(&self, ctx)  ──应用视觉参数（style / visuals）
   │
   ▼
kit::install(ctx) = Tokens::get(ctx).apply(ctx)
```

**结论**：运行时改主题必须 `Tokens::store(ctx)` 写入再 `apply`，只改源码常量只影响初始值。主题模式（`ThemeMode`：Light/Dark/Sepia）与主色预设（Obsidian/DeepOcean/DawnLight/CyberViolet 等）各自 `tokens()` 返回一整套令牌值。

24 节气主题与主色预设是**两套正交的维度**：节气提供季节性配色，主色预设提供品牌色；`from_u8` / `next()` 用于 UI 循环切换，`label()` / `icon()` 给展示层。

## 四层组件模板的依赖方向

`src/kit/` 分四层，依赖只向下，业务侧只做数据映射：

```text
第 4 层：示例数据（demo / 页面模板填充用）
   │
第 3 层：页面模板（组合组件成页）
   │
第 2 层：基础组件（button / input / toggle / ... 52 个）
   │
第 1 层：设计令牌（Tokens / ThemeMode / AccentPreset）
```

转码窗口（qsPlayer 项目）是"整体套用这套模板、业务一行未动"的验证样本。维护时改第 1 层令牌会影响全部组件，改第 2 层组件只影响引用它的页面——改之前先确认影响面。

## feature 门控与测试豁免

| 规则 | 值 |
| --- | --- |
| 默认 feature | `full`（全组件） |
| 始终编译 | `theme` 与 `kit::install`，任何组合下可用 |
| 内部依赖 | 声明某组件 feature 时自动补齐其依赖 feature |
| 集成测试 | `required-features = ["full"]`，非 full 组合下 Cargo 自动跳过 |

所以"关了默认 feature 却找不到模块"不是 bug——该模块被 cfg 门控了，需在 Cargo.toml 声明对应 feature。测试在非 full 组合下"没跑"也是正常的豁免，不是漏测。

## 注意事项

::: tip 零 eframe
本 crate 源码零使用 eframe；宿主应用可自由选 wgpu 等后端。集成示例里的 eframe 由宿主自行声明。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 新增组件 | 建 `src/kit/<name>.rs` → 在 `mod.rs` 加 `#[cfg(feature)] pub mod` 与 `pub use` → 在 `Cargo.toml` 加同名原子 feature 并声明内部依赖 → 加入对应分组 feature |
| 改令牌 | 只改 `theme.rs` 常量 / `Tokens` 字段；组件代码不得写死色值，新增令牌要给 `Default` |
| 改图标字体 | 码位与 `FontIconName` 顺序须与字体 cmap 一致；生成脚本在 `fontgen/`，改动后需重新生成 ttf |
