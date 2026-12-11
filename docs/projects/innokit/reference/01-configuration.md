---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: 'build.json 全字段、编译器探测顺序、产物目录与环境变量'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

本篇是 `release/inno/build.json` 的精确字段参考。该文件是标准 JSON、可直接编辑，是打包的唯一数据源；`Main.iss` 模板永不改写。事实口径取仓库 README 第 3 节。操作方式见[制作安装包](/projects/innokit/guide/01-build-installer.html)。

## 核心特性

### 顶层字段

| 字段 | 作用 |
| --- | --- |
| `version` | 产品版本 `x.y.z`，决定产物文件名与安装信息 |
| `guid` | 应用唯一标识 AppId；换 GUID = 新应用（与旧版共存），不是升级覆盖 |
| `extraSources` | 主程序之外追加的文件 / 目录，默认空数组 |
| `compilerPath` | 指定 `ISCC.exe` 路径，留空自动探测 |

### 应用信息 app

| 字段 | 作用 |
| --- | --- |
| `name` | 英文标识：安装目录名 `{localappdata}\<name>`、产物名前缀 |
| `nameZh` | 中文名：界面、快捷方式、卸载列表显示名 |
| `exeName` | 安装到 `{app}` 下的主程序文件名，快捷方式与安装后自启都指向它 |
| `clientExeName` | 安装前检测并结束的同名进程（当前与 `exeName` 相同） |
| `publisher` / `publisherUrl` / `copyrightYear` | 发布者、官网、版权年份 |
| `iconFile` | 安装包图标（相对 `release/inno/` 或绝对路径） |
| `licenseUrl` | 许可协议链接 |
| `sourceMain` | 要打包的主程序 exe 路径（本机绝对路径） |

递增 `version` 不会自动改 `sourceMain` 里的版本号（如 `dist\1.1.4\`）；升级时须同步改，否则打到旧客户端。

### 编译开关 switches

`true` 启用 / `false` 关闭：

| 开关 | 默认 | 作用 |
| --- | --- | --- |
| `x64Build` | `true` | 仅构建 64 位包；关闭则允许 x86/x64 并走 x86 旧版检测路径 |
| `UninstallBefore` | `true` | 安装前清理旧版本：删除旧安装目录与卸载注册表项 |
| `Windows7SP1AndNewer` | `false` | 预留项，模板未使用 |
| `RegisteAssociations` | `false` | 文件关联：显示「设为默认」选项 |
| `PortableBuild` | `false` | 便携版：不写卸载注册、最低权限、产物名带 `_Portable` |
| `OnlyInstallNewVersion` | `false` | 检测到已装更高版本时阻止安装 |

### 附加来源 extraSources

主程序固定由 `sourceMain` 指定。额外文件 / 目录用顶层数组（默认空）：

```json
"extraSources": [
  { "path": "D:\\build\\readme.txt", "dest": "doc", "recursive": false },
  { "path": "D:\\build\\plugins", "dest": "plugins", "recursive": true }
]
```

| 字段 | 必填 | 作用 |
| --- | --- | --- |
| `path` | 是 | 文件或目录路径；可绝对、可相对 `release/inno/`；**不支持通配符** |
| `dest` | 否 | 相对 `{app}` 的目标子目录，`""` 为根目录，如 `bin`、`config\skin` |
| `recursive` | 否 | 仅目录有效：`true` 含子目录，`false` 只复制顶层文件；默认 `true` |

目录按 `Source: "<目录>\*"` 处理，复制的是内容而非目录本身。路径不存在、通配符、非法 `dest`（如 `..\evil`）会被拒绝。

## 配置

### 编译器路径 compilerPath

默认 `""`，留空时按以下顺序探测：**随包 `release/Inno Setup/ISCC.exe`** → `ISCC_PATH` 环境变量 → 常见安装目录 → `PATH`。显式填写的路径优先级最高，会覆盖随包版本；该字段**随项目保存 / 切换**。

### 产物与命名

| 项 | 值 |
| --- | --- |
| 输出目录 | `release/dist/` |
| 常规命名 | `launcherclient_<version>.exe`，如 `launcherclient_1.1.6.exe` |
| 便携版命名 | `launcherclient_<version>_Portable.exe`（`PortableBuild: true`） |
| 安装位置 | `{localappdata}\<name>`（每用户目录） |

### 环境变量

| 变量 | 作用 |
| --- | --- |
| `ISCC_PATH` | 编译器探测路径之一（在随包版本之后） |

## 注意事项

::: warning 配置写回时机
打包生成临时脚本 `Main.temp.<pid>.<随机>.iss`，编译结束自动清理；**只有编译成功才写回 `build.json`**，失败 / 超时保持原值。手动直接编辑 JSON 时注意与界面状态一致。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| extraSources 不生效 | path 是否含通配符、dest 是否非法 | 不支持通配符，dest 不得越界（如 `..\evil`） |
| 装的是旧客户端 | sourceMain 是否同步了版本 | 递增 version 不会自动改 sourceMain 路径 |
