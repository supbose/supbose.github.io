---
layout: DocLayout
sidebar: false
title: '命令与配置参考'
tagline: 'CLI 全参数、配置四段全字段表、版本类型毕业规则、tag 命名、CHANGELOG 与安全'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本篇是 rbump 的精确查阅手册：命令形态与全部选项、配置文件的查找规则与字段全表、双生态处理与混合判定、版本类型规则与预发布毕业边界、tag 命名、CHANGELOG 行为与安全边界。事实口径——CLI 取 `src/cli/args.rs` 与 `src/cli/args.rs` 的 `HELP_FOOTER`，配置结构默认值取 `src/types.rs`，校验取 `src/config/schema.rs`，版本递增边界取 `src/utils/semver.rs` 的测试，生态与 tag 规则取 `src/core/provider.rs`，安全取 `src/utils/security.rs`。用法示例见[快速上手](/projects/rbump/guide/01-getting-started.html)。

## 命令形态

```text
rbump [PACKAGE|PATH] [TYPE] [选项]
```

**位置参数：**

| 参数 | 说明 |
| --- | --- |
| `PACKAGE` | 配置里声明的包名（如 `cli`）、`all`、或项目目录路径（如 `./packages/x`） |
| `TYPE` | 版本升级类型（见下方九种）；也可作为唯一位置参数，如 `rbump patch` 操作 default 包 |

`main.rs` 的智能解析：当 `TYPE` 为空且唯一位置参数不是 path-like（不以 `./`、`../`、`/` 开头）且能解析为合法 `ReleaseType` 时，把它当作类型、清空包名——所以 `rbump patch` 不会被当成名为 `patch` 的包。

**选项全表（取自 `src/cli/args.rs`）：**

| 选项 | 短参 | 说明 |
| --- | --- | --- |
| `--dry-run` | `-d` | 预览模式，不落盘、不提交、不推送 |
| `--verbose` | `-v` | 详细（debug）输出 |
| `--no-commit` | `-n` | 禁用自动 git 提交 |
| `--no-push` | `-p` | 禁用自动推送 |
| `--no-tag` | — | 不打 tag |
| `--tag-prefix <PREFIX>` | — | 覆盖 tag 前缀（默认 `v`） |
| `--no-changelog` | — | 不生成 / 更新 CHANGELOG |
| `--custom <VERSION>` | — | 指定精确版本号（等同 `as-is`） |
| `--allow-uncommitted` | `-u` | 容忍脏工作区继续操作 |
| `--publish` | `-P` | 更新后执行发布命令（见 `[publish].command`） |
| `--show-config` | `-c` | 打印当前合并后的配置并退出 |
| `--rust` | `-r` | Rust 项目模式，操作 `Cargo.toml` |
| `--lang <LANG>` | `-L` / `-l` | 输出语言 `zh` / `en`（`-l` 为 0.1.13 新增的小写别名，与 `-L` 并存） |
| `--version` | `-V` | 显示版本号 |
| `--help` | `-h` | 显示帮助 |

CLI 的每个布尔开关通过 `Cli::effective_*()` 与配置默认值合并：`--no-commit/-n` 对应 `!effective_auto_commit`，`--no-push/-p`、`--no-tag`、`--no-changelog` 同理；`--tag-prefix` 优先于配置的 `tagPrefix`。

语言相关参数在解析前由 `pre_scan_lang()` 预扫描原始 argv（`--lang=<v>` / `--lang <v>` / `-L <v>` / `-l <v>`），与 `peek_language()` 预读的配置语言一起交给 `detect()`，使 `--help` 也跟随最终语言；`localized_command()` 再按当前语言重写 about / after_help 与每个参数的 help。语言五级链与取值见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。

## 配置文件

### 查找规则

按以下顺序，找到第一个即停止：

1. 环境变量 `RBUMP_CONFIG` 指向的文件（相对路径基于当前目录，也支持绝对路径）；
2. 当前工作目录的 `.rbump.config.toml`；
3. 当前工作目录的 `.rbump.config.yaml`；
4. 当前工作目录的 `.rbump.config.yml`；
5. 都找不到 → 内置默认配置（`Config::base()`：`package_paths = {default: "package.json"}`，其余按下表默认值）。

**明确不支持** `package.json`、`.rbump.config.ts / .js / .json` 等 JS 生态格式作为 rbump 自身配置——这是与原 TS 版的关键差异。注意配置里写的 `package.json` / `Cargo.toml` 是**被操作对象**，不是 rbump 的配置格式。

配置校验（`src/config/schema.rs`）只检查三条：非空 `git.commitMessage`、非空 `git.tagPrefix`、非空 `packagePaths`（路径模式下 `require_packages=false`，允许配置只写 defaults/git/publish）。任一不满足即报「配置错误」并列出原因。

### 字段全表

配置分一个顶层字段 `language` 与四段，段内字段均为 camelCase（`#[serde(rename_all = "camelCase", default)]`）。

**顶层 `language`（0.1.13）** —— 输出语言：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `language` | string | 未设置 → 自动检测 | `zh` / `en`（大小写不敏感，接受 `zh-CN` / `en_US` 等）；优先级最高，覆盖 `--lang`、`RBUMP_LANG` 与系统信号，连 `--help` 都跟随；非法值忽略并回落 |

**[packagePaths]** —— 声明要管理的包：

| 键 | 含义 | 默认 |
| --- | --- | --- |
| `<包名>` | 包名 → 相对项目根目录的清单文件路径 | `default = "package.json"` |

键名 `default` 有特殊含义：代表根目录主包，CHANGELOG 生成与默认 tag 逻辑以它为基准。`IndexMap` 保留声明顺序，`all` 按此顺序处理。值可以是 `package.json` 或 `Cargo.toml` 路径；0.1.7 起两类可混写，逐包按文件名判生态。

**[git]** —— 版本发布时的 git 行为（字段默认值来自 `GitConfig`）：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `autoCommit` | bool | `true` | 更新后自动 `git commit` |
| `push` | bool | `true` | commit 后自动 `git push` |
| `tag` | bool | `true` | 是否打 tag |
| `tagPrefix` | string | `"v"` | tag 前缀；非 `v` 时所有包统一 `{前缀}{version}` |
| `changelog` | bool | `true` | 是否生成 / 更新 `CHANGELOG.md` |
| `commitMessage` | string | `"chore: bump version to {{newVersion}}"` | 提交信息模板，`{{newVersion}}` 被替换 |
| `commitPath` | string | 空（自动推断） | 生成 commit 链接时拼到仓库 URL 后的路径 |

`commitMessage` 的实际行为（`build_commit_message`）：若配置了非默认模板，则用首个包的新版本替换 `{{newVersion}}`；若保持默认模板且是 `all` 批量，则生成 `chore: bump version for all packages` 加各包 `name@version` 列表；单包则生成 `chore: bump version for <包名> to v<版本>`。

**[publish]** —— 发布命令：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `command` | string | Node: `pnpm publish --access public --no-git-checks`；Rust: `cargo publish` | 加 `-P/--publish` 时执行，按每个包的实际生态选择默认值 |

显式配置的 `command` 为所有包共用；未配置时 `--show-config` 会按每个包路径的实际生态分别显示对应默认命令。

**[defaults]** —— 把常用选项写死进配置（字段默认值来自 `DefaultsConfig`）：

| 字段 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `releaseType` | string | `patch` | 不传类型时的默认升级类型 |
| `dryRun` | bool | `false` | 默认开启预览（CLI 未显式传 `-d` 时生效） |
| `verbose` | bool | `false` | 默认详细输出 |
| `allowUncommitted` | bool | `false` | 默认容忍脏工作区 |
| `publish` | bool | `false` | 默认发布 |

`--show-config` 打印合并后的实际配置：配置文件路径、输出语言（显式值或「自动检测」）、每个包路径、各字段终值、按包显示的发布命令。配置模式、Node 路径模式与 Rust 模式均生效；0.1.12 起 Rust 模式也读取目标目录的 `defaults` / `git` / `publish`，并在脏工作区检查前打印后退出。

## 版本类型与毕业规则

九种类型（`ReleaseType`，`serde(rename_all = "kebab-case")`）：`major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional`。解析宽松：容忍前导 `v` / `=`，缺 patch 位补 0，超范围数字报错不 panic。

### conventional 真推断（0.1.12）

`conventional` 不再固定按 patch 递增：`VersionManager::conventional_version()` 取 `get_commits_since_last_tag()` 的 commit subject，交给 `infer_release_type()` 推断级别，再走对应的 inc 函数。推断规则取最高级：

| commit subject | 推断级别 | 当前 `1.2.3` 的结果 |
| --- | --- | --- |
| `feat!: ...`、`fix(scope)!: ...`、`BREAKING CHANGE: ...` | major | `2.0.0` |
| `feat(cli): ...` | minor | `1.3.0` |
| `fix: ...` / `perf: ...` | patch | `1.2.4` |
| 混合 `fix` + `feat` + `chore` | 取最高 → minor | `1.3.0` |
| 仅 `docs` / `chore` / 无 commit | 无命中 → 回退 patch | `1.2.4` |

破坏性变更只认 subject 里的 `!:` 或 `BREAKING` 开头（subject-only，不读 body footer）。预览菜单 `preview_of()` 与正式计算共用 `conventional_version()`，避免「菜单显示一个版本、实际算出另一个」；`interactive.rs` 的测试逐项核对菜单值与计算值一致。

### 正式版递增

| 类型 | 实现函数 | 规则（当前 `1.2.3`） |
| --- | --- | --- |
| `major` | `inc_major` | `2.0.0`（低位清零、清预发布与 build） |
| `minor` | `inc_minor` | `1.3.0`（patch 清零） |
| `patch` / `next` | `inc_patch` | `1.2.4` |
| `as-is` | 原样 | `1.2.3` |
| `conventional` | `conventional_version()` → `infer_release_type` | 按 commit 真推断：有 `feat` → minor、有 `fix`/`perf` → patch、有 `feat!`/`BREAKING` → major、无可发布 commit → patch；并生成分组 CHANGELOG |

### 预发布「毕业」行为（对齐 npm semver）

当前版本已是预发布时，release 递增**先毕业到同版本号正式版，而不是盲目进位**；是否进位取决于低位是否为 0（取自 `src/utils/semver.rs` 测试）：

| 当前版本 | `patch` | `minor` | `major` |
| --- | --- | --- | --- |
| `1.0.0-beta.1` | `1.0.0` | `1.0.0` | `1.0.0` |
| `1.2.0-beta.1` | `1.2.0` | `1.2.0` | `2.0.0` |
| `1.2.3-beta.1` | `1.2.3` | `1.3.0` | `2.0.0` |
| `2.3.4-rc.0` | `2.3.4` | `2.4.0` | `3.0.0` |
| `0.0.22-beta.0` | `0.0.22` | `0.1.0` | `1.0.0` |

规则细节：`inc_patch` 对预发布一律去标识到同 patch；`inc_minor` 仅当 `patch==0` 时毕业到同 minor，否则 minor+1；`inc_major` 仅当 `minor==0 && patch==0` 时毕业到同 major，否则 major+1。`v` 前缀与 `beta1`（无点分隔）都正确处理，构建元数据（build）一并清除。

### 预发布递增

| 当前版本 | `pre-patch` | `pre-minor` | `pre-major` |
| --- | --- | --- | --- |
| `1.2.3` | `1.2.4-beta.0` | `1.3.0-beta.0` | `2.0.0-beta.0` |
| `1.2.3-beta.0` | `1.2.3-beta.1` | `1.3.0-beta.0` | `2.0.0-beta.0` |
| `1.0.0-rc.0` | `1.0.0-beta.0` | `1.1.0-beta.0` | `2.0.0-beta.0` |
| `1.0.0-beta.2.3` | `1.0.0-beta.2.4` | — | — |

`inc_prerelease` 从后往前找第一个数字标识 +1；若首段标识不等于 `beta` 或第二段非数字，则重置为 `beta.0`（如 `1.0.0-beta.x` → `beta.0`）。

## 双生态与混合判定

`VersionProvider` trait 四方法：`project_type`、`get_package_info`、`update_version`、`default_tag_format`（`src/core/provider.rs`）。

| 维度 | Node 项目 | Rust 项目 |
| --- | --- | --- |
| 清单文件 | `package.json` | `Cargo.toml` |
| 写回方式 | `serde_json::to_string_pretty`（2 空格，无末尾换行） | `toml_edit::DocumentMut`（保留注释 / 空行 / 格式，只改 `[package] version`） |
| 启用方式 | 默认 | 独立单包模式加 `-r/--rust`；混合仓库靠文件名判定、不用 `-r` |
| 读版本失败 | `package.json` 解析失败 / 无 version 用 `0.0.0` | `Cargo.toml` 无 `[package] version` 时 Rust 单包模式报「未找到 version 字段」 |
| 默认发布命令 | `pnpm publish --access public --no-git-checks` | `cargo publish` |

**混合判定**（`project_type_for_path`）：按 `Path::file_name()`——`Cargo.toml` → Rust、`package.json` → Node；文件名不匹配时，路径包含 `Cargo.toml` → Rust，其余兜底 Node。`provider_for_path()` 据此为每包构造对应 provider，因此同一 `[packagePaths]` 可混写两类清单。

## tag 命名规则（统一函数）

`tag_name_for(project_type, pkg_name, version, is_default_package, tag_prefix)`（`src/core/provider.rs`）是唯一真源，被**冲突检测、dry-run 预览、实际打 tag**三处共用：

| 场景 | tag 格式 | 示例 |
| --- | --- | --- |
| Node 主包（`default`），前缀 `v` | `v{version}` | `v1.2.4` |
| Node 子包，前缀 `v` | `{包名}@{version}` | `cli@1.2.4` |
| Rust 包（含主包），前缀 `v` | `{包名}@{version}` | `my-crate@0.4.2` |
| 自定义前缀（非 `v`） | `{前缀}{version}`（所有包统一） | `rel1.2.4`、`rel-1.2.4` |

关键：**只要前缀不是 `v`，所有包（含 Node 主包与 Rust 包）都用 `{前缀}{version}`，不再区分主包 / 子包 / 生态**。前缀等于 `v` 时才走各 provider 的默认规则。`--tag-prefix` 与 `[git].tagPrefix` 都影响此值。打 tag 前用 `git rev-parse --verify <tag>` 检测冲突；0.1.7 的批量流程在第一遍就校验所有包，任一冲突在任何写入前中止。

默认包判定（`is_default_package`）要求：键名为 `default`，或 Node 清单位于仓库根且非单包路径模式，或 Cargo.toml 位于仓库根（0.1.12 修正：workspace 子包 `crates/*/Cargo.toml` 不再误判为默认包，避免错误触发生成 CHANGELOG）——决定谁生成 CHANGELOG、谁走主包提交流程。

## CHANGELOG 生成

- `conventional` 类型解析自上次 tag 以来的 conventional commits（无 tag 取最近 50 条），按 emoji 分组追加到 `CHANGELOG.md`；其版本级别同时由这些 commit 真推断（见上文）。
- 格式检测：`## [x.y.z]` → keepachangelog；`# Changelog` 或 `## x.y` → conventional；否则 unknown（新建写 `# Changelog` 头）。标题分别为 `## [ver] - YYYY-MM-DD` 与 `## {name} v{ver} (date)`。
- emoji / 分组顺序（`TYPE_ORDER`）：feat🚀(新增功能)、fix🩹(修复 Bug)、perf🔥(性能优化)、refactor♻️(代码重构)、docs📝(文档更新)、style💄(代码格式)、chore🔧(工具变更)、build📦(构建系统)、ci👷(CI/CD)、test✅(测试用例)、revert⏪(回退变更)、breaking💥(破坏性变更)。
- commit scope 为空时按改动文件首级目录推断：`src`/`lib`→core、`dist`→build、`docs`→docs、`test`/`tests`/`__tests__`→tests、`examples`→examples、`.github`→ci、`scripts`→scripts，其余用目录名。行格式：`- [short7](url) 中文类型(scope): 去类型消息 (文件列表)`。
- commit 链接 host 自动推断：github `/commit/`、gitlab `/-/commit/`、bitbucket `/commits/`、gitee 与 coding `/commit/`、其余 `/-/commit/`；`commitPath` 可覆盖。
- commit 类型短标签与分组标题本地化（`get_type_chinese()` / `get_type_title()`）：随当前语言输出「新增功能 / Features」等；emoji 与 `TYPE_ORDER` 固定不变，已写入的历史内容不回改。
- 顶部空行修复（0.1.7，`67272e3`）：插入前去掉 entry 前导换行、清理插入点连续空行，多次更新不会在文件顶部累积空行。
- 插入位置修复（0.1.12 P2-1，`170856e`）：新条目优先插在第一个二级版本标题（`^## \[ver\]`）之前；没有版本条目但有主标题时插到主标题首行之后，保留 `# Changelog` 在文件开头，避免把主标题顶到后面。

## 发布与安全边界

- **发布命令白名单**（`validate_command`）：命令须以 `pnpm publish` / `npm publish` / `cargo publish` / `yarn publish` / `bun publish` 之一开头，且不含 `;`、`|`、反引号、`$`、`\n`、`&&` 注入字符；0.1.12 增加词边界（P3，`4a280d0`）：前缀后必须是字符串结束或空白，`cargo publishx` / `npm publishfoo` / `pnpm publish--access` 均被拒。校验在**任何文件写入之前**执行，非法命令直接整体失败。
- **路径越界校验**（`validate_path`）：包清单路径解析后必须以项目根目录为前缀，防止配置被篡改后写坏系统文件。
- **脏工作区**：默认要求干净；`--allow-uncommitted/-u` 显式豁免；dry-run 仅警告不阻断；非 TTY 环境且未豁免时直接中止（退出码 1）。
- **git 失败可见化**：`git add/commit/tag/push` 检查退出码；`nothing to commit` 视为成功；`git add -A` 保证新增 CHANGELOG 进提交；0.1.12 起非默认包的 commit 失败写入 `result.error` 并返回非零退出码，不再继续打 tag / push（`953e3ae`）。
- **批量失败退出码**：交互批量逐包更新时统计失败数，任一包失败即返回退出码 1（`batch_exit_code`），CI 可据此判定失败；成功的包仍统一提交。
- **颜色控制**：`NO_COLOR` 存在或 `CLICOLOR=0` 时显式关闭 console 着色（Windows 下 console 不自动检查这两个变量）。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 配置字段没生效 | 是否写成 snake_case | 配置字段须 camelCase（`tagPrefix`、`autoCommit`），CLI 才是 kebab-case |
| tag 名不是 `v` 开头 | 是否 Rust 模式 / 是否改了前缀 | 前缀 `v` 时 Rust 为 `<包名>@<版本>`；改成非 `v` 则所有包统一 `{前缀}{version}` |
| 预发布升级结果和预期不同 | 当前是否为预发布、低位是否为 0 | release 递增遵循 npm 毕业规则，见上方边界表 |
| `--custom` 与类型同时传 | 是否混用 | `--custom` 等同 `as-is`，优先级最高，单独使用写死版本 |
| 发布命令被拒 | 是否含注入字符 / 非白名单前缀 | 命令须以五种 publish 之一开头且无 `;`、`|`、`` ` ``、`$`、`&&` |
| `--show-config` 没反应 | 运行目录与配置位置 | 配置模式、Node 路径模式与 Rust 模式均生效；确认运行目录含 `.rbump.config.*`，且命令在脏检查前返回 |
| 输出语言不符合预期 | 配置 `language` / `--lang` / 系统 locale | 按五级优先级排查，见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html) |
