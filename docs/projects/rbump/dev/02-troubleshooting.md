---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '链接器、命令找不到、清单文件、脏工作区、配置未生效等按症状处理'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust 1.75+ / 系统 git'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本文按症状汇总 rbump 的常见问题，每条给出先检查什么、怎么处理。问题主要来自三类：工具链 / PATH、目标项目状态、配置与字段名。首次使用建议先跑 `rbump patch --dry-run` 预览，多数问题会在预览阶段暴露。

## 核心特性

- 排障顺序遵循「环境 → 项目状态 → 配置」：先确认命令能跑，再确认项目干净，最后确认配置加载。
- `--show-config` 与 `--dry-run` 是最有用的两个诊断入口：前者看配置终值，后者看发版计划。

## 三类问题的收窄顺序

排障遵循「环境 → 项目状态 → 配置」，每类有各自的快速判定：

```text
【环境类】命令跑不起来
   ├─ rbump: command not found → cargo install --path . 或 ~/.cargo/bin 不在 PATH
   ├─ linker link.exe not found → 装 VS Build Tools「C++ 桌面开发」或换 stable-gnu
   └─ 交互菜单没出现 → stdin 非 TTY（CI/脚本）→ 显式传版本类型参数

【项目状态类】命令跑了但中止
   ├─ "检测到未提交的 Git 更改" → 工作区脏
   │    ├─ 确认可发布 → -u/--allow-uncommitted
   │    └─ CI 非 TTY 没 -u → 直接退出码 1（dry-run 只警告）
   ├─ "Cargo.toml 不存在" → Rust 项目漏了 -r
   └─ 路径越界安全错误 → packagePaths 含 ../ 越出根目录

【配置类】跑了但结果不对
   ├─ 配置没生效 → 文件名严格 .rbump.config.toml/.yaml/.yml + 项目根目录运行
   ├─ YAML/TOML 字段没生效 → 必须 camelCase（autoCommit/tagPrefix/commitMessage/skipChecks）
   ├─ CHANGELOG 没进提交 → 二进制 < 0.1.1（旧版 git add -u 漏未跟踪文件）
   └─ tag 名不对 → Rust 模式 <包名>@<版本> / Node 默认 v，--tag-prefix 覆盖
```

## 两个诊断入口的分工

| 入口 | 看什么 | 是否落盘 |
| --- | --- | --- |
| `rbump --show-config` | 合并后的配置**终值**（含环境/默认值覆盖结果） | 否 |
| `rbump patch --dry-run` | 发版**计划**：旧/新版本、tag、changelog 计划、commit/push/publish 开关 | 否 |

先 `--show-config` 确认配置对不对，再 `--dry-run` 确认计划对不对——两步都只读，是 CI 前的安全预检。dry-run 遇脏工作区只警告不阻断（因为不写入），正式运行则中止。

## 版本类型与 tag 的对应关系

| 场景 | 命令 | 产出 tag |
| --- | --- | --- |
| Node patch | `rbump patch` | `v1.2.3` |
| Rust 单包 | `rbump -r patch` | `<包名>@1.2.3` |
| 自定义前缀 | `rbump patch --tag-prefix rel-` | `rel-1.2.3` |
| 预发布 | `rbump pre-patch` | `v1.2.3-beta.1`（按现有预发布递增） |

tag 格式由 VersionProvider 的 `default_tag_format` 决定，`--tag-prefix` 只覆盖前缀部分。

## 注意事项

### 排障表

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 编译报 linker `link.exe` not found（Windows） | 是否装 MSVC 链接器 | 装 Visual Studio Build Tools 勾选「使用 C++ 的桌面开发」，或改用 GNU target（`stable-gnu`） |
| `rbump: command not found` | 是否在 PATH | `cargo install --path .` 或确认 `~/.cargo/bin` 在 PATH；也可直接用绝对路径 |
| 提示 Cargo.toml 不存在 / 未找到 package.json | Rust 项目是否加 `-r`、路径是否正确 | Rust 项目加 `-r`；路径模式指向含清单的目录 |
| 提示检测到未提交的 Git 更改并中止 | 工作区是否脏 | 先 `git add -A && git commit`；确认安全时加 `-u/--allow-uncommitted`；CI 非 TTY 须显式处理 |
| 配置没生效 / 用了默认配置 | 文件名、当前目录 | 名字严格 `.rbump.config.toml/.yaml/.yml`；在项目根目录运行；`rbump --show-config` 核对 |
| YAML/TOML 字段 snake_case 没生效 | 字段名大小写 | 用 camelCase（`autoCommit`、`tagPrefix`、`commitMessage`、`skipChecks`） |
| CHANGELOG.md 没进提交 | 二进制版本是否 ≥ 0.1.1 | 旧版 `git add -u` 漏掉未跟踪文件，0.1.1 改为 `git add -A`；重新构建 |
| 路径越界安全错误 | `packagePaths` 路径 | 路径须为项目内相对路径，不得 `../` 越出根目录 |
| 交互菜单没出现 | 是否 TTY | CI / 脚本非 TTY 须显式传类型参数 |
| tag 名不符合预期 | 是否 Rust 模式 / `tagPrefix` | Rust 模式用 `<包名>@<版本>`；Node 默认 `v`，可用 `--tag-prefix` 覆盖 |

<div class="faq">
  <div class="faq-item">
    <h4>怎么确认 rbump 实际用了哪份配置？</h4>
    <p>运行 <code>rbump --show-config</code> 打印合并后的最终结果；必要时用环境变量显式指定：<code>RBUMP_CONFIG=./path/to/.rbump.config.toml rbump ...</code>。</p>
  </div>
  <div class="faq-item">
    <h4>CI 里脏工作区怎么处理？</h4>
    <p>CI 的 stdin 通常非 TTY，脏工作区且未加 <code>-u</code> 会直接报错退出（码 1）。要么在 CI 步骤前保证工作区干净，要么显式加 <code>-u</code>（仅在你确认该状态可发布时）。dry-run 是只读的，遇脏只警告不阻断。</p>
  </div>
  <div class="faq-item">
    <h4>dry-run 到底改不改文件？</h4>
    <p>完全不改。<code>-d/--dry-run</code> 只打印旧版本、新版本、tag、CHANGELOG 计划与 commit/push/publish 开关，不落盘、不提交、不推送。首次使用或 CI 前强烈建议先跑一次。</p>
  </div>
  <div class="faq-item">
    <h4>为什么配置里写 package.json 不算用了 JS 配置？</h4>
    <p>rbump 自身的配置格式只能是 TOML / YAML；<code>package.json</code> / <code>Cargo.toml</code> 在 <code>packagePaths</code> 里是<b>被操作对象</b>（目标项目的版本文件），这是工具核心功能，不属于 rbump 自身配置格式。</p>
  </div>
  <div class="faq-item">
    <h4>go.mod / 其他生态能支持吗？</h4>
    <p>当前只有 Node 与 Rust 两个 <code>VersionProvider</code> 实现。扩展新生态只需新增实现 <code>type/get_package_info/update_version/default_tag_format</code> 四方法，不改核心编排。</p>
  </div>
</div>

环境安装问题见[安装与验证](/projects/rbump/deploy/01-install-and-verify.html)，命令与配置细节见[命令与配置参考](/projects/rbump/reference/01-cli-and-config.html)。
