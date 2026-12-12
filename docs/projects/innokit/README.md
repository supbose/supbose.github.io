---
layout: DocLayout
sidebar: false
title: 'inno-kit 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 是一套基于 Inno Setup 6.7.3（Unicode）的 Windows 安装打包模板，配图形化配置台：`build.json` 是唯一数据源，`Main.iss` 模板永不改写。本页按四类组织全部 8 篇文档，每篇可单独阅读。打包使用者通常只看使用指南与参考手册，维护者再看部署运维与开发维护。

- 当前版本：`0.0.14`（以仓库根 `package.json` 的 `version` 为唯一真源）
- 目标系统：Windows x64，安装到 `{localappdata}`
- 依赖：随包 Inno Setup 编译器，无需另装；使用配置台无需 Python / Node
- 发布目录：`release/`（exe + 配置 + 产物自包含）

## 文档分类

### 使用指南

面向打包使用者，从打开配置台到出包、多项目与附加来源。

| 文档 | 内容 |
| --- | --- |
| [01 制作安装包](/projects/innokit/guide/01-build-installer.html) | 配置台界面、版本/GUID、多项目、附加来源、打包按钮、后台进度与产物验证 |

### 参考手册

面向需要精确查字段的用户，给 build.json 全字段、编译器探测顺序与产物命名。

| 文档 | 内容 |
| --- | --- |
| [01 配置项](/projects/innokit/reference/01-configuration.html) | build.json 顶层/app/switches/extraSources/compilerPath 全字段、产物目录、环境变量 |

### 部署运维

覆盖重新构建配置台、发布目录布局与安装包排障。

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/innokit/deploy/01-build-and-release.html) | 构建配置台命令、release 目录结构、产物命名、/LOG 排障 |

### 开发维护

面向维护者，讲配置台分层、打包流程、临时脚本机制与故障排查。

| 文档 | 内容 |
| --- | --- |
| [01 架构与组件](/projects/innokit/dev/01-architecture.html) | 配置台分层、五阶段打包流程、临时脚本、目录职责 |
| [02 故障排查](/projects/innokit/dev/02-troubleshooting.html) | 版本同步、附加来源、打包失败与安装排障 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/innokit/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **第一次打包**：[制作安装包](/projects/innokit/guide/01-build-installer.html) → [配置项](/projects/innokit/reference/01-configuration.html)。
- **配置多项目 / 附加文件**：[制作安装包·多项目与附加来源](/projects/innokit/guide/01-build-installer.html) → [配置项·extraSources](/projects/innokit/reference/01-configuration.html)。
- **改了配置台源码**：[构建与发布](/projects/innokit/deploy/01-build-and-release.html) → [架构与组件](/projects/innokit/dev/01-architecture.html)。
- **打包失败 / 装包异常**：[故障排查](/projects/innokit/dev/02-troubleshooting.html)。

## 文档约定

- 示例路径默认相对仓库根目录；涉及 `build.json` 时用 `release/inno/build.json` 全路径。
- 事实口径：版本取 `package.json` 与 `build.json`，配置字段取 README 第 3 节，目录结构取 README 第 6 节。
- 站内链接写真实 `.html` 路径（本站 `cleanUrls: false`）。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以仓库 README 与实际 <code>release/inno/build.json</code> 为准；配置字段、默认值与流程以 README 第 3–5 节为真源。</p>
  </div>
  <div class="faq-item">
    <h4>为什么强调 .html 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，站内链接必须写成 <code>/projects/innokit/…</code> 形式。</p>
  </div>
</div>
