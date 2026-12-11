---
layout: DocLayout
sidebar: false
title: '命令行与清单契约'
tagline: 'launcherclient 命令行参数、check-only 退出码与 version.json 字段'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcherclient 支持多个命令行参数用于集成场景；pkgtool 产出的 `version.json` 是客户端消费的清单契约。两者配合实现无人值守升级与外部程序集成。

## 命令行参数

```
launcherclient.exe [--app-name <名称>] [--name <标题>] [--launch <目标程序>]
                   [--manifest <清单地址>] [--current-version <版本>]
                   [--template <F|H>] [--check-only] [--allow-missing-sha256]
```

| 参数 | 说明 | 默认 |
| --- | --- | --- |
| `--app-name` | 应用名，决定配置 / 下载 / 安装目录与拉取的清单 | update.json 的 `app_name`，再回落内置默认 `qsm` |
| `--name` | 启动器标题（标题栏与系统窗口标题），最长 64 字符 | update.json 的 `name`，再回落编译期烘焙标题 |
| `--launch` | 更新完成后拉起的目标程序，相对路径按安装目录解析 | 自动定位安装目录中的主程序 |
| `--manifest` | 服务器 version.json 地址，覆盖 update.json | 内置默认地址 |
| `--current-version` | 强制指定当前版本，覆盖本地 app.json 探测 | 自动探测 |
| `--template` | 强制界面模板 F / H（大小写不敏感） | 自动判定 |
| `--check-only` | 纯检测：不建窗、不下载、不拉起，按退出码结束 | 关闭 |
| `--allow-missing-sha256` | 放行「清单没给 SHA256」的包，只能关校验不能开 | 关闭 |

`--check-only` 退出码：`0` 无更新 / `1` 检测失败 / `2` 有更新（可跳过）/ `3` 必须更新（首次安装、命中 `min_version` 门槛或 `force_update`）。

开发期还支持 windui 的预览参数：`--preview --stage <0-16>` 离线渲染各状态屏、`--screenshot <路径>` 截图。

## version.json 清单契约

pkgtool 打包成功后在输出目录生成的 `version.json`，字段与客户端消费契约一致：

```json
{
  "version": "2.1.2",
  "update": true,
  "size_bytes": 96468992,
  "url": "https://cdn.example.com/qsm_2.1.2.zip",
  "parts": ["qsm_2.1.2.zip.001", "qsm_2.1.2.zip.002"],
  "part_sha256": ["<64位hex>", "<64位hex>"],
  "sha256": "<64位hex>",
  "force_update": false,
  "min_version": "2.0.0",
  "store_url": "https://example.com/store",
  "release_date": "2026-12-09T08:00:00.000Z",
  "changelog": ["修复下载超时问题", "新增必要库检测"],
  "required_libs": [
    { "id": "webview2", "sha256": "<64位hex>", "min_version": "100.0.0.0" }
  ]
}
```

`force_update` 恒写入；`min_version` / `store_url` 仅非空时写入；选本地安装包的内置库会带 `package` 对象（独立分发包地址按当前镜像前缀生成，含 `zip_sha256` 与分卷信息）。

## 多镜像清单

每个下载前缀生成一份清单：首个 `version.json`，其余 `version_2.json`、`version_3.json`……与客户端 `manifest_url` 数组一一对应。客户端并发请求取最先成功返回的清单，运行时「切换镜像源」把选中地址提到首位，其余保留用于故障转移。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>清单里的库能被当命令执行吗？</h4>
    <p>不能。清单只提供包地址与校验值，探测口径、静默安装参数、落地文件名全部内置在客户端代码里——被改写的清单不构成任意命令执行入口。</p>
  </div>
  <div class="faq-item">
    <h4>`--allow-missing-sha256` 能开启校验吗？</h4>
    <p>不能，它只能关校验不能开。默认 `require_sha256: true` 强制要求清单提供校验值；该参数仅在可信内网放行缺校验值的包。</p>
  </div>
</div>
