---
layout: DocLayout
sidebar: false
title: '组件与配置参考'
tagline: '57 个模块分组、feature 对照、主题与字体图标配置'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 提供 57 个组件模块分 6 组，每组对应一个 Cargo feature，`full` 为全量集合。本文是组件清单与配置参考。

## 核心特性

### 组件模块分组

- **foundation（6）**：fonts 字体、icon 自绘图标、font_icon PUA 字体图标、svg_icon 编译期 SVG 图标、season 节气主题、space 间距布局
- **basic（20）**：alert / avatar / background / badge / breadcrumb / button / card / collapse / container / descriptions / divider / empty / log_card / result / status_dot / tag / text / tabs / timeline / titlebar
- **forms（12）**：cascader / checkbox / date_picker / form / input / input_number / input_otp / radio / rate / select / slider / transfer
- **data（10）**：list / menu / pagination / progress / skeleton / steps / table / tree / virtual_list / virtual_table
- **overlay（6）**：backtop / drawer / dropdown / modal / popconfirm / tooltip
- **feedback（3）**：message / spin / toast

### 主题与图标

- **令牌化主题**：经典 / 提案预设（`ThemePreset`）+ 十二节气 × 明暗共 24 套组合（`kit::season`），`Tokens::store(ctx)` 运行时切换并全局过渡
- **三套图标方案**：painter 自绘 icon、编译期 SVG svg_icon、PUA 字体图标 font_icon（26 枚，U+E800 起）
- **布局容器 Container**：header / aside / main / footer 四区，按直接子元素推导排列方向
- **内嵌字体三级回退**：HarmonyOS Sans SC 三字重（Regular / Medium / Bold）内嵌优先，缺失时回退磁盘字体目录，再回退系统字体

## 配置

- **换肤**：改 `src/kit/theme.rs` 的设计令牌（`Tokens`），或运行时 `Tokens::store(ctx)` 即时生效；可选 `ThemePreset` 预设或 `season::ThemeSelection`
- **字体**：内嵌 HarmonyOS Sans SC 三 TTF；内嵌字节不可用时按「exe 同级 `fonts/` 磁盘目录 → 系统字体」顺序兜底
- **图标**：`FontIconName` 26 枚语义图标按顺序映射 U+E800 起的 PUA 码位，与字体 cmap 一致（生成工具在 `fontgen/`，已 exclude 不进发布包）

## feature 对照

57 个原子 feature 与组件模块同名。模块间内部依赖已在 Cargo.toml 显式声明（如 `virtual_list` 自动带 `virtual_table`）；`theme` 与 `kit::install` 始终编译，不受 feature 影响。默认 `full`。

## 注意事项

::: warning 关闭默认 feature
集成测试（container_layout、interaction）在 Cargo.toml 里声明 `required-features = ["full"]`，关闭默认 feature 时 Cargo 自动跳过。
:::
