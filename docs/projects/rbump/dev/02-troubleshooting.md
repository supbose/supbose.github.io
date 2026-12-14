---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '链接器、命令找不到、清单文件、脏工作区、配置未生效、tag 不符等按症状处理'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust stable / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本文按症状汇总 rbump 的常见问题，每条给出先检查什么、怎么处理。问题主要来自四类：工具链 / PATH、目标项目状态、配置与字段名、版本与 tag 规则。首次使用建议先跑 `rbump --show-config` 与 `rbump patch --dry-run`，多数问题会在这两个只读诊断步暴露。全参数见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)，底层机制见[架构与安全](/projects/rbump/dev/01-architecture.html)。

## 核心特性

- 排障顺序遵循「环境 → 项目状态 → 配置 → tag 规则」：先确认命令能跑，再确认项目干净，再确认配置加载，最后确认版本 / tag 结果。
- `--show-config` 与 `--dry-run` 是最有用的两个诊断入口：前者看配置终值，后者看发版计划，都不落盘。

## 四类问题的收窄顺序

```text
【环境类】命令跑不起来
   ├─ rbump: command not found → cargo install --path . 或 ~/.cargo/bin 不在 PATH
   ├─ linker link.exe not found → 装 VS Build Tools「C++ 桌面开发」或换 stable-gnu
   ├─ --version 显示旧版本 → 装了多个 / 未 --force 更新
   └─ 交互菜单没出现 → stdin 非 TTY（CI/脚本）→ 显式传版本类型

【项目状态类】命令跑了但中止
   ├─ "检测到未提交的 Git 更改" → 工作区脏
   │    ├─ 确认可发布 → -u/--allow-uncommitted
   │    └─ CI 非 TTY 没 -u → 退出码 1（dry-run 只警告）
   ├─ "Cargo.toml 不存在" → Rust 单包模式漏了 -r 或路径不对
   ├─ "未找到 package.json" → 路径模式指向非 Node 目录
   └─ 路径越界安全错误 → packagePaths 含 ../ 越出根目录

【配置类】跑了但结果不对
   ├─ 配置没生效 → 文件名严格 .rbump.config.toml/.yaml/.yml + 项目根目录运行
   ├─ "配置错误: git.commitMessage / git.tagPrefix / packagePaths 不能为空" → 对应字段被写空
   ├─ YAML/TOML 字段没生效 → 必须 camelCase（autoCommit/tagPrefix/commitMessage）
   └─ 输出语言不对 → 配置 language / --lang / RBUMP_LANG / 系统 locale（见语言与国际化篇）

【版本与 tag 类】结果不符预期
   ├─ tag 名不对 → 前缀 v 时 Rust 为 <包名>@<版本>；非 v 则所有包统一 {前缀}{version}
   ├─ 预发布升级结果意外 → npm 毕业规则（低位为 0 才毕业）
   ├─ "版本 X 已存在（tag Y）" → tag 冲突，写入前已整体中止；删 tag 或换版本
   └─ CHANGELOG.md 没进提交 → 二进制 < 0.1.1（旧版 git add -u 漏未跟踪文件）
```

## 两个诊断入口的分工

| 入口 | 看什么 | 是否落盘 | 备注 |
| --- | --- | --- | --- |
| `rbump --show-config` | 合并后的配置**终值**（含环境/默认值覆盖结果、输出语言、按生态的发布命令） | 否 | 配置 / Node 路径 / Rust 三模式均支持（Rust 模式 0.1.12 起） |
| `rbump patch --dry-run` | 发版**计划**：旧/新版本、tag、CHANGELOG 计划、commit/push/publish 开关 | 否 | 不校验 tag 冲突（因不落盘） |

先 `--show-config` 确认配置对不对，再 `--dry-run` 确认计划对不对——两步都只读，是 CI 前的安全预检。dry-run 遇脏工作区只警告不阻断，正式运行则中止。

## 版本类型与 tag 的对应关系

| 场景 | 命令 | 产出 tag（前缀为默认 `v`） |
| --- | --- | --- |
| Node patch | `rbump patch` | `v1.2.3` |
| Node 子包 | `rbump cli patch` | `cli@1.2.3` |
| Rust 单包 | `rbump -r patch` | `<包名>@1.2.3` |
| 自定义前缀 | `rbump patch --tag-prefix rel-` | `rel-1.2.3` |
| 自定义前缀（Rust / 子包） | 混合仓库 `tagPrefix = "rel-"` | `rel-1.2.3`（所有包统一，不再 name@ver） |
| 预发布 | `rbump pre-patch` | `v1.2.3-beta.1`（按现有预发布递增） |

tag 格式由 `tag_name_for` 统一决定：前缀为 `v` 时走各 provider 默认规则，非 `v` 时所有包统一 `{前缀}{version}`。冲突检测、预览、打 tag 三处共用同一函数，不会出现「预览与实打不一致」。

## 注意事项

### 排障表

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 编译报 linker `link.exe` not found（Windows） | 是否装 MSVC 链接器 | 装 Visual Studio Build Tools 勾选「使用 C++ 的桌面开发」，或改用 GNU target（`stable-gnu`） |
| `rbump: command not found` | `~/.cargo/bin` 是否在 PATH | `cargo install --path .` 或确认 PATH；也可直接用绝对路径 |
| `--version` 显示旧版本 | 是否装了多个 rbump | crates.io 版 `cargo install rbump --force`；源码版重新安装 |
| 提示 Cargo.toml 不存在 / 未找到 package.json | Rust 模式是否加 `-r`、路径是否正确 | Rust 单包模式加 `-r`；路径模式指向含清单的目录；混合仓库靠文件名判生态、不用 `-r` |
| 提示检测到未提交的 Git 更改并中止 | 工作区是否脏 | 先 `git add -A && git commit`；确认安全时加 `-u/--allow-uncommitted`；CI 非 TTY 须显式处理 |
| 报「配置错误: xxx 不能为空」 | commitMessage / tagPrefix / packagePaths | 三项不能写空字符串；路径模式可省略 packagePaths，其余两项仍须非空 |
| 配置没生效 / 用了默认配置 | 文件名、当前目录 | 名字严格 `.rbump.config.toml/.yaml/.yml`；在项目根目录运行；`rbump --show-config` 核对 |
| YAML/TOML 字段 snake_case 没生效 | 字段名大小写 | 用 camelCase（`autoCommit`、`tagPrefix`、`commitMessage`） |
| CHANGELOG.md 没进提交 | 二进制版本是否 ≥ 0.1.1 | 旧版 `git add -u` 漏掉未跟踪文件，0.1.1 改为 `git add -A`；重新构建 |
| 路径越界安全错误 | `packagePaths` 路径 | 路径须为项目内相对路径，不得 `../` 越出根目录 |
| 交互菜单没出现 | 是否 TTY | CI / 脚本非 TTY 须显式传类型参数（如 `rbump all patch`） |
| tag 名不符合预期 | 是否 Rust 模式 / `tagPrefix` 值 | 前缀 `v` 时 Rust 为 `<包名>@<版本>`；改成非 `v` 则所有包统一 `{前缀}{version}` |
| 「版本 X 已存在（tag Y）」 | 目标 tag 是否已打过 | 写入前统一校验、整体中止；确认后 `git tag -d <tag>` 或换版本号再跑 |
| 预发布升级结果和预期不同 | 当前是否预发布、低位是否为 0 | release 递增遵循 npm 毕业规则，见[参考手册](/projects/rbump/reference/01-cli-and-config.html) |
| 发布命令被拒（Unsafe publish command） | `[publish].command` 内容 | 须以 pnpm/npm/cargo/yarn/bun publish 之一开头（词边界：前缀后须结束或空白，如 `cargo publishx` 被拒），且不含分号、竖线、反引号、`$`、`&&` 等注入字符 |
| 批量部分包失败但退出码是 0 | rbump 版本 | 0.1.12 起有包失败即返回退出码 1；旧版无此行为，CI 需升级后依赖该退出码 |
| CHANGELOG 主标题被顶到后面 | rbump 版本 | 0.1.12 P2-1 修复：新条目插在第一个版本标题前、主标题后；旧版会错插到 `# Changelog` 之前 |
| 中文系统输出英文 | 系统区域 vs shell locale | 0.1.13 用 `sys-locale` 读系统首选语言兜底；仍误判则用 `--lang zh` 或配置 `language = "zh"`，详见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html) |
| `-l` 报未知参数 | rbump 版本 | `-l` 是 0.1.13 新增的 `-L` 小写别名，旧版只认 `-L`；升级或改用 `--lang` |

<div class="faq">
  <div class="faq-item">
    <h4>怎么确认 rbump 实际用了哪份配置？</h4>
    <p>运行 <code>rbump --show-config</code> 打印合并后的最终结果（含配置文件路径与按生态的发布命令）；必要时用环境变量显式指定：<code>RBUMP_CONFIG=./path/to/.rbump.config.toml rbump ...</code>。</p>
  </div>
  <div class="faq-item">
    <h4>CI 里脏工作区怎么处理？</h4>
    <p>CI 的 stdin 通常非 TTY，脏工作区且未加 <code>-u</code> 会直接报错退出（码 1）。要么在 CI 步骤前保证工作区干净，要么显式加 <code>-u</code>（仅在你确认该状态可发布时）。dry-run 是只读的，遇脏只警告不阻断。</p>
  </div>
  <div class="faq-item">
    <h4>dry-run 到底改不改文件？</h4>
    <p>完全不改。<code>-d/--dry-run</code> 只打印旧版本、新版本、tag、CHANGELOG 计划与 commit/push/publish 开关，不落盘、不提交、不推送。注意 dry-run 下不校验 tag 冲突（因为不写入），所以「预览没报冲突」不代表正式跑一定不冲突。</p>
  </div>
  <div class="faq-item">
    <h4>批量更新中途失败会留下半改状态吗？</h4>
    <p>不会。先用第一遍解析所有包并逐个校验 tag 冲突，全部通过后才在第二遍写文件；发布命令白名单也在写入前统一校验。要么整体成功，要么在任何写入前中止。需注意交互批量逐包更新场景：成功的包会统一提交，若其中某包失败，0.1.12 起返回非零退出码供 CI 识别。</p>
  </div>
  <div class="faq-item">
    <h4>为什么配置里写 package.json 不算用了 JS 配置？</h4>
    <p>rbump 自身的配置格式只能是 TOML / YAML；<code>package.json</code> / <code>Cargo.toml</code> 在 <code>packagePaths</code> 里是<b>被操作对象</b>（目标项目的版本文件），这是工具核心功能，不属于 rbump 自身配置格式。</p>
  </div>
  <div class="faq-item">
    <h4>怎么固定 rbump 输出中文或英文？</h4>
    <p>优先级从高到低：配置顶层 <code>language = "zh"</code> &gt; <code>--lang</code>（<code>-L</code>/<code>-l</code>）&gt; <code>RBUMP_LANG</code> &gt; 系统 locale 信号 &gt; 默认英文。配置优先级最高，连 <code>--help</code> 都跟随。自动检测阶段「非中文即英文」，中文 Windows 靠 <code>sys-locale</code> 读系统首选语言兜底。完整规则见 <a href="/projects/rbump/reference/02-language-and-i18n.html">语言与国际化</a>。</p>
  </div>
  <div class="faq-item">
    <h4>go.mod / 其他生态能支持吗？</h4>
    <p>当前只有 Node 与 Rust 两个 <code>VersionProvider</code> 实现。扩展新生态只需新增实现 <code>project_type/get_package_info/update_version/default_tag_format</code> 四方法，并在路径判定里加分支，不改核心编排。</p>
  </div>
</div>

环境安装问题见[安装与验证](/projects/rbump/deploy/01-install-and-verify.html)，命令与配置细节见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)，语言相关问题见[语言与国际化](/projects/rbump/reference/02-language-and-i18n.html)。
