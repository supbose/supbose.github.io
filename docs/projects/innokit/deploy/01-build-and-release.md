---
layout: DocLayout
sidebar: false
title: '构建与发布'
tagline: '重新构建配置台、发布目录布局、产物命名与安装包排障'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 的「发布」有两层：一是用配置台打出的**安装包**（面向最终用户），二是**重新构建配置台 exe 与发布目录**（面向维护者）。本篇讲清两者、发布目录布局与打包排障。

## 核心特性

- `release/` 是自包含发布目录：exe + 配置 + 产物 + 随包编译器都在里面，复制到别处即可用。
- `Main.iss` 模板永不改写；打包生成临时脚本后清理。
- 旧版 Python 打包脚本在当前目录结构下已失效，日常打包用 Rust 配置台。

## 快速上手

### 重新构建配置台（改了 gui-rust/ 源码后）

```bash
# 在仓库根目录，需要 Rust 工具链（cargo 在 PATH）
py -3 scripts/build_gui_rust.py           # release 构建（默认），复制到 release/
py -3 scripts/build_gui_rust.py --debug   # debug 构建（带控制台，便于调试）
```

脚本会执行 `cargo build`、复制 exe 到 `release/`，并校验 `release/inno/` 资源是否齐全。

### 发布目录结构

```text
release/                        # 自包含发布目录
├── inno-build-gui.exe          # 打包配置台（Rust/windui，直接运行）
├── Inno Setup/                 # 随包 Inno Setup 编译器（最小集，含 license.txt）
├── dist/                       # 安装包产物
└── inno/                       # 配置与模板
    ├── Main.iss                # 主脚本模板（永不改写）
    ├── build.json              # 当前生效配置（唯一数据源）
    ├── profiles/               # 多项目配置：<项目名>.json + active.txt
    ├── include/                # Code.iss / botva2.iss
    ├── lang/                   # 简体中文语言文件
    ├── libs/                   # 附加库
    └── resource/               # 皮肤图片、DLL、图标
```

源码侧：`gui-rust/`（配置台源码：main.rs / config.rs / compile.rs、assets、version.rc、build.rs）、`scripts/`（构建脚本 + 旧版 Python 工具）、`CHANGELOG.md`、`package.json`。

### 产物命名

- 常规：`launcherclient_<version>.exe`（如 `launcherclient_1.1.6.exe`）
- 便携版：`launcherclient_<version>_Portable.exe`

## 排障

编译前确认 `sourceMain` 指向的文件存在；安装问题用 `/LOG` 抓日志：

```bat
launcherclient_1.1.6.exe /LOG=install-debug.log
```

安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。更多见[故障排查](/projects/innokit/dev/02-troubleshooting.html)。

## 构建配置台本身

Python 脚本只在**构建期**用，运行时不需要 Python：

```text
py -3 scripts/build_gui_rust.py
   ├─ cargo build（Rust 工具链需在 PATH）
   ├─ 复制 exe 到 release/inno-build-gui.exe
   └─ 校验 release/inno/ 资源齐全（ISCC.exe + Inno 运行时）
```

旧版 Python 工具（`scripts/build.py`）已被 Rust 配置台取代，但仓库里可能仍有残留。**两者语义不同**：新版"失败不写回配置"，旧版不同。发版用 Rust 配置台，不要把旧脚本当成等价替代。

## 随包资源的完整性

`release/inno/` 必须齐全，缺一项编译阶段就失败：

| 资源 | 作用 | 缺失后果 |
| --- | --- | --- |
| `ISCC.exe` | Inno Setup 6.7.3 编译器（约 12MB 最小集） | 无法编译 |
| `Main.iss` | 只读模板 | 无法渲染临时脚本 |
| Inno 运行时 DLL / ICU | ISCC 运行依赖 | ISCC 启动失败 |
| 编译输出目录 | 安装包落地 | 写盘失败 |

构建脚本会校验这些资源，但**运行期改了 `release/inno/` 内容不会被发现**——排障"编译阶段失败"时先手工确认目录齐全。

## 发版前核对清单

| 检查 | 为什么 |
| --- | --- |
| 版本号 `x.y.z` 正确且递增 | 决定覆盖升级；写错会导致装不上或降级 |
| GUID 未误改 | 换了就是新应用，与旧版共存 |
| `sourceMain` 指向正确的客户端 exe | 打错主程序整个包作废 |
| `extraSources` 路径都存在、dest 不越界 | 校验阶段会挡，但提前确认省一轮失败 |
| 编译开关符合目标场景 | 尤其 `only_install_new_version` |
| 目标项目配置在 profiles/ 中且为 active | 多项目时别打错项目 |
| 编译成功后才写回 build.json | 失败时配置应保持原值 |

## 注意事项

::: warning 旧版 Python 工具不可用
`scripts/build.py` 与 `scripts/build_gui.py` 的配置路径写死为项目根（`ROOT/build.json`、`ROOT/Main.iss`），而当前配置已迁移到 `release/inno/`，因此这两个脚本（及 `package.json` 对应的 `npm run build*`）在当前目录结构下无法直接使用。源码保留供参考，若需恢复须先把路径改为 `release/inno/`。
:::

`ui-kit.zip` 之类归档与本工具无关；inno-kit 发版以 `release/` 目录整体复制为准。
