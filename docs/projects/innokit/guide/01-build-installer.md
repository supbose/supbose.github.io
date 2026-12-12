---
layout: DocLayout
sidebar: false
title: '制作安装包'
tagline: '图形化配置台出包全流程：版本/GUID、多项目、附加来源、后台打包与产物验证'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

本篇讲怎么用图形化配置台制作 Windows 安装包。核心是 `release/inno-build-gui.exe`：打开后改配置、点打包，后台线程编译出安装包到 `release/dist/`。所有设置集中在 `build.json`，`Main.iss` 模板不改写。字段全表见[配置项](/projects/innokit/reference/01-configuration.html)。

## 核心特性

- **配置集中**：应用信息 / 版本 / GUID / 编译开关 / 附加来源都在 `build.json`，界面与文件双向一致。
- **模板只读**：打包时生成临时脚本 `Main.temp.<pid>.<随机>.iss`，结束清理，`Main.iss` 永不改写。
- **成功才写回**：只有编译成功才把界面值写回 `build.json`，失败 / 超时保持原值。
- **后台打包**：打包在后台线程执行，界面不卡；进度条按 ISCC 编译阶段推进。
- **多项目**：`profiles/` 管理多套配置，切换 / 另存为 / 重命名 / 删除。

## 使用场景

- **常规发版**：递增版本、保持 GUID，打包覆盖安装。
- **灰度 / 多开**：生成新 GUID，作为全新应用与旧版共存。
- **便携版**：打开 `PortableBuild`，产物名带 `_Portable`，不写卸载注册。
- **追加文件**：主程序之外附加 `readme.txt`、插件目录等。

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| 系统 | Windows x64 | 配置台与产物均为 x64 |
| Inno Setup | 随包在 `release/Inno Setup/ISCC.exe` | 正常无需另装，确认存在即可 |
| 运行时 | 无需 Python / Node | 直接运行 `inno-build-gui.exe` |
| 主程序 | `sourceMain` 指向的 exe 已存在 | 编译前会确认文件存在 |

### 1. 打开配置台

```bat
:: 双击 release/inno-build-gui.exe，或在目录里运行
release\inno-build-gui.exe
```

窗口启动居中，release 版无控制台窗口。界面布局：顶部项目栏 → 左侧表单（版本/GUID、应用信息、编译开关）+ 附加来源列表 → 右侧配置摘要与打包操作 → 底部实时日志与进度条。

### 2. 改配置

- 应用信息：`name`（英文标识 / 安装目录名）、`nameZh`（中文显示名）、`exeName`（主程序文件名）、`sourceMain`（要打包的 exe 路径）。
- 版本：`version` 如 `1.1.6`；`+1` 按钮递增主 / 次 / 修订号（仅改界面值，按「保存配置」或打包成功后写回）。
- GUID：`生成新 GUID` 换 AppId，视为全新应用；想原地升级就保持 GUID 不变。

### 3. 追加文件（可选）

「添加文件 / 添加目录」追加 `extraSources` 条目；双击行或「编辑选中」可修改。目录按 `<目录>\*` 处理，复制内容而非目录本身；路径不存在、通配符、非法 `dest`（如 `..\evil`）会被拒绝。

### 4. 打包

| 操作 | 说明 |
| --- | --- |
| 开始打包 | 按界面当前配置编译 |
| 修订号 +1 并打包 / 新 GUID 并打包 | 先改值再编译，成功后随配置写回 |
| 保存配置（Ctrl+S） | 校验后写回 `build.json`；版本号 / GUID 非法会拒绝 |
| 从 Main.iss 同步 | 用模板当前配置覆盖界面未保存修改（不立即写盘），会清空附加来源列表 |
| 放弃修改 | 恢复为 `build.json` 已保存值 |

进度条按 ISCC 编译阶段推进（ISCC 无百分比输出）；成功满格变绿，失败标红并停在失败阶段。

### 5. 多项目管理

顶部项目栏的「切换 / 另存为… / 重命名 / 删除」管理 `release/inno/profiles/` 中的项目（`<项目名>.json` + `active.txt`）；切换前如有未保存修改会提示。`compilerPath` 字段随项目保存 / 切换。

### 验证

产物输出到 `release/dist/`：

- 常规：`launcherclient_<version>.exe`，如 `launcherclient_1.1.6.exe`
- 便携版（`PortableBuild: true`）：`launcherclient_<version>_Portable.exe`

```bat
:: 到测试机安装，抓日志排障
launcherclient_1.1.6.exe /LOG=install-debug.log
```

编译前确认 `sourceMain` 指向的文件存在。**安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。**

## 配置

完整字段见[配置项](/projects/innokit/reference/01-configuration.html)。常用项：

| 项 | 默认 | 说明 |
| --- | --- | --- |
| `version` | `1.1.6` | 决定产物名与安装信息 |
| `guid` | 固定 GUID | 换 GUID = 新应用 |
| `compilerPath` | 空（自动探测） | 显式填 ISCC.exe 路径优先级最高 |
| `switches.x64Build` | `true` | 仅构建 64 位包 |

## 从零打一个安装包的操作链

```text
1. 准备：客户端 exe 已构建好，路径确定
2. 启动 release/inno-build-gui.exe（居中窗口，release 无控制台）
3. 确认/切换项目（顶部项目栏；多项目时看 active.txt）
4. 填身份：version（x.y.z）、GUID
      └─ 覆盖升级 → GUID 不变、version 递增
      └─ 全新应用 → 「生成新 GUID」
5. 填应用信息：名称/图标/发布者/URL
6. 填编译开关（如 only_install_new_version）
7. 追加来源：添加文件/目录 → 填 dest 与 recursive
8. 右侧看配置摘要，确认无误
9. 点「打包」/「修订号+1并打包」
10. 底部看实时日志与阶段进度；成功满格变绿
11. 到输出目录取安装包，验证安装
```

保存配置（Ctrl+S）与打包是两个动作：保存只写 build.json（先校验），打包才调 ISCC。打包时若配置有未保存修改，界面会先提示。

## 验证安装包的三件事

| 检查 | 方法 | 期望 |
| --- | --- | --- |
| 版本 | 装后看应用版本 | 与 build.json 的 version 一致 |
| 主程序 | 启动客户端 | 能跑，不是旧版/错版 |
| 附加文件 | 看 `{app}` 下各 dest 子目录 | 文件齐全、位置正确（注意目录复制的是内容） |
| 覆盖升级 | 装新版本到同一目录 | 若 GUID 未变应覆盖，不出现两个应用 |

::: warning 换 GUID 的后果
"生成新 GUID"会让安装包被视为全新应用——与旧版**并存**，旧版数据不会迁移。仅在确实要开新应用时使用。
:::

## 注意事项

::: warning version 与 sourceMain 不同步
递增 `version` 不会自动改 `sourceMain` 里的版本号路径。升级时务必同步改 `sourceMain`，否则打到旧客户端。
:::

打包失败请先查[故障排查](/projects/innokit/dev/02-troubleshooting.html)；字段含义见[配置项](/projects/innokit/reference/01-configuration.html)。
