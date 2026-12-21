---
layout: DocLayout
sidebar: false
title: '通用启动器 (Launcher)'
tagline: '通用程序下载安装器，支持自更新、必要库检测与离线安装'
tags: [桌面端, Windows, Rust]
icon: /icons/launcher.svg
headerIcon: /icons/launcher-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/rust/wind-ui/newLauncherclient
download: https://1827033908.share.123pan.cn/123pan/tVd8jv-L3Ewh
website: https://launcherclient.qsw.us.ci/
version: v1.1.8
platform: Windows x64
type: 桌面应用
stack: 'Rust + Wind UI'
---

## 项目定位

通用启动器是一款面向 Windows 的程序分发与安装工具（QsLtd 独立更新程序），把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」的完整链路做成统一界面。产品定位是「启动器 + 联网升级」：联网时自动检查并应用更新，多镜像并发容灾、断点续传、SHA256 校验、失败回滚；VC++ 运行时、WebView2 等依赖在后台自动补齐。断网时按配置退化为纯启动器，直接静默拉起本机已安装的程序。

同一仓库内还提供两个配套产物：精简版启动下载器 `lite`（模态弹窗、六态固定框体、默认无服务 / 不提权 / 无插件，适合只需检测—下载—校验—安装的轻量场景）与图形化打包工具 `pkgtool`（供分发方制作启动器消费的更新包，分卷 zip + 校验值 + 版本清单）。当前版本 `1.1.8`，采用 MIT 许可。

| 构建单元 | 仓库位置 | 职责 | 独立部署 | 数据落点 |
| --- | --- | --- | --- | --- |
| 完整客户端 `launcherclient.exe` | `src-core`（qsltd-updater-core）+ `src-windui`（launcherclient-windui），同属 workspace | 读 `update.json`、探测镜像、拉清单、并发下载、SHA256 校验、解压安装、补库、拉起目标程序 | 随目标程序一起分发，无服务端 | `%APPDATA%\<app_name>\`：`app.json`、`app\app_<版本>\`、`downloads\`、`logs\updater.log` |
| 精简版 `lite.exe` | `lite/`（crate `lite`），workspace 第三个成员，复用 `src-core` 与本地 `windui` | 模态弹窗六态固定框体、后台检测、下载暂停、校验、安装、启动；默认无服务 / 不提权 / 无插件 | 随包分发在 `dist/<版本>/lite/`，`update.json` 与 exe 同目录 | 与完整客户端共用 `%APPDATA%\<app_name>\` 布局 |
| 打包工具 `pkgtool.exe` | `src-pkgtool`（qsltd-pkgtool），被根 `Cargo.toml` 的 `exclude` 排除在 workspace 外 | 登记文件、分卷压缩、计算 SHA256、生成 `version.json` 清单 | 仅分发侧本地运行，自带独立 Cargo.lock 与构建配置 | 输出目录的分卷 zip + 每镜像一份 `version.json` |

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [Launcher 文档中心](/projects/launcher/README.html) |
| 使用指南 | 完整客户端升级流程、lite 精简版、打包工具出包 | [01 终端用户使用](/projects/launcher/guide/01-end-user.html) |
| 参考手册 | 配置项、命令行参数与清单契约 | [01 配置项](/projects/launcher/reference/01-configuration.html) |
| 部署运维 | 构建发版、版本隔离与回滚 | [01 构建与发版](/projects/launcher/deploy/01-build-and-release.html) |
| 开发维护 | 架构链路、打包工具、故障排查 | [01 架构与构建单元](/projects/launcher/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/launcher/license/PROJECT_NOTICE.html) |

## 整体架构

```text
【分发侧】pkgtool.exe
   walkdir 登记文件 → 分卷 zip → SHA256 → version.json
      └─ 上传 CDN（每个镜像一份清单 + 分卷）

【完整客户端】launcherclient.exe / 【精简版】lite.exe
   update.json（更新源 / 目标程序）
      → 短超时并发探测多镜像，取最先成功者（lite 另有 20s 检测看门狗）
      → manifest.rs 拉 version.json，semver 比较版本
      → parts.rs 并发下载分卷、断点续传、逐卷比对 part_sha256
         （DownloadPause 注入暂停态，.part 保留断点）
      → install.rs 解压到 app_<版本>，prereq.rs 补齐运行库（lite 默认关闭）
      → 拉起目标程序 → cleanup.rs 清理旧版本目录至 max_versions

【本地数据】%APPDATA%/<app_name>/
   app.json（当前版本） | app/app_<版本>/（安装） | downloads/（缓存） | logs/updater.log
```

两个客户端与打包工具不直接通信，只靠 `version.json` 清单契约协作：分发侧产出清单，客户端消费清单。`launcherclient` 与 `lite` 共用 `src-core` 的后端逻辑（`cli.rs` → `config.rs` → `manifest.rs` → `parts.rs` → `install.rs`），由 `flow.rs` 编排阶段并经 `PhaseHandle` 推快照给各自的 UI；区别只在界面壳（`src-windui` 完整状态屏 vs `lite` 六态模态弹窗）与默认边界。断网时按 `fail_open` 退化为纯启动器，直接静默拉起本机已装版本；完整调用链见[架构与构建单元](/projects/launcher/dev/01-architecture.html)。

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

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 分发侧出包</div>
    <div class="value">在 <code>src-pkgtool</code> 目录构建 <code>pkgtool.exe</code>，登记文件与 CDN 前缀后产出分卷 zip + <code>version.json</code>，上传即完成发布。见 <a href="/projects/launcher/guide/02-pkgtool.html">pkgtool 打包出包</a>。</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 完整客户端构建</div>
    <div class="value">仓库根 <code>cargo build --release</code> 产出 <code>launcherclient.exe</code>，随目标程序附上 <code>update.json</code> 即可分发。见 <a href="/projects/launcher/deploy/01-build-and-release.html">构建与发版</a>。</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · lite 精简版</div>
    <div class="value"><code>npm run lite:release</code> 产出 <code>dist/&lt;版本&gt;/lite/lite.exe</code>，默认无服务 / 不提权 / 无插件；带服务应用用 <code>lite:release:service</code>。见 <a href="/projects/launcher/guide/03-lite.html">lite 精简版下载器</a>。</div>
  </div>
</div>

### 首次使用

1. **分发方**：按 [pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html) 生成分卷包与 `version.json`，上传到 `update.json` 指向的 CDN。
2. **集成方**：把 `launcherclient.exe` 与 `update.json` 随程序包发出；配置字段见[配置项](/projects/launcher/reference/01-configuration.html)，重点核对更新源、目标程序、`fail_open`、`require_sha256`。
3. **终端用户**：双击启动器，观察阶段状态屏走到 Done；验证方式是 `%APPDATA%\<app_name>\app.json` 记录新版本，且目标程序被拉起。断网时应静默拉起本机已装版本。

::: tip 版本口径
版本号以 `newLauncherclient/package.json` 为准（当前 `1.1.8`），与根 `Cargo.toml` 的 `[workspace.package] version`、`src-pkgtool/Cargo.toml` 保持一致。`src-core`、`src-windui`、`lite` 三个成员共享根 `Cargo.lock`；`src-pkgtool` 被 workspace 排除、自带独立的 Cargo.lock 与构建配置。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>三个构建单元是什么关系？</h4>
    <p>完整客户端（launcherclient）与精简版（lite）都在仓库根 <code>cargo build --release</code> 构建（同为 workspace 成员、共用 <code>src-core</code> 后端）；打包工具（pkgtool）需进入 <code>src-pkgtool</code> 目录单独构建。三者通过 <code>version.json</code> 清单契约协作，详见[架构与构建单元](/projects/launcher/dev/01-architecture.html)。</p>
  </div>
  <div class="faq-item">
    <h4>更新源地址能随便改吗？</h4>
    <p>不能。<code>update.json</code> 与清单里的下载前缀决定程序从哪台服务器下载，请只信任官方分发的配置；<code>fail_open</code> 与 <code>require_sha256</code> 两个放行开关都只在可信环境使用。</p>
  </div>
</div>
