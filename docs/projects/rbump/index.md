---
layout: DocLayout
sidebar: false
title: rbump
tagline: '纯 Rust 企业级版本管理工具，单包与 Monorepo 通吃，零 Node 依赖'
tags: [命令行, Rust, 版本管理]
icon: /icons/rbump.svg
iconBg: 'linear-gradient(135deg, rgba(255,183,77,0.22), rgba(255,183,77,0.06))'
github: https://cnb.cool/supbose/mznjs/rbump
download: ''
website: ''
version: v0.1.2
platform: 'Linux / macOS / Windows'
type: 命令行工具
stack: 'Rust 1.75+ / clap / toml_edit'
---

## 项目定位

rbump 是一款企业级版本管理工具（独立 Rust 实现，行为对齐原 TypeScript 版工具），支持单包与 Monorepo 场景。当前版本 **0.1.2**，MIT 协议，edition 2021，仓库 `https://cnb.cool/supbose/mznjs/rbump`。

它的核心卖点是**纯 Rust、零 Node 依赖**：不依赖 Node.js / npm / 任何 JS 运行时，配置只认 TOML / YAML，由 Rust 原生解析；git 操作直接调用系统 `git` CLI，不引入 libgit2。产物是单一原生二进制（发布配置开启 `lto = true` 与 `strip = true`，约 3 MB），任何能装 Rust 工具链的系统（Linux / macOS / Windows）都能编译运行。

能力覆盖版本管理的完整链路：

- **九种升级类型**：major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional。
- **双生态**：Node 项目（`package.json`，pnpm/npm 发布）与 Rust 项目（`Cargo.toml`，`toml_edit` 保格式写回，cargo publish）。
- **Monorepo**：多包配置、`all` 批量更新、逐包交互选择。
- **Git 集成**：自动 commit / 打 tag（`v{ver}` 或 `{name}@{ver}`）/ 推送，tag 重复检测。
- **CHANGELOG 生成**：conventional commit 解析、emoji 分组、双格式检测、五平台 commit 链接。
- **安全与预览**：路径越界校验、发布命令白名单、脏工作区确认、`--dry-run` 完整预览。

统一命令形态为 `rbump [PACKAGE|PATH] [TYPE] [选项]`。四类专题文章入口见下表。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [rbump 文档中心](/projects/rbump/README.html) |
| 使用指南 | 环境准备、安装、单包 / Rust / Monorepo / 路径模式、版本类型 | [01 快速上手](/projects/rbump/guide/01-getting-started.html) |
| 参考手册 | CLI 全参数、配置字段全表、版本类型规则、发布与安全 | [01 命令与配置参考](/projects/rbump/reference/01-cli-and-config.html) |
| 部署运维 | 分平台装工具链、构建、安装到 PATH、卸载 | [01 安装与验证](/projects/rbump/deploy/01-install-and-verify.html) |
| 开发维护 | 模块划分、设计决策、故障排查 | [01 架构与安全](/projects/rbump/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/rbump/license/PROJECT_NOTICE.html) |

## 整体架构

```text
用户 / CI 脚本
      │ rbump [PACKAGE|PATH] [TYPE] [选项]
      ▼
┌──────────────────────────────────────────────┐
│ cli/          clap 参数解析 + 交互选择 + 友好错误 │
│ config/       查找 .rbump.config.* → 解析 → 合并默认值 → 缓存 │
│ core/         VersionManager 编排              │
│   ├ provider  trait VersionProvider            │
│   │            ├ NodeVersionProvider  (package.json / serde_json) │
│   │            └ RustVersionProvider  (Cargo.toml / toml_edit)    │
│   ├ git        std::process::Command 外调系统 git CLI │
│   └ changelog  conventional commit 解析 + emoji 分组 + 插入 │
│ utils/        semver / security / path / logger  │
└──────────────────────────────────────────────┘
      │ 读写目标项目的 package.json / Cargo.toml / CHANGELOG.md
      └ 调系统 git 完成 commit / tag / push
```

分层职责：`cli` 只解析参数与呈现；`config` 负责查找并合并配置；`core` 编排一次发版的预览→更新→提交→发布全流程，其中 `provider` 抽象双生态差异（未来扩展 Go.mod 等只需加实现）；`utils` 提供版本计算、路径越界校验等纯函数。数据落点都在**目标项目**：版本文件、CHANGELOG、git 仓库；rbump 自身不存状态。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · cargo 安装（推荐）</div>
    <div class="value"><code>cargo install --path .</code>，命令进入 <code>~/.cargo/bin</code></div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 复制二进制</div>
    <div class="value">把 <code>target/release/rbump(.exe)</code> 复制到 PATH 目录，目标机无需 Rust</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 绝对路径调用</div>
    <div class="value">不污染 PATH，直接用 <code>/path/to/rbump --version</code></div>
  </div>
  <div class="info-item">
    <div class="label">前置条件</div>
    <div class="value">Rust ≥ 1.75（仅编译时）+ 系统 git ≥ 2.x（运行时）+ 目标已是 git 仓库</div>
  </div>
</div>

### 首次使用

1. 确认 Rust 工具链与系统 git 可用（`rustc --version`、`git --version`）；Windows 需装 MSVC 链接器。
2. `cargo build --release` 构建，或 `cargo install --path .` 一步安装到 PATH。
3. 验证 `rbump --version` 与 `rbump --help` 能正常输出。
4. 在**已是 git 仓库**的目标项目根目录，先跑 `rbump patch --dry-run` 预览。
5. 确认预览无误后去掉 `--dry-run` 正式发版；Monorepo 先写好 `.rbump.config.toml`。
6. 发版后按[故障排查](/projects/rbump/dev/02-troubleshooting.html)核对 commit / tag / CHANGELOG 是否符合预期。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么不需要 Node.js？</h4>
    <p>rbump 是纯 Rust 原生二进制，配置只认 TOML / YAML，git 操作外调系统 git CLI，不依赖任何 JS 运行时。这点是它相对原 TS 版工具的核心优势：CI 缓存、构建时长、版本漂移都更省心。</p>
  </div>
  <div class="faq-item">
    <h4>运行 rbump 有什么前提？</h4>
    <p>目标项目必须<br>已是 git 仓库（先 <code>git init</code> 或 clone），且系统 <code>git</code> 在 PATH 中——自动提交、打 tag、取 commit 历史都靠它。运行期不需要 Rust，只有自己编译时才需要。</p>
  </div>
  <div class="faq-item">
    <h4>单位置参数 rbump patch 会被当成包名吗？</h4>
    <p>不会。原 TS 版会误判，Rust 版能自动把 <code>patch</code> 识别为升级类型并操作 default 包。</p>
  </div>
  <div class="faq-item">
    <h4>配置字段为什么用 camelCase？</h4>
    <p>配置字段是 camelCase（<code>tagPrefix</code>、<code>autoCommit</code>），CLI 选项是 kebab-case（<code>--tag-prefix</code>、<code>--no-push</code>），二者不要混淆；写成 snake_case 不会生效。</p>
  </div>
</div>
