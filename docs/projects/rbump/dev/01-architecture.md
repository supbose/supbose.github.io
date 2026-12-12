---
layout: DocLayout
sidebar: false
title: '架构与安全'
tagline: '模块划分、VersionProvider 抽象、git 外调、设计决策与安全约束'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust 1.75+ / clap / toml_edit'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

rbump 是纯 Rust 实现的版本管理 CLI，目标行为对齐原 TypeScript 版工具。本篇面向维护者，讲清模块怎么划分、双生态怎么抽象、git 为什么外调、关键设计决策与安全约束。配置与命令的精确规格见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)，完整事实源是仓库 `docs/DEVELOPMENT.md`。

## 核心特性

### 模块划分

```text
src/
├── main.rs                 入口：模式分发（config / path / rust）
├── cli/
│   ├── args.rs             clap derive 定义 + help 文本
│   ├── interactive.rs      dialoguer 版本类型选择
│   └── errors.rs           友好错误映射
├── config/
│   ├── mod.rs              查找 → 解析(toml/yaml) → 合并默认值 → 缓存
│   └── schema.rs           Config 结构 + 默认值 + 校验
├── core/
│   ├── version.rs          VersionManager：预览/更新/发布/提交编排
│   ├── git.rs              GitManager：全部 Command 外调
│   ├── changelog.rs        ChangelogManager：分组/格式检测/插入
│   └── provider.rs         trait VersionProvider + Node/Rust 两实现
├── types.rs                ReleaseType / PackageInfo / Config 等
└── utils/
    ├── semver.rs           inc / is_prerelease / 宽松解析（v 前缀容忍）
    ├── security.rs         路径越界校验 + 发布命令白名单
    ├── path.rs             path-like 判定（./ ../ 绝对路径）
    └── logger.rs           分级日志 + spinner / emoji 输出
```

### 三种运行模式

1. **rust 模式**：`--rust` 或指定路径下有 `Cargo.toml` 且 `-r`；以 `<root>/Cargo.toml` 构造单包配置走 RustVersionProvider，发布命令固定 `cargo publish`。
2. **path 模式**：首个位置参数是路径；`resolve(cwd, path)` 下找 `package.json`（配合 `-r` 找 `Cargo.toml`），以包名构造单包配置。
3. **config 模式（默认）**：加载 `.rbump.config.*`；未指定包名时——有 `default` 用 `default`，仅一个包用该包，多包报错并列出可选名；`all` 或无类型进入交互 / 批量流程。

### 关键设计决策

- **`trait VersionProvider`**：四方法 `type / get_package_info / update_version / default_tag_format`，Node 与 Rust 两实现一一对应原 `IVersionProvider`；未来扩展 Go.mod 等只加实现、不改核心。
- **Cargo.toml 用 `toml_edit` 写回**：保留注释 / 空行 / 格式，比原正则替换更稳，兼容行为是只改 `[package] version`。
- **package.json 用 `serde_json::to_string_pretty`（2 空格）**：与原 `JSON.stringify(parsed, null, 2)` 一致。
- **日志前缀 `[rbump]` + emoji**：`--verbose` 开 debug 级，沿用原中文输出文案便于用户无感切换。
- **同步实现**：全流程串行，不引入 tokio / async，减少依赖与复杂度。
- **git 外调**：全程 `std::process::Command` 调系统 git CLI，不引入 git2 / libgit2，避免跨平台编译负担。

### 技术选型

| 领域 | crate | 版本 | 替代的原依赖 |
| --- | --- | --- | --- |
| CLI 解析 | `clap`（derive） | 4.x | 手写 parser.ts |
| 交互 | `dialoguer` | 0.11 | inquirer |
| JSON | `serde` + `serde_json` | 1.x | JSON.parse/stringify |
| YAML | `serde_yaml` | 0.9 | 自写 yaml parser |
| TOML | `toml` | 0.8 | toml npm 包 |
| Cargo.toml 保格式写回 | `toml_edit` | 0.22 | 正则替换 |
| semver | `semver` | 1.x（自实现 inc） | npm semver |
| 错误 | `anyhow` + `thiserror` | — | Error throw |
| 日期 | `chrono` | 0.4 | new Date() |
| 有序映射 | `indexmap` | 2.x | JS 对象顺序语义 |

完整版本与协议见[依赖页](/projects/rbump/deps.html)。

## 安全边界

- **路径越界校验**（`utils/security.rs`）：清单文件路径不得超出项目根目录，防止配置被篡改后写坏系统文件。
- **发布命令白名单**：`[publish].command` 受白名单约束，不是任意 shell 命令。
- **脏工作区**：默认要求干净；交互确认、非交互中止（退出码 1），`-u` 显式豁免；dry-run 只读，仅警告不阻断。
- **tag 重复检测**：打 tag 前检测是否已存在，避免覆盖。

## 与原 TS 版的关键差异

| 项 | 原 TS 版 | rbump (Rust) |
| --- | --- | --- |
| 运行时 | Node.js ≥ 18 + npm | 无（原生二进制） |
| 配置格式 | TS/JS/JSON/YAML/TOML | 仅 TOML / YAML |
| Cargo.toml 写回 | 正则替换 | `toml_edit`（保留注释格式） |
| `rbump patch` 单位置参数 | 误判为包名 | 自动识别为类型，操作 default 包 |
| dry-run 脏工作区 | 阻断 | 仅警告（只读不落盘） |
| 发布依赖 | 需 Node 生态 | 仅系统 git + 显式发布命令 |

## 版本类型的完整集合

rbump 支持 9 种版本类型（`ReleaseType`），不止"大中小"三种：

| 类型 | 语义 | 典型场景 |
| --- | --- | --- |
| `major` / `minor` / `patch` | 语义化版本三段递增 | 常规发版 |
| `pre-patch` / `pre-minor` / `pre-major` | 预发布递增（如 1.2.3-beta.0 → beta.1） | 灰度/preview |
| `next` | 自动判断下一个版本 | 不想手动选类型 |
| `as-is` | 版本不变，只重新生成 changelog/提交 | 补发说明 |
| `conventional` | 按 conventional commits 推断类型 | 提交信息规范的项目 |

单个位置参数若是版本类型（如 `rbump patch`）会被**智能识别为类型而非包名**——所以 `rbump patch` 与 `rbump <包名>` 不会混淆。非交互环境必须显式传类型，否则报"未指定版本类型"。

## 一次发版的流水线

从命令到提交，rbump 的顺序是固定的（理解它才知道 dry-run 停在哪、失败留在哪一步）：

```text
1. 解析参数 + 定位项目
   └─ 智能区分包名 / 版本类型 / 路径
2. 加载配置（默认 <-> RBUMP_CONFIG 环境变量指定）
   └─ --show-config 打印合并后的终值
3. 前置检查
   ├─ Git 工作区脏检查（dry-run 只警告不阻断；非 TTY 无 -u 直接退出码 1）
   └─ 版本 provider 识别（Node package.json / Rust Cargo.toml）
4. 计算新版本 + 生成 CHANGELOG
   └─ 从 commit 历史生成，不手工编辑
5. dry-run 分支？
   ├─ 是 → 打印旧/新版本、tag、changelog 计划、commit/push/publish 开关，结束（零落盘）
   └─ 否 → 继续
6. 落盘更新版本文件 + CHANGELOG.md
7. git add -A（≥0.1.1 修复了旧版 -u 漏掉未跟踪 CHANGELOG 的问题）
8. commit（用 commitMessage 模板）
9. tag（Node 默认 v<x>；Rust 为 <包名>@<版本>；--tag-prefix 可覆盖）
10. push / publish（按开关）
```

## VersionProvider 的扩展点

当前只有 Node 与 Rust 两个实现，新增生态（如 go.mod）只需实现四个方法，不改核心编排：

| 方法 | 职责 |
| --- | --- |
| `type` | 生态标识 |
| `get_package_info` | 读当前版本与包名 |
| `update_version` | 写回新版本 |
| `default_tag_format` | 该生态的 tag 默认格式 |

::: tip 配置格式 ≠ 被操作对象
rbump 自身配置只能是 TOML/YAML（`.rbump.config.toml/.yaml/.yml`）；`package.json`/`Cargo.toml` 出现在 `packagePaths` 里是**被改的版本文件**，不是 rbump 的配置格式。混淆这两者会导致"写了 package.json 却说没配置"。
:::

## 注意事项

::: tip 明确跳过项（Non-Goals）
`.ts/.js/.mjsx/.json` 配置、`package.json` 作为 rbump 自身配置、npm 依赖链（tsx / inquirer / ora / consola）、NODE_NO_WARNINGS 与 npm 生命周期钩子一律不支持。但 `package.json` / `Cargo.toml` 作为**被操作对象**仍照常读写。
:::

| 维护动作 | 注意点 |
| --- | --- |
| 加新 Provider | 实现 `VersionProvider` 四方法 + 在模式分发里接入，核心编排不改 |
| 改配置字段 | 同步 `config/schema.rs`、默认值、DEVELOPMENT.md 字段表与 GETTING-STARTED.md |
| 加升级类型 | 改 `utils/semver.rs` 的 inc 逻辑与 `types.rs` 的 ReleaseType 枚举，补 semver 测试 |
