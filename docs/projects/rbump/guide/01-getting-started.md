---
layout: DocLayout
sidebar: false
title: '快速上手'
tagline: '从环境准备到单包/Rust/Monorepo/混合仓库发版，含 dry-run、九种升级类型与语言切换'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本篇按真实发版顺序走一遍 rbump：先确认环境，再针对单包 Node、单包 Rust、Monorepo、混合仓库、路径模式分别给出可复制命令，最后讲 dry-run 预览与九种升级类型。所有命令默认在**目标项目根目录**执行，且该项目已是 git 仓库。全参数与配置字段见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)，新环境从零装工具链见[安装与验证](/projects/rbump/deploy/01-install-and-verify.html)。

## 核心特性

- **零配置单包**：根目录只有 `package.json` 时直接 `rbump patch`，自动 commit + tag + CHANGELOG；单个位置参数是合法版本类型时会被智能识别为类型、操作 default 包。
- **双生态**：Node 用 `package.json`（`serde_json` 2 空格写回），Rust 加 `-r` 用 `Cargo.toml`（`toml_edit` 保注释与格式）。
- **混合 Monorepo（0.1.7）**：`[packagePaths]` 里可混写 `package.json` 与 `Cargo.toml` 路径，rbump 按文件名逐包判定生态，无需全局切换、无需给混合包加 `-r`。
- **有序批量**：`all` 用 `IndexMap` 保留配置声明顺序处理；不带类型时逐包交互选版本、最后统一提交并为每包独立打 tag。
- **dry-run**：完整预览旧版本、新版本、tag、CHANGELOG 与 commit/push/publish 开关，不落盘；遇脏工作区仅警告不阻断。
- **安全**：路径越界校验、发布命令白名单（在写入前校验、带词边界）、脏工作区确认。
- **中英双语（0.1.13）**：`--lang` / `-L` / `-l`、配置 `language`、`RBUMP_LANG` 与系统 locale 决定输出语言；精确规则见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。

## 使用场景

- **本地单包发版**：`rbump patch` / `minor` / `major`，默认自动提交与打 tag。
- **Rust crate 发版**：`rbump -r patch`，tag 走 `<包名>@<版本>`（前缀为默认 `v` 时）。
- **Monorepo 批量**：`rbump all minor` 按声明顺序升所有包，或 `rbump all` 逐包交互选类型。
- **混合仓库**：一个 `[packagePaths]` 里同时列 Node 包与 Rust 包，`rbump all patch` 一次升级全部。
- **临时指定目录**：`rbump ./packages/x patch`，不写配置也能发子包。
- **CI 预览**：`rbump all minor --dry-run` 先看会做什么，再决定是否落地。

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| 操作系统 | Linux / macOS / Windows 10+ | 产物是单一原生二进制，跨平台一致 |
| 系统 git | ≥ 2.x 且在 PATH | commit / tag / 取 commit 历史都调系统 git CLI |
| 目标项目 | 已初始化的 git 仓库 | 先 `git init` 或 clone，否则 Git 集成步骤无法工作 |
| Rust 工具链 | 仅编译时需 stable（建议 1.75+） | 运行 rbump 不需要 Rust；Windows 编译需 MSVC 链接器 |
| Node.js | 不需要 | 这是相对原 TS 版的核心优势 |

### 1. 安装 rbump

```bash
# 从 crates.io 安装（最省事），或从源码安装（在 rbump 仓库根目录）
cargo install rbump
# cargo build --release && cargo install --path .
rbump --version      # 应输出 rbump 0.1.13
```

详细的分平台工具链安装见[安装与验证](/projects/rbump/deploy/01-install-and-verify.html)。

### 2. 单包 Node 项目（零配置）

项目根目录只有 `package.json`、无需任何配置文件时：

```bash
rbump patch          # 1.2.3 -> 1.2.4，自动 commit + tag v1.2.4 + 更新 CHANGELOG
rbump minor          # 1.2.3 -> 1.3.0
rbump major          # 1.2.3 -> 2.0.0
rbump patch --no-push # 只本地提交打 tag，不推远端（避免误推）
```

零配置默认操作当前目录的 `package.json`，tag 前缀默认 `v`。`rbump patch` 只有一个位置参数，会被智能识别为**版本类型**而非包名。

### 3. 单包 Rust 项目

含 `Cargo.toml` 的目录可加 `-r`（或 `--rust`）显式声明 Rust 模式；rbump 用 `toml_edit` 保格式写回，注释、空行、排版都保留。0.1.12 起 Rust 模式也读取目标目录配置的 `defaults` / `git` / `publish`（`packagePaths` 由根 `Cargo.toml` 覆盖为单包），因此 `-r` 同样支持 `--show-config`：

```bash
rbump -r patch       # Cargo.toml 0.4.1 -> 0.4.2，tag 为 <包名>@0.4.2
rbump --rust minor
```

tag 前缀为默认 `v` 时，Rust 模式 tag 走 `<package-name>@<version>`（如 `my-crate@0.4.2`），契合 crates.io 惯例；若用 `--tag-prefix` 改成非 `v` 的值，则所有包统一为 `{前缀}{version}`（见[参考手册·tag 命名](/projects/rbump/reference/01-cli-and-config.html)）。

### 4. Monorepo（配置驱动）

根目录先写 `.rbump.config.toml`：

```toml
[packagePaths]
default = "package.json"
cli = "packages/cli/package.json"
core = "packages/core/package.json"

[git]
tagPrefix = "v"
push = false            # 本地提交，CI 里再推
changelog = true

[publish]
command = "pnpm publish --access public --no-git-checks"
```

然后：

```bash
rbump cli patch      # 只更新 cli 这个包
rbump all minor      # 批量把所有包升 minor，按声明顺序
rbump all            # 逐包交互式选择各自的升级类型
rbump --show-config  # 查看当前合并后的配置，确认加载正确
```

`all` 的两种路径值得区分：显式给了类型（`rbump all patch`）时一次性解析全部包、统一提交、单一 tag 流程；不带类型（`rbump all`）时 TTY 下逐包弹交互菜单选类型，逐包更新后统一提交、为每包独立打 tag。非交互环境（CI / 脚本）必须显式给类型。

### 5. 混合仓库（Node + Rust 同仓，0.1.7）

0.1.7 起生态按**每个包的清单文件文件名**判定，同一仓库可同时管理两类包，无需设置全局模式：

```toml
[packagePaths]
web = "apps/web/package.json"      # 文件名 package.json -> Node
api = "services/api/Cargo.toml"    # 文件名 Cargo.toml  -> Rust
core = "packages/core/package.json"
```

```bash
rbump all patch          # 三个包一起升 patch，各自按生态写回、按规则打 tag
rbump --show-config      # 发布命令按每个包的实际类型分别显示
```

判定规则：`file_name == "Cargo.toml"` → Rust；`file_name == "package.json"` → Node；文件名不匹配时回退到路径子串包含 `Cargo.toml` 判 Rust，其余兜底 Node。所以混合包**不用加 `-r`**；`-r` 用于独立的 Rust 单包模式，该模式同样读取目标目录的 `defaults` / `git` / `publish` 配置（`packagePaths` 由根 `Cargo.toml` 覆盖为单包），并支持 `--show-config`。

### 6. 路径模式

不想写配置、临时更新某个子项目时：

```bash
rbump ./packages/my-pkg patch     # 更新该目录的 package.json
rbump ./backend -r minor          # 更新该目录的 Cargo.toml（-r 表 Rust，等价 Rust 模式）
```

路径模式会加载目标目录配置里的 `defaults / git / publish`，但 `packagePaths` 由路径参数覆盖为单包；此时 `--show-config` 同样生效。

### 7. 交互模式

不传类型参数时，rbump 以交互菜单选择升级类型（仅 TTY 环境；CI / 脚本等非交互环境须显式传类型）：

```bash
rbump       # 交互选 default 包的类型
rbump all   # 逐包交互
```

### 8. dry-run 预览（首次 / CI 强烈建议）

```bash
rbump all minor --dry-run     # 只打印将做什么，不落盘、不提交、不推送
rbump -r patch -d             # Rust 模式预览
```

预览用表格列出每个包的旧版本、新版本、tag 名、是否生成 CHANGELOG，以及 commit / push / publish 开关。要点：dry-run 遇脏工作区仅警告、不阻断（因为不写入）；tag 冲突检测在 dry-run 下跳过（因为不落盘）。

### 9. 指定精确版本 / 顺带发布

```bash
rbump --custom 1.5.0            # 写死指定版本（等同 as-is）
rbump cli patch --publish       # 更新后执行 [publish].command
rbump -r patch -P               # Rust 模式：更新后 cargo publish
```

`--custom` 等价于把类型设为 `as-is` 并写死版本号；发布命令在**任何文件写入之前**做白名单校验，非法命令整体失败。

### 九种升级类型

预发布标识符统一为 `beta`（如 `1.3.0-beta.0`）。下表以当前 `1.2.3` 为例；预发布版递增时遵循 npm semver 的「毕业」规则，完整边界见[参考手册·版本类型](/projects/rbump/reference/01-cli-and-config.html)。`conventional` 从 0.1.12 起不再固定按 patch 递增，而是按 commit 真推断级别，预览菜单与正式计算共用同一结果。

| 类型 | 规则 | 结果 |
| --- | --- | --- |
| `major` | 主版本 +1，低位清零，去预发布 | `2.0.0` |
| `minor` | 次版本 +1，patch 清零，去预发布 | `1.3.0` |
| `patch` | patch +1，去预发布 | `1.2.4` |
| `next` | 等同 patch 递增 | `1.2.4` |
| `pre-patch` | 已是预发布则预发布号 +1；否则 patch +1 加 `-beta.0` | `1.2.4-beta.0`；`1.2.3-beta.0` → `1.2.3-beta.1` |
| `pre-minor` | 预发布且 minor 未变则 +1；否则 minor +1 加 `-beta.0` | `1.3.0-beta.0`；`1.3.0-beta.0` → `1.3.0-beta.1` |
| `pre-major` | 预发布且 major 未变则 +1；否则 major +1 加 `-beta.0` | `2.0.0-beta.0` |
| `as-is` | 保持当前版本（配合 `--custom` 写死） | 不变 / `--custom 2.0.0` |
| `conventional` | 读自上次 tag 以来的 commit subject 真推断级别：`feat!`/`BREAKING` → major，`feat` → minor，`fix`/`perf` → patch，无可发布 commit 回退 patch；并生成分组 CHANGELOG | `1.2.3`：`feat` → `1.3.0`；仅 `fix` → `1.2.4` |

版本号解析较宽松：允许前导 `v`（`v1.2.3`）与 `=`（`=1.2.3`）、允许缺省 patch 位（`1.2` 视为 `1.2.0`）；超出 `u64` 范围的数字会优雅报错，不会 panic。

### 10. 切换输出语言（0.1.13）

rbump 支持中英双语，语言在 CLI 入口按「配置 `language` > `--lang` > `RBUMP_LANG` > 系统 locale > 默认英文」决策，help、预览表格、错误提示与 CHANGELOG 分组标题都跟随：

```bash
rbump --lang zh --help       # 中文帮助
rbump -l en patch            # 英文输出（-l 是 -L 的小写别名）
RBUMP_LANG=en rbump patch    # 环境变量临时切换
rbump -l en --show-config    # 配置表「输出语言」行显示 en
```

在 `.rbump.config.toml` 顶层写 `language = "zh"` 可固定语言（优先级最高，连 `--help` 都跟随）；中文系统被 Git Bash 伪造成英文 locale 时，程序用 `sys-locale` 读系统首选语言兜底。完整优先级、取值规则与排障见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。

### 验证

```bash
rbump patch --dry-run   # 确认预览：旧/新版本、tag、CHANGELOG、开关都符合预期
git log -1              # 正式发版后核对 commit 信息模板是否正确
git tag --list          # 核对 tag 名（v1.2.4 或 my-crate@0.4.2）
head -30 CHANGELOG.md   # 核对 CHANGELOG 分组与 commit 链接
rbump --show-config     # 核对实际加载的配置与合并值
```

## 配置

rbump 只读取 `.rbump.config.toml` / `.rbump.config.yaml` / `.rbump.config.yml`（按 `RBUMP_CONFIG` → toml → yaml → yml 顺序取第一个），都找不到时用默认配置（仅操作 `package.json` 的 default 包）。完整字段与默认值见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。

| 项 | 默认 | 说明 |
| --- | --- | --- |
| 配置文件 | 无 → 内置默认 | 仅 TOML / YAML，字段 camelCase |
| 输出语言 | 自动检测（非中文即英文） | 顶层 `language`，或 `--lang`/`-L`/`-l`、`RBUMP_LANG` |
| 升级类型 | `patch`（可通过 `[defaults].releaseType` 改） | 不传类型时的默认值 |
| tag 前缀 | `v` | 可用 `--tag-prefix` 覆盖；非 `v` 时所有包统一 `{前缀}{version}` |
| git 行为 | autoCommit / push / tag / changelog 均 true | 用 `--no-push` 等逐项关闭 |
| 目录顺序 | 配置声明顺序 | `IndexMap` 保留，`all` 按序处理 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 提示未提交更改并中止 | 工作区是否脏、是否需 `-u` | 默认要求干净；先提交，或加 `-u/--allow-uncommitted`（确认安全时）；dry-run 只警告 |
| 配置没生效 | 文件名、当前目录、`--show-config` | 名字须严格 `.rbump.config.*`，且在项目根目录运行；用 `--show-config` 核对 |
| 找不到 package.json / Cargo.toml | 是否加 `-r`、路径是否正确 | Rust 单包模式忘加 `-r` 或路径模式指错目录；混合仓库靠文件名判生态、不用 `-r` |
| 交互菜单没出现 | 是否非 TTY 环境 | CI / 脚本须显式传类型，交互仅 TTY 可用 |
| tag 名不符合预期 | 是否 Rust 模式 / 是否改了前缀 | 前缀 `v` 时 Rust 为 `<包名>@<版本>`；改成非 `v` 则所有包统一 `{前缀}{version}` |
| 批量中途报冲突 | 是否目标 tag 已存在 | 写入前统一校验所有包的 tag，冲突则整体中止，不会留下半改状态 |
| 批量部分包失败 | 是否为交互批量、是否有包报错 | 0.1.12 起有包失败即返回非零退出码（成功包仍统一提交），CI 可据此判定失败 |
| 输出语言不对 | 配置 `language` / `--lang` / 系统 locale | 按五级优先级排查，详见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html) |

更多症状见[故障排查](/projects/rbump/dev/02-troubleshooting.html)。
