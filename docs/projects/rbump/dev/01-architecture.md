---
layout: DocLayout
sidebar: false
title: '架构与安全'
tagline: '模块划分、混合生态判定、统一 tag 函数、两遍写入、设计决策与安全约束'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / clap 4 / toml_edit 0.22'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 是纯 Rust 实现的版本管理 CLI，目标行为对齐原 TypeScript 版工具（`@mznjs/mbump`）。本篇面向维护者，讲清模块怎么划分、双生态与混合仓库如何判定、tag 命名为何统一、一次发版的流水线、关键设计决策与安全约束。配置与命令的精确规格见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)，完整事实源是仓库源码（`src/`）与 `docs/DEVELOPMENT.md`。

## 核心特性

### 模块划分

```text
src/
├── main.rs                 入口：智能位置参数识别 + 三种模式分发 + 脏工作区确认
├── lib.rs                  库入口（cli/config/core/i18n/types/utils 对外暴露）
├── i18n/
│   ├── mod.rs              语言决策链（五级优先级）+ 全局 AtomicU8 + tr! 模板宏
│   └── messages.rs         中英消息表（define_messages! 并排定义，单一数据源）
├── cli/
│   ├── mod.rs
│   ├── args.rs             clap derive 定义 + HELP_FOOTER 用法示例 + effective_* 合并
│   ├── interactive.rs      dialoguer 版本类型选择 / 逐包选择 / 继续确认
│   └── errors.rs           友好错误映射 display_error
├── config/
│   ├── mod.rs              查找 → 解析(toml/yaml) → 合并默认值 → 缓存
│   └── schema.rs           validate_config(_with) 校验（空 message/prefix/包路径）
├── core/
│   ├── mod.rs
│   ├── version.rs          VersionManager：预览/两遍写入/发布/提交编排
│   ├── git.rs              GitManager：全部 Command 外调系统 git
│   ├── changelog.rs        ChangelogManager：分组/格式检测/插入
│   └── provider.rs         trait VersionProvider + Node/Rust 实现 + 生态判定 + tag 命名
├── types.rs                ReleaseType / ProjectType / PackageInfo / Config / UpdateOptions 等
└── utils/
    ├── mod.rs
    ├── semver.rs           inc / is_prerelease / 宽松解析（v、=、缺位补 0、防溢出）
    ├── security.rs         路径越界校验 + 发布命令白名单
    ├── path.rs             is_path_like 判定 + resolve / clean_path
    └── logger.rs           分级日志 + spinner / emoji 输出 + 颜色开关
tests/
└── integration_test.rs     临时 git 仓库端到端测试
```

### 三种运行模式（main.rs 的分发）

1. **rust 模式**（`--rust`）：以 `<root>/Cargo.toml` 构造单包，走 `RustVersionProvider`，`releaseType` 固定 `patch`；0.1.12 起同样读取目标目录配置的 `defaults` / `git` / `publish`（`packagePaths` 由 Cargo.toml 覆盖为单包），并支持 `--show-config`。发布命令默认 `cargo publish`。路径参数若 path-like 则切到该目录。
2. **path 模式**（首个位置参数是路径）：`resolve(cwd, path)` 下找 `package.json`（带 `-r` 则等价切到 rust 模式找 `Cargo.toml`），加载目标目录配置的 defaults/git/publish，`packagePaths` 覆盖为单包；`--show-config` 生效。
3. **config 模式（默认）**：加载 `.rbump.config.*`；未指定包名时——有 `default` 用 `default`，仅一个包用该包，多包报错列出可选名；`all` 进入批量/交互流程。

注意：0.1.7 的**混合仓库**靠 `project_type_for_path` 按每包文件名判生态，属于 config 模式的能力，与全局 `-r` 模式是两条独立路径——混合仓库不给包加 `-r`。

### 关键设计决策

- **`trait VersionProvider`**：四方法 `project_type / get_package_info / update_version / default_tag_format`，Node 与 Rust 两实现对应原 `IVersionProvider`；新增生态（如 go.mod）只加实现、不改核心。
- **按路径判生态**（`provider_for_path`）：`project_type_for_path` 以文件名（`Cargo.toml`/`package.json`）判定，文件名不匹配时回退子串匹配、兜底 Node——这是 0.1.7 支持混合仓库的基础。
- **统一 tag 命名**（`tag_name_for`）：前缀为 `v` 时走 provider 默认规则，否则所有包统一 `{前缀}{version}`；冲突检测、预览、打 tag 三处共用，避免规则漂移。
- **两遍写入**：`update_version_inner` 先解析所有包的新版本并逐个校验 tag 冲突（第一遍），全部通过后再写文件（第二遍），批量中途失败不会留下部分包已改的状态。
- **发布前置校验**：发布命令白名单在所有写入之前统一校验，非法命令整体失败。
- **Cargo.toml 用 `toml_edit` 写回**：保留注释 / 空行 / 格式，比原正则替换更稳，只改 `[package] version`。
- **package.json 用 `serde_json::to_string_pretty`（2 空格）**：与原 `JSON.stringify(parsed, null, 2)` 一致。
- **有序映射**：`IndexMap` 保留 `packagePaths` 声明顺序，保证 `all` 批量与 JS 对象语义一致（default 包先处理）。
- **同步实现**：全流程串行，不引入 tokio / async。
- **git 外调**：全程 `std::process::Command` 调系统 git CLI，不引入 git2 / libgit2，避免跨平台编译负担。
- **日志**：`[rbump]` 风格 + emoji，`--verbose` 开 debug 级；`NO_COLOR` / `CLICOLOR=0` 显式关色（Windows 兜底）。
- **语言在 CLI 入口统一决策**（0.1.13）：`parse_cli()` 用 `peek_language()` 预读配置 + `pre_scan_lang()` 预扫描 argv，经 `detect()` 解析五级链注入全局状态；`localized_command()` 按语言重写 clap help。库层 `lang()` 未初始化恒返回中文、不读环境变量，保证直接调用 `VersionManager` 的上游行为不变。
- **conventional 真推断**（0.1.12）：`conventional_version()` 读自上次 tag 的 commit subject → `infer_release_type()`（`!:`/`BREAKING`→major、`feat`→minor、`fix`/`perf`→patch，无命中回退 patch），菜单预览与正式计算共用，避免结果漂移。
- **默认包精确判定**（0.1.12 P2-2）：Rust 清单必须位于仓库根才算默认包，`crates/*/Cargo.toml` 等 workspace 子包不再误触发生成 CHANGELOG。
- **P2/P3 加固**：commit 失败写入 `result.error` 并返回非零（不再继续打 tag/push）；交互批量部分失败返回退出码 1；发布命令白名单词边界校验拦截 `cargo publishx`；CHANGELOG 新条目插在主标题之后、旧版本之前。

### 技术选型

| 领域 | crate | 版本 | 替代的原依赖 |
| --- | --- | --- | --- |
| CLI 解析 | `clap`（derive） | 4.6.6 | 手写 parser.ts |
| 交互 | `dialoguer` | 0.11 | inquirer |
| JSON | `serde` + `serde_json` | 1.x | JSON.parse/stringify |
| YAML | `serde_yaml` | 0.9 | 自写 yaml parser |
| TOML | `toml` | 0.8 | toml npm 包 |
| Cargo.toml 保格式写回 | `toml_edit` | 0.22 | 正则替换 |
| semver | `semver` | 1.x（inc 自实现） | npm semver |
| 表格预览 | `comfy-table` | =7.2.1（精确锁定） | console.table |
| 进度条 | `indicatif` | 0.17 | ora |
| 错误 | `anyhow` + `thiserror` | 1 / 2 | Error throw |
| 日期 | `chrono` | 0.4 | new Date() |
| 有序映射 | `indexmap` | 2.x | JS 对象顺序语义 |
| 系统区域语言 | `sys-locale` | 0.3.2 | 双语自动检测（Windows/macOS 系统首选语言） |

完整版本与协议见[依赖页](/projects/rbump/deps.html)。

### VersionProvider 的扩展点

| 方法 | 职责 |
| --- | --- |
| `project_type` | 生态标识（`ProjectType::Node` / `Rust`），决定默认发布命令 |
| `get_package_info` | 读当前版本与包名（缺 version 用 `0.0.0`） |
| `update_version` | 写回新版本（Node 全量 pretty、Rust 保格式） |
| `default_tag_format` | 该生态的默认 tag 格式（前缀 `v` 时生效） |

新增生态需实现四方法，并在 `project_type_for_path` 里加文件名判定分支；核心编排不改。

## 一次发版的流水线

从命令到提交的顺序是固定的（理解它才知道 dry-run 停在哪、失败留在哪一步；取自 `main.rs` 与 `core/version.rs`）：

```text
1. 解析参数 + 智能识别位置参数（包名 / 版本类型 / 路径）
2. 三种模式分发（rust / path / config）
3. --show-config 分支：打印合并配置并提前退出（不落盘）
4. 前置检查
   ├─ 合并 CLI 与 defaults
   ├─ Git 工作区脏检查（dry-run 只警告；非 TTY 无 -u 退出码 1）
   └─ 按每包路径判生态，构造 provider
5. dry-run 分支？
   ├─ 是 → preview_update：算每包新版本 + tag（不校验冲突），表格打印，结束（零落盘）
   └─ 否 → 继续
6. 第一遍：解析所有包新版本 + 逐个校验 tag 冲突 → 任一冲突整体中止
   └─ 若带 --publish：发布命令白名单在此前已统一校验，非法则中止
7. 第二遍：全部校验通过后才写版本文件
8. 生成 CHANGELOG（仅 default 包或非批量模式；autoCommit 时 git add -A）
9. 发布（--publish，按包生态执行命令，cwd=包目录）
10. Git commit（模板替换）→ tag（默认包走 commitAndPush，子包独立 tag）→ push（按开关）
```

`all` 不带类型的交互路径略有不同：TTY 下先逐包收集选择，再逐包 `update_version`（`auto_commit=false`、`push=false`），最后 `git_commit_and_push` 统一提交并为每包独立打 tag；非 TTY 直接报错要求显式类型。

## 安全边界

- **路径越界校验**（`utils/security.rs`）：`validate_path` 要求清单路径解析后以项目根为前缀，防止配置被篡改后写坏系统文件。
- **发布命令白名单**（`validate_command`）：只接受 `pnpm/npm/cargo/yarn/bun publish` 开头的命令，且命令中不得包含分号、竖线、反引号、`$`、换行符或 `&&` 等注入字符；在任何写入前校验。
- **脏工作区**：默认要求干净；交互确认、非交互中止（退出码 1），`-u` 显式豁免；dry-run 只读，仅警告不阻断。
- **tag 冲突检测**：`git rev-parse --verify <tag>`，批量第一遍统一校验，冲突在任何写入前中止，避免「版本已改、tag 没打」。
- **git 失败可见化**：对 add/commit/tag/push 检查退出码并 warn 输出；`git add -A` 而非 `-u`，保证新增 CHANGELOG 进提交；`core.autocrlf=false` 避免 Windows 行尾干扰。

## 与原 TS 版的关键差异

| 项 | 原 TS 版 | rbump (Rust) |
| --- | --- | --- |
| 运行时 | Node.js ≥ 18 + npm | 无（原生二进制） |
| 配置格式 | TS/JS/JSON/YAML/TOML | 仅 TOML / YAML |
| Cargo.toml 写回 | 正则替换 | `toml_edit`（保留注释格式） |
| `rbump patch` 单位置参数 | 误判为包名 | 智能识别为类型，操作 default 包 |
| 混合仓库 | 需切换模式 | 按每包文件名自动判生态 |
| 输出语言 | 仅中文 | 中英双语，配置 / `--lang` / 系统 locale 五级优先级；CHANGELOG 分组标题同步 |
| dry-run 脏工作区 | 阻断 | 仅警告（只读不落盘） |
| 批量 tag 一致性 | 检测与创建规则可能不一致 | 统一 `tag_name_for`，写入前全量校验 |
| 发布依赖 | 需 Node 生态 | 仅系统 git + 显式白名单命令 |

## 测试

`tests/integration_test.rs` 做临时 git 仓库端到端：建仓 → 多次 commit → bump → 断言版本文件 / commit / tag / CHANGELOG。单元测试分布在各模块：semver 全类型与预发布边界表、provider 的 roundtrip 与格式保留、tag 命名、changelog 格式检测与「顶部空行不累积」及「插入主标题之后」、security 的路径越界与命令注入拒绝及白名单词边界、i18n 的语言解析与中英优先级链、`cli/args.rs` 的 `-L`/`-l` 双别名解析、`interactive.rs` 的菜单预览值与正式计算逐项一致、`cli/errors.rs` 的中英错误分类与批量失败退出码。构建 / 测试命令：

```bash
cargo build --release
cargo test
cargo clippy -- -D warnings
```

## 注意事项

::: tip 配置格式 ≠ 被操作对象
rbump 自身配置只能是 TOML/YAML（`.rbump.config.toml/.yaml/.yml`）；`package.json`/`Cargo.toml` 出现在 `packagePaths` 里是**被改的版本文件**，不是 rbump 的配置格式。混淆这两者会导致「写了 package.json 却说没配置」。
:::

::: tip 明确跳过项（Non-Goals）
`.ts/.js/.mjsx/.json` 配置、`package.json` 作为 rbump 自身配置、npm 依赖链（tsx / inquirer / ora / consola）、NODE_NO_WARNINGS 与 npm 生命周期钩子一律不支持。但 `package.json` / `Cargo.toml` 作为**被操作对象**仍照常读写。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 加新 Provider | 实现 `VersionProvider` 四方法 + 在 `project_type_for_path` 加判定分支，核心编排不改 |
| 改配置字段 | 同步 `src/types.rs`、默认值、`config/schema.rs` 校验、`docs/DEVELOPMENT.md` 与本套参考手册 |
| 改 tag 规则 | 只改 `provider.rs` 的 `tag_name_for`，确保冲突检测 / 预览 / 打 tag 三处仍共用同一函数 |
| 加升级类型 | 改 `utils/semver.rs` 的 inc 逻辑与 `types.rs` 的 `ReleaseType` 枚举，补 semver 测试 |
| 改流水线顺序 | 保持「先校验全部、再写入」的两遍结构，避免批量半改状态回归 |
| 改语言 / 文案 | 同时改 `i18n/messages.rs` 的中英两栏（占位符集合须一致）、`cli/args.rs` 的 `localized_command()` 映射与新语言取值 |
