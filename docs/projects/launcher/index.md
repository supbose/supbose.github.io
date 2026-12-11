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
version: v1.1.5-beta.0
platform: Windows x64
type: 桌面应用
stack: 'Rust + Wind UI'
---

通用启动器是一款面向 Windows 的程序分发与安装工具（QsLtd 独立更新程序），把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」的完整链路做成统一界面。产品定位是「启动器 + 联网升级」：联网时自动检查并应用更新，多镜像并发容灾、断点续传、SHA256 校验、失败回滚；VC++ 运行时、WebView2 等依赖在后台自动补齐。断网时按配置退化为纯启动器，直接静默拉起本机已安装的程序。

同一仓库内还配套一个图形化打包工具 `pkgtool`，供分发方制作启动器消费的更新包（分卷 zip + 校验值 + 版本清单）。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [Launcher 文档中心](/projects/launcher/README.html) |
| 使用指南 | 终端用户升级流程、打包工具出包 | [01 终端用户使用](/projects/launcher/guide/01-end-user.html) |
| 参考手册 | 配置项、命令行参数与清单契约 | [01 配置项](/projects/launcher/reference/01-configuration.html) |
| 部署运维 | 构建发版、版本隔离与回滚 | [01 构建与发版](/projects/launcher/deploy/01-build-and-release.html) |
| 开发维护 | 架构链路、打包工具、故障排查 | [01 架构与构建单元](/projects/launcher/dev/01-architecture.html) |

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

::: tip 版本口径
版本号以 `newLauncherclient/package.json` 为准（当前 `1.1.5-beta.0`）；`src-core` 与 `src-windui` 共享根 `Cargo.lock`，`src-pkgtool` 被 workspace 排除、自带独立的 Cargo.lock 与构建配置。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>两个子项目是什么关系？</h4>
    <p>客户端（launcherclient）在仓库根 <code>cargo build --release</code>，打包工具（pkgtool）需进入 <code>src-pkgtool</code> 目录单独构建。两者通过 <code>version.json</code> 清单契约协作，详见[架构与构建单元](/projects/launcher/dev/01-architecture.html)。</p>
  </div>
  <div class="faq-item">
    <h4>更新源地址能随便改吗？</h4>
    <p>不能。<code>update.json</code> 与清单里的下载前缀决定程序从哪台服务器下载，请只信任官方分发的配置；<code>fail_open</code> 与 <code>require_sha256</code> 两个放行开关都只在可信环境使用。</p>
  </div>
</div>
