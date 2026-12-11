---
layout: DocLayout
sidebar: false
title: '架构与组件'
tagline: '配置台分层、五阶段打包流程与临时脚本机制'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 由 Rust 配置台（`gui-rust/`）与随包 Inno Setup 编译器组成。配置台读取 `build.json`、渲染表单、后台调用 ISCC.exe 产出安装包；主脚本 `Main.iss` 为模板不改动。

## 核心特性

### 配置台

- crate `inno-build-gui`，windui 桌面 GUI（tiny-skia 软渲染 + Win32/DirectWrite）
- 顶部项目栏 / 左侧表单 / 右侧摘要与操作 / 底部日志与进度条的分区布局
- 多项目配置：SQLite 不是存储层；配置为 `release/inno/profiles/` 下 JSON + `active.txt`
- release 版以 GUI 子系统启动、无控制台窗口；启动错误走原生 MessageBox

### 打包流程

1. 展开文件清单（主程序 `sourceMain` + `extraSources`）
2. 生成临时脚本 `Main.temp.<pid>.<随机>.iss`（从模板填充配置）
3. 后台子进程调用 ISCC.exe 编译（`CREATE_NO_WINDOW`）
4. 进度按编译阶段推进：预处理 8% → 编译 [Code] 35% → 生成安装文件 55% → 写入 / 压缩文件 70% → 版本信息 94% → 完成 100%
5. 成功清理临时脚本并写回配置；失败 / 超时（300 秒）保持原配置

## 技术栈

- GUI：windui 0.39.1（本地 crate），tiny-skia / resvg / rfd / windows
- 配置处理：serde / serde_json / regex / uuid
- 构建：embed-resource（把 exe 图标与版本信息编进产物）

完整版本与协议见[依赖页](/projects/innokit/deps.html)。

## 注意事项

::: tip 配置不被污染
每次打包用临时脚本编译、结束自动清理；只有编译成功才写回 `build.json` 与当前项目。这是「模板不动」设计的关键保障。
:::
