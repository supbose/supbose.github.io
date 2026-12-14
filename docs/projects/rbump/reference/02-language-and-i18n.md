---
layout: DocLayout
sidebar: false
title: '语言与国际化'
tagline: '中英双语完整规则：优先级链、--lang/-L/-l、配置 language、系统 locale 检测与本地化范围'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / clap 4 / sys-locale 0.3'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本篇是 rbump 语言 / 国际化（i18n）子系统的精确参考，覆盖 0.1.13 起引入的中英双语输出：语言如何决策（配置 → CLI → 环境变量 → 系统信号）、`--lang` / `-L` / `-l` 三种开关形式、配置文件顶层 `language` 字段、自动检测的各类 locale 信号、哪些输出被本地化、以及库调用与 CLI 调用的行为差异。

事实口径全部取自源码：`src/i18n/mod.rs`（语言决策链、全局状态、`tr!` 宏）、`src/i18n/messages.rs`（中英消息表）、`src/cli/args.rs`（`localized_command()` / `pre_scan_lang()` / `parse_cli()`）、`src/config/mod.rs`（`peek_language()`）、`src/main.rs`（`apply_config_language()` / `show_config()`）、`src/types.rs`（`Config.language`）、`src/core/changelog.rs`（本地化的分组标题与短标签）与 `Cargo.toml`（`sys-locale = "0.3"`）。命令用法见[快速上手](/projects/rbump/guide/01-getting-started.html)，全参数见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。

## 核心特性

- **双语消息表，单一数据源** — 所有面向用户的文案集中在 `src/i18n/messages.rs`，由 `define_messages!` 宏让中文 `ZH` 与英文 `EN` 并排定义，避免两份文案不同步；带参数的文案用命名占位符 `{name}`，运行时由 `tr!(模板, "key" => 值)` 替换。
- **五级优先级链** — 配置文件 `language` > `--lang`（`-L`/`-l`）> `RBUMP_LANG` 环境变量 > 系统 locale 信号 > 默认英文；配置优先级最高，连 `--help` 都跟随。
- **「非中文即英文」判定** — 自动检测阶段只要任一信号含 `zh` 即中文，否则英文；`C` / `POSIX` / 空值视为未指定并跳过。
- **三平台系统级语言信号** — Windows 用 `GetUserPreferredUILanguages`，macOS 用 `CFLocaleCopyPreferredLanguages`（均由 `sys-locale` 提供），Linux 额外读取 `/etc/locale.conf`，专门解决 shell 的 `LANG`/`LC_ALL` 被 Git Bash 伪造成 `en_US` 导致中文用户误判为英文的问题。
- **`--help` 跟随语言** — clap derive 的 doc comment 是静态中文，无法满足运行时切换；`localized_command()` 在解析前按当前语言重写 `about` / `long_about` / `after_help` 及每个参数的 help。
- **库层默认中文、CLI 统一决策** — 库里 `lang()` 在未显式初始化时恒返回中文、不读环境变量，保持直接调用 `VersionManager` 等的上游向后兼容；语言决策只在 CLI 入口 `parse_cli()` / `apply_config_language()` 汇合后注入全局 `AtomicU8` 状态。
- **本地化覆盖广** — help / about / 示例、dry-run 预览表格、配置表格、警告与错误、友好错误建议、spinner 文案、CHANGELOG 的 commit 类型短标签与分组标题都随语言切换。
- **业务内容不受影响** — `--lang` 只改输出文案，不改版本号、tag、commit message；已写入 CHANGELOG 的历史内容不会被回改。

## 语言优先级链

`detect_with()`（`src/i18n/mod.rs`）从高到低依次判断，命中即返回：

| 优先级 | 来源 | 取值形式 | 说明 |
| --- | --- | --- | --- |
| 1 | 配置文件顶层 `language` | `zh` / `en`（见下方取值表） | 最高，覆盖 CLI、环境变量与系统信号；`peek_language()` 在渲染 help 前预读，使 `--help` 也跟随 |
| 2 | CLI 参数 `--lang` | `--lang en`、`--lang=en`、`-L zh`、`-l zh` | `pre_scan_lang()` 在解析前预扫描原始 argv，故 `--help` 同样跟随 |
| 3 | 环境变量 `RBUMP_LANG` | `RBUMP_LANG=zh` | 适合临时切换、不改动配置文件 |
| 4 | 系统信号 | POSIX locale 变量 + 系统区域语言 + Linux `/etc/locale.conf` | 任一含 `zh` 即中文；三类来源见下表 |
| 5 | 默认 | 无以上信号 | 英文（`Lang::En`） |

`Lang::parse()` 的取值大小写不敏感，接受：

| 输入 | 解析结果 |
| --- | --- |
| `zh`、`zh-CN`、`zh_CN`、`ZH_cn` | 中文（`Lang::Zh`） |
| `en`、`en-US`、`en_US` | 英文（`Lang::En`） |
| `fr-FR`、空白串、其他 | 无法识别 → 忽略，回落到下一级 |

## 自动检测的 locale 信号

优先级链第 4 级内部再分三类信号，全部算「中文信号」：

| 信号 | 来源 | 命中规则 | 平台 |
| --- | --- | --- | --- |
| POSIX locale 变量 | `LC_ALL` / `LC_MESSAGES` / `LANG` 环境变量 | 值小写后非空、不等于 `c` / `posix`、不以 `c.` 开头，且包含 `zh` | 全平台 |
| 系统区域语言 | `sys_locale::get_locales()`（`GetUserPreferredUILanguages` / `CFLocaleCopyPreferredLanguages`） | 任一 locale 小写后包含 `zh` | Windows / macOS / Linux |
| 系统级 locale 配置 | `/etc/locale.conf` 的 `LANG` / `LC_ALL` / `LC_MESSAGES` / `LANGUAGE` | 去掉成对引号，`LANGUAGE` 按冒号拆分多值，任一包含 `zh` | 仅 Linux |

补充规则：

- POSIX 变量按顺序检查，遇到 `C.UTF-8` 这类被跳过的信号不会阻断后续变量——例如 `LC_ALL=C.UTF-8`、`LANG=zh_CN.UTF-8` 仍能判定为中文。
- 系统区域列表里中文排在靠后位置也命中，如 `["en-US", "zh-CN"]` → 中文。
- `/etc/locale.conf` 的解析是纯函数 `parse_locale_conf()`，忽略注释与无关键（如 `LC_TIME`、`SOME_OTHER_KEY` 不参与判定），便于在所有平台测试；非 Linux 平台或文件不可读时返回空列表。
- 显式配置或 `--lang` 一旦给出，跳过整个自动检测阶段。

## 配置 `language` 字段

顶层 `language` 是 0.1.13 新增的配置字段，优先级最高（含 `--help`）：

```toml
language = "zh"   # 可选：zh 中文 / en 英文；注释掉即回落自动检测

[packagePaths]
default = "package.json"

[git]
tagPrefix = "v"
```

等价 YAML：

```yaml
language: en
packagePaths:
  default: package.json
git:
  tagPrefix: v
```

要点：

- 字段位于顶层，不属于 `[git]` / `[defaults]` / `[publish]` 任何一段；使用的是 camelCase 命名规则下的同名小写键 `language`。
- 非法值（如 `language = "fr"`）会被 `Lang::parse()` 忽略，`peek_language()` 返回 `None`，回落到 `--lang` / 环境变量 / 自动检测。
- 无任何配置文件时 `Config::base()` 的 `language` 为 `None`，`peek_language()` 安全返回 `None`，不影响 help 正常显示。
- 与 `RBUMP_CONFIG` 共用同一套文件查找规则（`RBUMP_CONFIG` > `.rbump.config.toml` > `.yaml` > `.yml`）；路径模式与 rust 模式加载目标目录配置后，`apply_config_language()` 会再次应用，确保切到子目录时配置语言同样生效。

## 本地化覆盖范围

当前语言通过 `i18n::t()` 返回 `&'static Messages`，被以下位置消费：

| 输出面 | 源码位置 | 示例（中文 / 英文） |
| --- | --- | --- |
| CLI about / long_about / after_help | `src/cli/args.rs` `localized_command()` | 「企业级版本管理工具」/「Enterprise version manager」 |
| 每个参数的 help | `localized_command()` 的 `mut_arg()` | 「试运行模式，只显示将要执行的操作」/「Dry-run: show actions without applying them」 |
| dry-run 预览表格 | `src/main.rs` `render_preview()` | 项目/值、包、当前版本、新版本 / Item/Value、Package、Current version |
| 当前配置表格 | `src/main.rs` `show_config()` | 「配置文件」「输出语言」「自动检测」/「Config file」「Output language」「auto-detect」 |
| 警告与错误 | `src/main.rs`、`core/`、`config/`、各模块 | 「存在未提交的 Git 更改」/「Uncommitted Git changes detected」 |
| 友好错误与解决建议 | `src/cli/errors.rs` `friendly()` | 「版本 X 已存在」+ `git tag -d` 建议 /「Version X already exists」+ hint |
| spinner 与进度 | `src/utils/logger.rs`、`src/main.rs` | 「批量更新中...」/「Updating packages...」 |
| CHANGELOG 类型短标签 | `core/changelog.rs` `get_type_chinese()` | 新增 / Added；修复 / Fixed；文档 / Docs |
| CHANGELOG 分组标题 | `core/changelog.rs` `get_type_title()` | 新增功能 / Features；修复 Bug / Bug Fixes；破坏性变更 / Breaking Changes |

说明：

- commit 链接的 host 推断、版本号、tag 名、commit message 模板不属于本地化范围。
- CHANGELOG 的 **emoji 与分组顺序** 固定（`TYPE_ORDER`），不随语言变化；只有标题文字本地化。
- 错误分类 `classify()` 同时识别中英文关键字（如「已存在」与 `already exists`），所以底层语言切换后友好错误映射不会失效；`extract_version()` 用 semver 数字扫描兼容两种语言的版本号提取。

## 使用场景

- **中文系统、英文 shell（Git Bash）**：POSIX 变量被伪造为 `en_US`，但系统首选语言是 `zh-CN` → 自动判定中文，无需手动指定。
- **无 locale 的 CI / 鸿蒙等环境**：在配置里写 `language = "en"` 固定英文，连 `--help` 都稳定输出英文。
- **临时切语言**：`RBUMP_LANG=zh rbump patch` 或在命令上加 `--lang en`，不改配置文件。
- **团队共享配置**：把 `language = "zh"` 提交到项目配置，成员无需各自设置环境变量。
- **库集成**：在自己的 Rust 程序里调用 `VersionManager`，默认中文且不读环境变量，行为确定、不破坏上游。
- **生成英文 CHANGELOG**：先 `language = "en"` 或 `--lang en`，再执行发版，新增条目的分组标题即为 `Features` / `Bug Fixes`。

## 快速上手

### 前置条件

rbump 二进制已安装（见[安装与验证](/projects/rbump/deploy/01-install-and-verify.html)），命令在项目根目录执行。

### 1. 按语言查看帮助

```bash
rbump --lang zh --help     # 中文 help（about、示例、每个参数说明）
rbump --lang=en --help     # 等价写法：--lang=en
rbump -l en --help         # 小写别名 -l
rbump -L zh --help         # 原始短参 -L
```

`-L` 是原短参，`-l` 是 0.1.13 新增的可见别名，二者通过 `visible_short_alias('l')` 指向同一参数、都会显示在 help 中。

### 2. 用环境变量临时切换

```bash
RBUMP_LANG=zh rbump patch  # 本次命令中文输出
RBUMP_LANG=en rbump --show-config
```

### 3. 用配置文件固定

```toml
language = "en"
```

```bash
rbump --help          # help 也跟随配置为英文
rbump --show-config   # 「输出语言 / Output language」行显示 en
```

### 4. 在配置里注释掉、回到自动检测

```toml
# language = "en"
```

```bash
LC_ALL=zh_CN.UTF-8 rbump patch   # 中文信号 → 中文
LC_ALL=en_US.UTF-8 rbump patch   # 非中文 → 英文
```

### 验证

```bash
rbump --lang zh --help | head -20        # 应见中文 about 与中文参数说明
rbump --lang en --help | head -20        # 应见英文 about 与英文参数说明
RBUMP_LANG=zh rbump --show-config         # 「输出语言」行应为 zh
rbump -l en --show-config                 # 「输出语言」行应为 en
```

`--show-config` 的基础表新增「输出语言」一行：配置显式指定时显示取值（如 `zh`），否则显示 `cfg_language_auto`（中文界面「自动检测」/ 英文界面 `auto-detect`）。

## 配置

| 项 | 默认值 | 取值 / 说明 | 出处 |
| --- | --- | --- | --- |
| 顶层 `language` | 未设置（自动检测） | `zh` / `en`，大小写不敏感，接受 `zh-CN` / `en_US` 等 | `Config.language`、`Lang::parse()` |
| CLI `--lang` / `-L` / `-l` | 未设置 | 需跟一个语言标识；`--lang=en` 形式也可 | `Cli.lang`、`pre_scan_lang()` |
| 环境变量 `RBUMP_LANG` | 未设置 | 同上 | `detect_with()` |
| POSIX locale 变量 | 未设置 | `LC_ALL` / `LC_MESSAGES` / `LANG`，跳过 `C` / `POSIX` / 空值 | `detect_with()` |
| 系统区域语言 | 系统设置 | `sys_locale::get_locales()` | `sys-locale` crate |
| Linux `/etc/locale.conf` | 文件可能不存在 | 读 `LANG` / `LC_ALL` / `LC_MESSAGES` / `LANGUAGE` | `linux_locale_conf_locales()` |
| 全局语言状态 | 未初始化＝库默认中文 | `AtomicU8`：0 未初始化、1 中文、2 英文 | `LANG`、`lang()`、`set_lang()` |

语言决策在 `parse_cli()` 里完成一次（`detect(config_lang, pre)`），加载完整配置后 `apply_config_language()` 再应用一次以覆盖路径 / rust 模式下目标目录的配置语言。

## 库与 CLI 行为差异

| 场景 | 语言行为 | 原因 |
| --- | --- | --- |
| CLI 运行 `rbump` | 按五级链决策，缺省英文 | `parse_cli()` 统一注入全局状态 |
| 作为库调用 `VersionManager` / `ChangelogManager` | 恒中文、不读环境变量 | `lang()` 在 `LANG=0` 时返回中文，保持上游向后兼容 |
| 库中显式调用 `set_lang()` | 后续消息按设定语言 | CLI 与库共用同一全局状态，注意进程内共享 |
| 测试 / 预览取消息表 | 用 `messages(Lang)` 不改变全局 | 便于测试双语文本差异 |

`tr!` 宏只做命名占位符替换，不依赖 `format!` 的编译期字面量要求，因此运行时模板（如「路径 \"{path}\" 不存在」）可正常替换；占位符集合在中英文消息表中必须一致，否则切换语言后会残留空占位符，`messages.rs` 的测试对此有断言。

## 注意事项

### 排障表

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 中文系统却输出英文 | 系统区域 vs shell locale 是否冲突 | 先 `rbump --show-config` 看「输出语言」；确认系统首选语言；用 `--lang zh` 或配置 `language = "zh"` 强制 |
| `--help` 语言没跟随 | 配置是否有 `language`、是否传了 `--lang` | `peek_language()` 预读配置、`pre_scan_lang()` 预扫描 argv 都影响 help；检查拼写与取值合法性 |
| 配置 `language` 不生效 | 是否写成别的键名 / 非法值 | 顶层键名就是 `language`；非法值被忽略并回落，合法值见取值表 |
| `-l` 报未知参数 | rbump 版本 | `-l` 是 0.1.13 新增别名，旧版只有 `-L`；升级或改用 `--lang` |
| CHANGELOG 标题语言不对 | 发版时当前语言 | 标题在生成时按 `i18n::t()` 写入；已写入的历史内容不回改，需新版本条目才会用新语言 |
| 库调用语言与 CLI 不一致 | 是否走了 CLI 入口 | 库层默认中文且不读环境变量；如需一致，显式 `i18n::set_lang()` |

<div class="faq">
  <div class="faq-item">
    <h4>`--lang` 会改版本号或 tag 吗？</h4>
    <p>不会。它只影响输出文案：help、预览表格、日志、错误、spinner 和 CHANGELOG 的类型标题。版本号计算、tag 命名、commit message 模板与链接推断都不随语言变化。</p>
  </div>
  <div class="faq-item">
    <h4>为什么中文 Windows 会被识别成英文，0.1.13 怎么解决？</h4>
    <p>Git Bash 常把 <code>LANG</code>/<code>LC_ALL</code> 伪造成 <code>en_US</code>，只看 POSIX 变量会误判。现在额外用 <code>sys-locale</code> 读系统首选语言（Windows 的 <code>GetUserPreferredUILanguages</code>、macOS 的 <code>CFLocaleCopyPreferredLanguages</code>），Linux 再读 <code>/etc/locale.conf</code>，任一含 <code>zh</code> 即中文。</p>
  </div>
  <div class="faq-item">
    <h4>配置了 language 后还能用 --lang 临时覆盖吗？</h4>
    <p>不能。配置文件 <code>language</code> 是最高优先级，会盖过 <code>--lang</code>、<code>RBUMP_LANG</code> 与系统信号。需要临时换语言时，注释掉该字段、改配置文件，或改用它指向不同配置的 <code>RBUMP_CONFIG</code>。</p>
  </div>
  <div class="faq-item">
    <h4>为什么纯 Rust 项目会多一个 sys-locale 依赖？</h4>
    <p>它用于读取系统级区域语言（Windows/macOS 系统首选语言），仍是纯 Rust crate，不引入 Node 或 C 运行时依赖。Linux 的 <code>/etc/locale.conf</code> 直接以标准库读文件解析，不额外依赖。</p>
  </div>
</div>

跨篇相关链接：[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)（全参数与配置字段）、[架构与安全](/projects/rbump/dev/01-architecture.html)（i18n 模块与设计决策）、[故障排查](/projects/rbump/dev/02-troubleshooting.html)（语言相关症状）。
