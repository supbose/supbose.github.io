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

inno-kit 的唯一数据源是 `release/inno/build.json`（位于 `release/inno/`）。主脚本 `Main.iss` 是模板、永不修改。配置台无数据库，所有配置以 JSON 文件形式存储。

## 核心特性

- 配置集中在单一 JSON，模板脚本不动
- 多项目配置存在 `release/inno/profiles/`，`active.txt` 记录激活项
- 打包成功才写回配置，失败保持原值

## build.json 字段

```json
{
  "version": "1.1.8",
  "guid": "{85D77D5C-5A80-4523-843A-5A434100DFB8}",
  "app": {
    "name": "launcherclient",
    "nameZh": "音乐聚合",
    "exeName": "qsmlauncherclient.exe",
    "publisher": "supbose",
    "publisherUrl": "https://qsw.us.ci/",
    "copyrightYear": "2026",
    "iconFile": ".\resource\icon.ico",
    "licenseUrl": "https://qsw.us.ci/license",
    "clientExeName": "qsmlauncherclient.exe",
    "sourceMain": "E:\...\qsmlauncherclient.exe"
  },
  "switches": {
    "x64Build": true,
    "UninstallBefore": true,
    "Windows7SP1AndNewer": false,
    "RegisteAssociations": false,
    "PortableBuild": false,
    "OnlyInstallNewVersion": false
  },
  "extraSources": [],
  "compilerPath": ""
}
```

| 字段组 | 说明 |
| --- | --- |
| `version` / `guid` | 产品版本 `x.y.z`（决定产物文件名与安装信息）；AppId，换 GUID = 新应用 |
| `app.name` / `nameZh` / `exeName` | 英文标识（安装目录名 `{localappdata}\<name>`、产物前缀）/ 中文显示名 / 安装后的主程序文件名 |
| `app.clientExeName` | 安装前检测并结束的同名进程 |
| `app.sourceMain` | 要打包的主程序 exe 本机绝对路径；**递增 version 不会自动改它**，升级时需同步修改 |
| `switches.x64Build` | `true` 仅构建 64 位包；关闭走 x86 旧版检测路径 |
| `switches.UninstallBefore` | 安装前清理旧版本目录与卸载注册表项 |
| `switches.Windows7SP1AndNewer` | 预留开关，模板当前未使用 |
| `switches.RegisteAssociations` | 文件关联：显示「设为默认」选项 |
| `switches.PortableBuild` | 便携版：不写卸载注册、产物名带 `_Portable` |
| `switches.OnlyInstallNewVersion` | 检测到已装更高版本时阻止安装 |
| `extraSources[]` | 追加文件 / 目录：`path`（必填，不支持通配符）/ `dest`（相对 `{app}` 子目录）/ `recursive`（默认 `true`） |
| `compilerPath` | 指定 ISCC.exe，留空自动探测；随项目保存 / 切换 |

## 其它

- **配置台根目录**：默认为 exe 同级的 `inno/` 子目录（发布布局自包含）；`INNO_ROOT` 环境变量可显式覆盖，仅用于测试 / 特殊部署
- **产物目录**：exe 同级的 `dist/`（即 `release/dist/`）
- **编译器探测顺序**：显式填写 → 随包 `release/Inno Setup/ISCC.exe` → `ISCC_PATH` 环境变量 → 常见安装目录 → `PATH`

## 注意事项

::: warning 版本同步
递增 `version` 不会自动改 `sourceMain` 里的版本号路径，升级时须同步修改，否则会打包旧客户端。
:::
