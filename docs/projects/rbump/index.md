---
layout: DocLayout
sidebar: false
title: rbump
tagline: '纯 Rust 企业级版本管理工具，单包与 Monorepo 通吃，零 Node 依赖，支持 Node/Rust 混合仓库'
tags: [命令行, Rust, 版本管理]
icon: /icons/rbump.svg
headerIcon: /icons/rbump-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/mznjs/rust/rbump
download: https://crates.io/crates/rbump
website: https://docs.rs/rbump
version: v0.1.13
platform: 'Linux / macOS / Windows'
type: 命令行工具
stack: 'Rust 2021 edition / clap 4 / toml_edit 0.22'
---

## 项目定位

rbump 是一款企业级版本管理工具（独立 Rust 实现，行为对齐原 TypeScript 版 `@mznjs/mbump`），支持单包与 Monorepo 场景，并同时覆盖 **Node（`package.json`）** 与 **Rust（`Cargo.toml`）** 两类生态。当前版本 **0.1.13**，MIT 协议，edition 2021，仓库 `https://cnb.cool/mznjs/rust/rbump`。

它的核心卖点是**纯 Rust、零 Node 依赖**：不依赖 Node.js / npm / 任何 JS 运行时，配置只认 TOML / YAML（由 Rust 原生解析），Git 操作直接调用系统 `git` CLI（不引入 libgit2）。产物是单一原生二进制（发布配置开启 `lto = true` 与 `strip = true`），Linux / macOS / Windows 均可运行，运行期不需要 Rust 工具链。

0.1.7 完成了核心行为重构（`83c616a`），0.1.12 引入 conventional 真推断与一批行为修正，0.1.13 加入中英双语（i18n）。其中几项关键能力——

- **混合项目自动判定**：同一仓库里 Node 包与 Rust 包混用时，rbump 按每个包清单文件的文件名（`Cargo.toml` → Rust，`package.json` → Node）逐包判定生态，无需手动切换全局模式。
- **统一 tag 命名规则**：冲突检测、dry-run 预览、实际打 tag 三处共用同一个 `tag_name_for()` 函数，杜绝「预览显示一个 tag、实际打出另一个」或「检测时没冲突、打 tag 时才发现冲突」的不一致。
- **两遍写入与发布前置校验**：先把所有包的新版本解析完并逐个校验 tag 冲突，全部通过后才写文件；发布命令白名单也在任何写入之前校验，非法命令直接让整体失败，不会留下「版本已改一半」的状态。

能力覆盖版本管理的完整链路：

- **九种升级类型**：`major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional`，预发布规则对齐 npm `semver`（含「预发布毕业」行为），预发布标识符固定为 `beta`。
- **双生态**：Node 项目（`package.json`，`serde_json` 2 空格写回，pnpm/npm 发布）与 Rust 项目（`Cargo.toml`，`toml_edit` 保格式写回，`cargo publish`）。
- **Monorepo 编排**：多包配置、`all` 批量更新、逐包交互式选择、`IndexMap` 保留声明顺序。
- **Git 集成**：自动 commit / 打 tag / push，tag 重复检测（冲突时在任何文件写入前中止），`git add -A` 保证新增的 CHANGELOG 也进提交。
- **CHANGELOG 生成**：conventional commit 解析、emoji 分组、自动识别 keepachangelog / conventional 两种已有格式并追加，commit 链接自动适配五个平台，修复了顶部累积空行的问题。
- **安全与预览**：路径越界校验、发布命令白名单（含词边界校验）、脏工作区确认、`--dry-run` 完整预览。
- **中英双语（0.1.13）**：`--lang` / `-L` / `-l`、配置顶层 `language`、`RBUMP_LANG` 与系统 locale 五级优先级决策；help、预览表格、错误提示与 CHANGELOG 分组标题全部本地化，详见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。

统一命令形态为 `rbump [PACKAGE|PATH] [TYPE] [选项]`。四类专题文章入口见下表。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [rbump 文档中心](/projects/rbump/README.html) |
| 使用指南 | 环境准备、安装、单包 / Rust / Monorepo / 混合仓库 / 路径模式、版本类型 | [01 快速上手](/projects/rbump/guide/01-getting-started.html) |
| 参考手册 | CLI 全参数、配置字段全表、版本类型规则、tag 命名、发布与安全，以及语言 / 国际化 | [01 命令与配置参考](/projects/rbump/reference/01-cli-and-config.html) · [02 语言与国际化](/projects/rbump/reference/02-language-and-i18n.html) |
| 部署运维 | 分平台装工具链、构建、安装到 PATH、卸载 | [01 安装与验证](/projects/rbump/deploy/01-install-and-verify.html) |
| 开发维护 | 模块划分、设计决策、两遍写入机制、故障排查 | [01 架构与安全](/projects/rbump/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/rbump/license/PROJECT_NOTICE.html) |

## 整体架构

```text
用户 / CI 脚本
      │ rbump [PACKAGE|PATH] [TYPE] [选项]
      ▼
┌──────────────────────────────────────────────────────────┐
│ main.rs        智能位置参数识别 + 三种模式分发 + 脏工作区确认 │
│   ├ cli/       clap 参数解析 + dialoguer 交互 + 友好错误    │
│   ├ config/    查找 .rbump.config.* → 解析 → 合并默认值 → 缓存 │
│   ├ i18n/      五级语言决策链 + 中英消息表 + tr! 模板宏      │
│   └ core/      VersionManager 编排                        │
│       ├ provider  trait VersionProvider                   │
│       │   ├ NodeVersionProvider  (package.json / serde_json)│
│       │   └ RustVersionProvider  (Cargo.toml / toml_edit)  │
│       │   + project_type_for_path() 按文件名判生态（混合仓库）│
│       │   + tag_name_for() 统一 tag 命名（三处共用）         │
│       ├ git        std::process::Command 外调系统 git CLI   │
│       └ changelog  conventional commit 解析 + emoji 分组    │
│ utils/        semver / security / path / logger            │
└──────────────────────────────────────────────────────────┘
      │ 读写目标项目的 package.json / Cargo.toml / CHANGELOG.md
      └ 调系统 git 完成 commit / tag / push
```

分层职责：`main.rs` 先把单个位置参数是「包名」还是「版本类型」区分开（`rbump patch` 会被智能识别为类型而非包名），再按 `--rust` / 路径参数 / 默认分发到三种模式；`cli` 只解析参数与呈现；`config` 负责查找并合并配置；`core` 编排一次发版的预览→更新→提交→发布全流程，其中 `provider` 抽象双生态差异并按包路径逐包判定（`provider_for_path`），`tag_name_for()` 统一 tag 命名，`utils` 提供版本计算、路径越界校验等纯函数。数据落点都在**目标项目**：版本文件、CHANGELOG、git 仓库；rbump 自身不存状态。`i18n/` 在 CLI 入口统一决策语言并注入全局状态，库层默认中文、不读环境变量，保证上游调用行为稳定。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · crates.io 安装</div>
    <div class="value"><code>cargo install rbump</code>，命令进入 <code>~/.cargo/bin</code></div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 源码安装</div>
    <div class="value"><code>cargo install --path .</code>，从本地源码编译并安装到 PATH</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 复制二进制</div>
    <div class="value">把 <code>target/release/rbump(.exe)</code> 复制到 PATH 目录，目标机无需 Rust</div>
  </div>
  <div class="info-item">
    <div class="label">前置条件</div>
    <div class="value">Rust stable（建议 1.75+，仅编译时）+ 系统 git ≥ 2.x（运行时）+ 目标已是 git 仓库</div>
  </div>
</div>

### 首次使用

1. 确认 Rust 工具链与系统 git 可用（`rustc --version`、`git --version`）；Windows 需装 MSVC 链接器。
2. `cargo build --release` 构建，或 `cargo install rbump` / `cargo install --path .` 一步安装到 PATH。
3. 验证 `rbump --version`（应输出 `rbump 0.1.13`）与 `rbump --help`；需要指定输出语言时加 `--lang zh|en`（详见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)）。
4. 在**已是 git 仓库**的目标项目根目录，先跑 `rbump patch --dry-run` 预览。
5. 确认预览无误后去掉 `--dry-run` 正式发版；Monorepo / 混合仓库先写好 `.rbump.config.toml`，把 `package.json` 与 `Cargo.toml` 都列进 `[packagePaths]`。
6. 发版后按[故障排查](/projects/rbump/dev/02-troubleshooting.html)核对 commit / tag / CHANGELOG 是否符合预期。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么不需要 Node.js？</h4>
    <p>rbump 是纯 Rust 原生二进制，配置只认 TOML / YAML，git 操作外调系统 git CLI，不依赖任何 JS 运行时。这点是它相对原 TS 版工具的核心优势：CI 缓存、构建时长、版本漂移都更省心。</p>
  </div>
  <div class="faq-item">
    <h4>怎么让 rbump 输出英文 / 固定某种语言？</h4>
    <p>用 <code>--lang en</code>（或 <code>-L en</code> / <code>-l en</code>）、环境变量 <code>RBUMP_LANG=en</code>，或在配置顶层写 <code>language = "en"</code>。优先级为配置 &gt; CLI &gt; 环境变量 &gt; 系统 locale &gt; 默认英文；配置优先级最高，连 <code>--help</code> 都跟随。详见 <a href="/projects/rbump/reference/02-language-and-i18n.html">语言与国际化</a>。</p>
  </div>
  <div class="faq-item">
    <h4>运行 rbump 有什么前提？</h4>
    <p>目标项目必须已是 git 仓库（先 <code>git init</code> 或 clone），且系统 <code>git</code> 在 PATH 中——自动提交、打 tag、取 commit 历史都靠它。运行期不需要 Rust，只有自己编译时才需要。</p>
  </div>
  <div class="faq-item">
    <h4>单位置参数 rbump patch 会被当成包名吗？</h4>
    <p>不会。<code>main.rs</code> 会判断单个位置参数能否解析为合法版本类型，能则当作类型、自动操作 default 包；原 TS 版会误判为包名报错。想传与类型同名的包名时请配合配置显式指定。</p>
  </div>
  <div class="faq-item">
    <h4>同一仓库能同时管 Node 和 Rust 包吗？</h4>
    <p>能。0.1.7 起按每个包的清单文件文件名判定生态（<code>Cargo.toml</code> → Rust，<code>package.json</code> → Node），把两种路径都写进 <code>[packagePaths]</code> 即可，无需设置全局模式，也无需给混合包加 <code>-r</code>。</p>
  </div>
  <div class="faq-item">
    <h4>Rust 包的 tag 为什么是 name@ver，custom 前缀后又变了？</h4>
    <p>tag 前缀为默认值 <code>v</code> 时走各生态默认规则：Node 主包 <code>v{ver}</code>、Node 子包与 Rust 包 <code>{name}@{ver}</code>。一旦把前缀改成非 <code>v</code> 的值（<code>--tag-prefix</code> 或 <code>tagPrefix</code>），所有包统一变成 <code>{前缀}{version}</code>。三处（冲突检测 / 预览 / 打 tag）共用同一函数，保证一致。</p>
  </div>
  <div class="faq-item">
    <h4>配置字段为什么用 camelCase？</h4>
    <p>配置字段是 camelCase（<code>tagPrefix</code>、<code>autoCommit</code>），CLI 选项是 kebab-case（<code>--tag-prefix</code>、<code>--no-push</code>），二者不要混淆；写成 snake_case 不会生效。</p>
  </div>
</div>
