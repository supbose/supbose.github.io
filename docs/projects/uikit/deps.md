---
title: '第三方依赖'
tagline: 'ui-kit（组件库） 第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
---

[← 返回 ui-kit（组件库）](/projects/uikit/)

本页清单逐库核实：版本逐字取自 `Cargo.lock`；协议为 SPDX 标识，双许可写作 `MIT OR Apache-2.0`；本地/路径依赖单独标注。

## 直接依赖（`Cargo.toml`，版本为 Cargo.lock 解析值）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| egui | 0.37.0 | MIT OR Apache-2.0 | 即时模式 GUI 核心（唯一渲染入口，全部组件基于 `Ui`/`Response`） |
| egui_extras | 0.37.0 | MIT OR Apache-2.0 | 扩展组件支持（仅启用 `svg` feature，供 svg_icon 编译期 SVG 图标使用） |

无本地 / 路径依赖；eframe 已移除（见介绍）。

## 关键传递依赖（Cargo.lock）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| epaint / emath / ecolor | 0.37.0 | MIT OR Apache-2.0 | egui 的绘制层、数学与颜色 |
| accesskit | 0.25.2 | MIT OR Apache-2.0 | 无障碍节点支持 |
| skrifa / harfrust / font-types | 0.44.0 / 0.12.0 / 0.12.7 | MIT OR Apache-2.0（skrifa / font-types）；MIT（harfrust） | 0.37 新文本 / 字体整形栈（epaint 引入） |
| parking_lot | 0.12.5 | MIT OR Apache-2.0 | 渲染线程锁 |
| ahash | 0.8.12 | MIT OR Apache-2.0 | 快速哈希 |
| resvg / usvg / tiny-skia | 0.45.1 / 0.45.1 / 0.11.4 | MIT OR Apache-2.0（resvg / usvg）；BSD-3-Clause（tiny-skia） | SVG 解析与光栅化（egui_extras 的 svg feature 引入） |
| roxmltree | 0.20.0 | MIT OR Apache-2.0 | SVG XML 解析 |
