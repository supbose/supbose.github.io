---
layout: DocLayout
sidebar: false
title: '通用启动器 (Launcher)'
tagline: '通用程序下载安装器，支持自更新、必要库检测与离线安装'
tags: [桌面端, Windows, Rust]
icon: /icons/launcher.svg
iconBg: 'linear-gradient(135deg, rgba(126,231,135,0.22), rgba(126,231,135,0.06))'
github: https://cnb.cool/supbose/rust/wind-ui/newLauncherclient
download: https://1827033908.share.123pan.cn/123pan/tVd8jv-L3Ewh
website: https://launcherclient.qsw.us.ci/
version: v1.1.4
platform: Windows x64
type: 桌面应用
stack: 'Rust + Wind UI'
---

## 项目定位

通用启动器是一款面向 Windows 的程序分发与安装工具（QsLtd 独立更新程序），把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」的完整链路做成统一界面。产品定位是「启动器 + 联网升级」：

- **联网时**：自动检查并应用更新，多镜像并发容灾、断点续传、SHA256 校验、失败回滚；VC++ 运行时、WebView2 等依赖在后台自动补齐
- **断网时**：按配置退化为纯启动器，直接静默拉起本机已安装的程序

同一仓库内还配套一个图形化打包工具，供分发方制作启动器消费的更新包（分卷 zip + 校验值 + 版本清单）。

## 子项目导航

| 子项目 | 说明 | 入口 |
| --- | --- | --- |
| launcherclient 桌面客户端 | `src-core`（无 UI 共享核心）+ `src-windui`（wind-ui-rust 原生界面壳），产出 `launcherclient.exe`：自更新、必要库检测、离线放行、托盘后台 | [客户端文档](/projects/launcher/client.html) |
| src-pkgtool 打包工具 | 独立 crate，产出 `pkgtool.exe`：分卷打包、SHA256、版本清单生成、必要库配置、多项目管理 | [打包工具文档](/projects/launcher/pkgtool.html) |

## 整体使用流程

<div class="ui-guide">
  <div class="ui-item">
    <strong>① 分发方制作更新包（pkgtool）</strong>
    <p>在打包工具里登记要分发的文件与目录，填版本号、更新日志与 CDN 下载前缀，点「开始打包」：自动压缩、切分分卷、计算校验值，并在输出目录生成与镜像一一对应的 <code>version.json</code> 清单。需要客户端补齐运行库的，在「必要库」页勾选组件或挂上安装包。</p>
  </div>
  <div class="ui-item">
    <strong>② 上传发布</strong>
    <p>把分卷包与清单上传到对应 CDN 地址，即完成一次发布。</p>
  </div>
  <div class="ui-item">
    <strong>③ 终端用户使用（launcherclient）</strong>
    <p>分发侧把 <code>launcherclient.exe</code> 与 <code>update.json</code>（配置更新源、目标程序等）一起随程序包发出。用户双击启动器即自动完成检查、下载、校验、安装、补库与启动；断网时按 <code>fail_open</code> 静默拉起本机已装版本。</p>
  </div>
</div>

<Tip>两个子项目是各自独立的构建单元：客户端在仓库根 `cargo build --release`，打包工具需进入 `src-pkgtool` 目录单独构建。具体命令、配置与依赖清单见各子项目页。</Tip>
