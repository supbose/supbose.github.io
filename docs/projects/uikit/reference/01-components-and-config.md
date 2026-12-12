---
layout: DocLayout
sidebar: false
title: '组件与配置参考'
tagline: '57 个模块分组、常用 API 签名、Tokens 令牌表、feature 依赖与字体配置'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

本篇是 ui-kit 的精确查阅手册：组件全集、常用 API 签名、设计令牌表、feature 依赖关系与字体 / 图标配置。事实口径——组件清单取 `src/kit/mod.rs` 的 `pub mod` / `pub use`，令牌默认值取 `src/kit/theme.rs`，feature 依赖取 `Cargo.toml`。用法示例见[快速上手](/projects/uikit/guide/01-getting-started.html)，架构背景见[架构与模块](/projects/uikit/dev/01-architecture.html)。

## 核心特性

### 组件模块分组（57 个，6 组）

| 分组 | feature | 组件 |
| --- | --- | --- |
| 基础层 | `foundation` | `font_icon`、`fonts`、`icon`、`season`、`space`、`svg_icon`（6） |
| 基础组件 | `basic` | `alert`、`avatar`、`background`、`badge`、`breadcrumb`、`button`、`card`、`collapse`、`container`、`descriptions`、`divider`、`empty`、`log_card`、`result`、`status_dot`、`tag`、`text`、`tabs`、`timeline`、`titlebar`（20） |
| 表单 | `forms` | `cascader`、`checkbox`、`date_picker`、`form`、`input`、`input_number`、`input_otp`、`radio`、`rate`、`select`、`slider`、`transfer`（12） |
| 数据展示 | `data` | `list`、`menu`、`pagination`、`progress`、`skeleton`、`steps`、`table`、`tree`、`virtual_list`、`virtual_table`（10） |
| 浮层 | `overlay` | `backtop`、`drawer`、`dropdown`、`modal`、`popconfirm`、`tooltip`（6） |
| 反馈 | `feedback` | `message`、`spin`、`toast`（3） |

`theme`（设计令牌与 `install()`）始终编译，不属于 feature。完整公开 API 以 `src/kit/mod.rs` 的 `pub mod` / `pub use` 为准；各组件的完整签名、builder 配置与调用示例见其源码文档注释。

### 常用 API 签名

| 组件 | 签名 / 入口 | 说明 |
| --- | --- | --- |
| `button` | `button(ui, Kind, &str) -> Response` | 自动宽度；另有 `button_sized`、`button_block`、`button_loading`、`icon_button` |
| `card` | `card(ui, impl FnOnce(&mut Ui) -> R) -> R` | 与 `ui.group` 同形；`metric` 为小标题 + 大数字 + 说明 |
| `container` | `container::container(ui, impl FnOnce(&mut ContainerUi))` | 外层容器，按直接子元素推导排列方向 |
| `input` | `text_field(ui, &mut String, hint) -> Response` | 单行输入；`field` 带标签、`switch_row` 左文右开关、`toggle` 纯自绘 |
| `tabs` | `tabs(ui, &mut usize, &[&str]) -> bool` | 选中项变化返回 `true`；另有 `tabs_styled` |
| `table` | `table(ui, &[Column], &[Vec<String>]) -> …` | 全量构建，支持固定列与表头排序 |
| `table_virtual` | `table_virtual(ui, &[Column], total_rows, viewport_h, Fn(usize)->Vec<String>)` | 只构建视口行，10 万行与 100 行同价 |
| `Dialog::show` | `(&Context, &mut String) -> Action` | `Action::{None, Confirm, Cancel}` |
| `toast` | `toast_msg(&Context, id, text, ok)` | 右下角浮层；re-export 为 `kit::toast` |
| 图标 | `icon` / `svg_icon` / `font_icon::show(ui, …, size, color)` | 三套方案：painter 自绘 / 编译期 SVG / PUA 字体 |

### 布局容器 Container

`<kit-container>` 是外层容器，`header` / `aside` / `main` / `footer` 是四个独立区域组件。直接子元素含 `header` 或 `footer` 时全部垂直排列，否则水平排列。

```rust
container::container(ui, |c| {
    c.header(|ui| { ui.label("顶栏"); });
    c.custom(|ui| {
        container::container(ui, |c| {
            c.aside(|ui| { ui.label("侧边栏"); });
            c.main(|ui| { ui.label("主区域"); });
        });
    });
    c.footer(|ui| { ui.label("底栏"); });
});
```

默认尺寸：header 48px 高、footer 40px 高、aside 160px 宽，可用 `ContainerStyle` 配合 `*_with` 变体调整。

## 配置

### 设计令牌（theme.rs）

静态默认值是编译期常量，作为 `Tokens` 初始值；组件通过 `Tokens::fs()` / `Tokens::effective_border()` 等接口消费令牌，不写死色值。

| 类别 | 令牌常量（默认值） |
| --- | --- |
| 品牌 / 状态色 | `ACCENT #5A93E8`、`ACCENT_HOVER #78AEF5`、`INK #1A1208`、`DANGER #E65C53` / hover `#F06E65`、`SUCCESS #40B43E`、`WARNING #FFC23C`、`INFO #3C8EE4` |
| 中性色 | `BG #1E1E20`、`SURFACE #28282B`、`SURFACE_2 #303034`、`SURFACE_3 #38383C`、`BORDER #454548`、`TEXT #DEDEDE`、`TEXT_WEAK #A8A8A8`（约 6.5:1） |
| 圆角 / 尺寸 | `RADIUS 5`、`RADIUS_LG 5`、`BTN_H 32.0` |
| 控制高度档 | Mini 24 / Small 28 / Medium 32（即 BTN_H）/ Large 36，下限 20 |
| 字号档 | XS 10 / SM 12 / BASE 13 / MD 14 / LG 16 / XL 22（相邻至少差 2px） |
| 间距档 | xs 4 / sm 8 / md 12 / lg 16 / xl 20（4px 基准） |
| 动画时长 | `ANIM_MICRO 0.15s`、`ANIM_TRANSITION 0.3s`、`ANIM_LOOP 2.0s` |
| 其他 | `EDGE_MARGIN 24`（backtop）、`CONTENT_MAX_WIDTH 320`（empty）、`TOAST_OFFSET 20`、`DISABLED_ALPHA 0.4` |

运行时可调项在 `Tokens` 结构里，通过 `Tokens::store(ctx)` 即时生效；`Size` 枚举统一四档 `Mini / Small / Medium / Large`（默认 Medium），各组件按自己的 `impl Size` 定义具体度量。

### 换肤

```rust
let mut tokens = kit::Tokens::get(&ctx);   // 从 Context 数据读取当前令牌
tokens.accent = egui::Color32::from_rgb(0x22, 0xD3, 0xEE);
tokens.store(&ctx);                        // 即时生效，无需 install()
```

预设与节气主题：`ThemePreset`（经典 / 提案）、`season::ThemeSelection`（十二节气 × 明暗共 24 套组合、`SeasonShade::{Light, Dark}`）可直接选用。

### 字体与图标配置

- **正文字体**：内嵌 HarmonyOS Sans SC 三字重（Regular / Medium / Bold），`fonts::install_embedded` 幂等，采用「内嵌 → 磁盘 `fonts/` → 系统字体」三级回退。
- **图标字体**：26 枚 PUA 图标（`FontIconName`），码位 U+E800 起，注册到独立 `kit-icons` 字族，与字体 cmap 一致；生成工具在 `fontgen/`（已 exclude，不进发布包）。

```rust
kit::font_icon::install(&cc.egui_ctx, include_bytes!("../assets/font/ui-icons.ttf"));
use egui_ui_kit::kit::font_icon::{self, FontIconName};
font_icon::show(ui, FontIconName::Settings, 20.0, color);
if font_icon::button(ui, FontIconName::Download, 18.0, color).clicked() { /* ... */ }
```

## feature 对照

57 个原子 feature 与组件模块同名，默认 `full`。模块间内部依赖已在 `Cargo.toml` 显式声明，摘取关键链：

| feature | 自动带出 |
| --- | --- |
| `cascader` | `icon`、`popconfirm` |
| `pagination` | `icon`、`select` |
| `virtual_list` | `virtual_table`（→ `table`） |
| `tree` | `badge`、`icon`、`menu` |
| `menu` | `badge`、`icon` |
| `modal` | `button`、`card` |
| `breadcrumb` / `steps` | `fonts`、`icon`（+ `tooltip` / 无） |
| `theme`、`kit::install` | 无门控，始终编译 |

分组 feature 是若干原子的快捷集合：`foundation` / `basic` / `forms` / `data` / `overlay` / `feedback`，`full` 覆盖全部。单 feature 可独立验证：`cargo check --lib --no-default-features --features button`。

## 令牌到视觉参数的映射

组件不直接写死颜色/字号，统一通过 `Tokens` 取值——这是"改一处主题、全组件生效"的基础：

| 令牌类别 | 访问方式 | 影响 |
| --- | --- | --- |
| 主色 / 强调色 | `Tokens` 字段 + AccentPreset | 按钮、选中态、焦点环 |
| 字号 | `Tokens::fs(base)` | 所有文本按基准缩放，支持全局字号偏好 |
| 边框 | `Tokens::effective_border()` | 卡片、输入框、分隔线 |
| 圆角 / 间距 | Tokens 字段 | 组件统一形状 |
| 主题模式 | `ThemeMode::{Light,Dark,Sepia}` + `tokens()` | 整套明暗/护眼配色 |
| 主色预设 | `AccentPreset::{Obsidian,DeepOcean,DawnLight,CyberViolet}` + `tokens()` | 整套品牌色 |

`palette_light(color, index)` / `palette_dark(color, index)` 生成同色系明暗色阶（按 index 取深浅），组件里的"悬停/按下/禁用"态由此派生，不另写颜色。

## 组件 API 的通用约定

52 个组件共享一套调用约定（以 button / input 为代表）：

```text
ui.add(KitButton::new("文本")           # 构造
    .kind(ButtonKind::Primary)          # 变体（builder 链式）
    .icon(Icon::Plus))                  # 可选装饰

ui.add(KitInput::singleline(&mut text)  # 可变引用接收输入
    .hint("占位"))                      # 可选配置
```

- 状态通过 `&mut` 引用回写（input/toggle/select），不是返回值
- 变体用 `Kind` 枚举（button 有 Primary/Secondary/Ghost 等）
- 图标分 `font_icon`（需单独 `install`）与 `svg_icon`（需 `egui_extras` 的 svg feature）两路，不能混用

## icon 的两条路径

| 路径 | 前提 | 特点 |
| --- | --- | --- |
| `font_icon` | 单独 `install` 字体图标方案 | 随文本渲染，缩放方便；缺字形显示方块 |
| `svg_icon` | `egui_extras` 的 `svg` feature | 矢量清晰；需额外依赖 |

调色板相关的图标（ThemeMode / AccentPreset 的 `icon()`）是**自绘**的（`paint_icon` 用 OnceLock 缓存的 SUN_DIRS/PETAL_DIRS 方向），不依赖字体——所以即使字体图标没装，主题切换控件仍能正确显示。

## 注意事项

::: warning 关闭默认 feature
集成测试（container_layout、interaction）在 Cargo.toml 里声明 `required-features = ["full"]`，关闭默认 feature 时 Cargo 自动跳过。按需编译时确认所需 feature 均已声明，内部依赖会自动补齐。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 某个组件模块不存在 | Cargo feature 是否声明 | 关闭默认 feature 后组件模块被 `#[cfg(feature)]` 门控，需声明对应 feature |
| 令牌改了没生效 | 是否调用了 `Tokens::store(ctx)` | 静态常量只作初始值；运行时变更必须 store 到 Context 数据 |
| 图标显示为方块 | 是否安装 `font_icon` 字体 | PUA 图标需单独 `font_icon::install`，与正文字体是两套 |
