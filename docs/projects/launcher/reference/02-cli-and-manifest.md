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

## 核心特性

- **覆盖优先级明确**：`--manifest` / `--current-version` 等显式参数高于 `update.json`，`update.json` 高于内置默认值；`--app-name` 决定配置 / 下载 / 安装目录与拉取的清单。
- **`--check-only` 无副作用检测**：不建窗、不下载、不拉起，只用退出码表达结果（`0` 无更新 / `1` 检测失败 / `2` 有更新可跳过 / `3` 必须更新）。
- **校验只能关不能开**：`--allow-missing-sha256` 仅放行「清单没给摘要」的包，不能反过来跳过已有摘要的校验。
- **清单契约单一来源**：`version.json` 由 pkgtool 生成，字段与客户端消费端一一对应，详见下文契约表。
- **界面可离线预览**：`--preview --stage 0..17` 渲染各状态屏，`--screenshot` 截图，不依赖服务端；lite 用 `--demo --stage 0..7` 演示六态弹窗。

## 命令行参数

```bash
launcherclient.exe [--app-name <名称>] [--name <标题>] [--launch <目标程序路径>]
                   [--manifest <manifest地址>] [--current-version <版本>]
                   [--check-only] [--allow-missing-sha256]
```

| 参数 | 说明 | 默认 |
| --- | --- | --- |
| `--app-name` | 应用名，决定配置 / 下载 / 安装目录与拉取的清单 | update.json 的 `app_name`，再回落内置默认 `qsm` |
| `--name` | 启动器标题（标题栏与系统窗口标题），换行剔除、最长 64 字符截断 | update.json 的 `name`，再回落编译期烘焙标题 |
| `--launch` | 更新完成后拉起的目标程序，相对路径按安装目录解析 | 空 = 自动定位安装目录中的主程序 |
| `--manifest` | 服务器 version.json 地址，覆盖 update.json | `defaults::DEFAULT_MANIFEST_URLS` |
| `--current-version` | 强制指定当前版本，覆盖本地 app.json 探测 | 自动探测 |
| `--check-only` | 纯检测：不建窗、不下载、不拉起，按退出码结束 | 关闭 |
| `--allow-missing-sha256` | 放行「清单没给 SHA256」的包，只能关校验不能开 | 关闭（即校验闸开启） |

上表由 `src-core/src/cli.rs` 的 `CLI_SPECS` 统一渲染，`gen_cli_docs` 示例可做一致性校验；新增 / 修改参数须改 `CLI_SPECS` 与 `parse_from`，手改文档会被一致性检查打回。未知参数仅打印警告不中断，重复传取最后一次。

`--check-only` 退出码：`0` 无更新 / `1` 检测失败 / `2` 有更新（可跳过）/ `3` 必须更新（首次安装、命中 `min_version` 门槛或 `force_update`）。

开发期还支持 windui 的预览参数：`--preview --stage <0-17>` 离线渲染各状态屏（0–10 主流程、11–16 必要库六屏、17 手动安装提示）、`--screenshot <路径>` 截图。lite 的演示参数不同：`--demo --stage <0-7>`（`checking` / `available` / `downloading` / `verifying` / `done` / `error` / `check-timeout` / `paused`），另有 `--log-preview`（弹出阶段详情）与 `--update-preview`（弹出更新详情）。

内部提权标记 `--__elevated-retry` / `--__resume-update` / `--__app-dir <目录>` 由 `runas` 副本自动携带（防死循环、跳过选择屏直接续跑、锚定提权前数据目录），非用户参数，解析时静默消费，不进对外文档。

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

## 清单字段的消费方与校验点

version.json 每个字段都有明确的消费位置，改清单时知道谁在读就不会漏：

| 字段 | 消费模块 | 用途 | 缺失/异常时 |
| --- | --- | --- | --- |
| `version` | `manifest.rs` + semver 比较 | 与本地版本比大小 | 无法比较 → 走强制更新分支 |
| `update` | `flow.rs` | 是否触发更新 | false → UpToDate |
| `url` / `parts[]` | `download.rs` / `parts.rs` | 整包 / 分卷下载地址 | 无可用地址 → Error |
| `sha256` / `part_sha256[]` | 校验阶段 | 整包与分卷校验 | 缺 sha256 且未放行 → 拒绝；放行则跳过校验 |
| `size_bytes` | 下载进度 | 计算百分比与剩余量 | 无则只显示已下载字节 |
| `force_update` | `flow.rs` | 置 `ForceUpdate` 状态，不可跳过 | 恒写入清单 |
| `min_version` | semver 比较 | 低于门槛强制更新 | 仅非空时写入 |
| `store_url` | Done/Error 屏按钮 | 跳转商店页 | 仅非空时写入 |
| `release_date` / `changelog[]` | Available/Done 屏 | 展示 | 无则不显示对应区块 |
| `required_libs[]` | `prereq.rs` | 必要库探测与安装 | 只给包地址与校验，不给命令 |

## 校验链的失败语义

```text
下载分卷 .001/.002
   │
   ├─ 每卷下载后立即比对 part_sha256[i]
   │     └─ 不符 → 只重下该卷（不重下整包）
   │
   ├─ 全部卷齐 → 合并/解压
   │
   ├─ 整包比对 sha256（解压前）
   │     └─ 不符 → Error，重试整轮
   │
   └─ 解压时按 resolve_extract_limits 钳制
        总量/单文件超限 → 拒绝解压
```

`--allow-missing-sha256` 的作用域：

| 场景 | 默认（require_sha256=true） | 加该参数 |
| --- | --- | --- |
| 清单给了 sha256 | 校验 | 仍校验（不会跳过） |
| 清单没给 sha256 | **拒绝下载** | 放行，跳过校验 |
| 清单给了错误 sha256 | 校验失败 | 仍校验失败（该参数不忽略错误值） |

## `--check-only` 的集成用法

无人值守场景（CI、登录脚本）用 `--check-only` 只做检测、不建窗不下载不拉起，靠退出码分支：

| 退出码 | 含义 | 典型处理 |
| --- | --- | --- |
| `0` | 无更新 | 直接启动目标程序 |
| `1` | 检测失败（网络/清单错误） | 记录日志，**不要**当成"无更新"启动旧程序 |
| `2` | 有更新但可跳过 | 可按策略决定：提示 / 后台更新 / 仍启动 |
| `3` | 必须更新（首次安装 / `min_version` / `force_update`） | 必须跑完整更新，不能启动旧程序 |

::: warning 别把 1 当 0 用
检测失败（1）与无更新（0）语义相反——把 1 当"没更新"处理会在清单不可达时偷偷启动过期程序，绕过强制更新门槛。
:::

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
