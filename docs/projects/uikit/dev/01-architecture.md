---
layout: DocLayout
sidebar: false
title: '架构与模块'
tagline: '组件组织、令牌主题、图标与字体方案'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit（crate `egui-ui-kit`，lib 名 `egui_ui_kit`）是基于 egui 0.37 的纯组件库。设计核心是令牌化主题 + 纯函数组件 + 按需编译。

## 核心特性

### 模块组织

- `kit` 模块是统一入口；`theme` 模块收敛所有设计令牌（颜色、圆角、尺寸）
- 57 个组件按 foundation / basic / forms / data / overlay / feedback 六组划分，每组一个 Cargo feature
- 组件以纯函数为主，不持有业务状态；交互细节（键盘焦点环、触摸热区、文本截断、WCAG 对比度自适应）内建

### 主题系统

- `Tokens` 是设计令牌结构，`Tokens::store(ctx)` 运行时切换并全局过渡
- `ThemePreset` 经典 / 提案预设；`kit::season` 十二节气 × 明暗 24 套组合

### 图标与字体

- 三种图标方案：painter 自绘、编译期 SVG、PUA 字体图标（U+E800 起 26 枚）
- 内嵌 HarmonyOS Sans SC 三字重，三级回退：内嵌 → 磁盘 `fonts/` → 系统字体

## 技术栈

- egui 0.37（已移除 eframe，避免把 glow/glutin 带进下游依赖树）
- edition 2024，`rust-version = 1.99.1`

完整版本与协议见[依赖页](/projects/uikit/deps.html)。

## 注意事项

::: tip 零 eframe
本 crate 源码零使用 eframe；宿主应用可自由选 wgpu 等后端。集成示例里的 eframe 由宿主自行声明。
:::
