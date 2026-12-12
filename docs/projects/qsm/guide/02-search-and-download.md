---
layout: DocLayout
sidebar: false
title: '搜索与下载'
tagline: '关键词联想、音质档位、数据源选择、批量下载与下载管理'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲日常最高频的两个操作：搜索与下载。业务流量由 Vue 前端通过 REST + SSE **直连后端**（不经 Rust 壳中转），后端用 musicdl 并发检索 60+ 音乐平台。接口细节见[HTTP 接口参考](/projects/qsm/reference/01-api.html)。

## 核心特性

- **关键词联想** — 输入时后端 `/api/search/suggest` 返回酷我联想词下拉（固定酷我源，失败静默返回空列表）。
- **音质四档** — 全部 / 最高 / 320k / 128k（默认 128k）。服务端裁剪档位并校验实际码率，超限丢弃；无货时按 `128 → 320 → 最高` 阶梯降级重搜，结果带「已降级」标记。
- **数据源选择** — 推崇（酷狗 + 酷我）、默认、全选或逐个勾选；搜索页只展示测速达标（成功且延迟 < 30 秒）的源并按延迟排序。
- **两种结果展示** — 按源整批 / 边搜边显示（默认，服务端每 3 首攒一批推送），设置页切换。
- **批量下载** — 勾选后「下载选中」，条目原样回传 `/api/download`；默认保存到 `%USERPROFILE%\Downloads\qsm-download`，同名自动 `名称 (1).mp3` 递增。

### 快捷键

<div class="kbd-table-wrap">

| 快捷键 | 功能 | 说明 |
| --- | --- | --- |
| <kbd>空格</kbd> | 播放 / 暂停 | 焦点在输入框、下拉框、按钮或链接上时不触发 |
| <kbd>Alt</kbd> + <kbd>→</kbd> | 下一首 | 沿播放队列前进 |
| <kbd>Alt</kbd> + <kbd>←</kbd> | 上一首 | 队列开头时按钮置灰 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 选择联想词 | 搜索联想下拉中移动高亮项，回车直接搜索 |
| <kbd>Esc</kbd> | 关闭弹窗 / 抽屉 | 右键菜单、确认框均可收起 |

</div>

## 使用场景

- **试听后决定下载**：行内播放即点即放（服务端 `.part` 半成品流式下发），满意再勾选下载。
- **批量下载歌单**：搜索结果逐个勾选，或解析歌单分享链接后批量提交。
- **查看下载状态**：播放条下载抽屉（下载中 / 已下载 / 失败记录）+ 独立下载页（状态汇总、完整路径、错误日志）。
- **自定义目录**：设置页改下载目录（服务端保存前会实际写探测文件验证可写）。

## 快速上手

```bash
# 直接调后端搜索（SSE 流；-N 关闭 curl 缓冲）
curl -N -X POST http://127.0.0.1:52341/api/search \
  -H "Content-Type: application/json" \
  -d '{"keyword": "晴天", "sources": ["MiguMusicClient", "NeteaseMusicClient"], "quality": "128"}'

# 把搜索到的条目原样回传即可下载
curl -N -X POST http://127.0.0.1:52341/api/download \
  -H "Content-Type: application/json" \
  -d '{"songs": [{"source": "NeteaseMusicClient", "identifier": "186016", "...": "原样回传"}]}'
```

验证：搜索返回 `data: <JSON>` 事件流、`data: [DONE]` 结束；下载完成后文件出现在默认下载目录，下载页可看到记录。

## 配置

| 字段 / 设置 | 默认值 | 说明 |
| --- | --- | --- |
| 音质档位 | `128` | 全部 / 最高 / 320k / 128k；服务端二次校验实际码率 |
| 数据源 | 推崇源 | 仅展示测速达标（成功且延迟 < 30 秒）的源，按延迟排序 |
| `search_size_per_source` | `5` | 每源搜索条数（1~50），存服务端 config.json |
| `search_result_mode` | `url` | 结果展示方式（source/url/song），存服务端 |
| 下载目录 | `Downloads\qsm-download` | 由壳计算下发（服务端跑在 SYSTEM 账户下算不出正确用户目录） |

完整键位见[配置项](/projects/qsm/reference/02-configuration.html)。

## 音质控制的两层实现

「选 128k 就不会下载到超限文件」靠两层防护，理解它才能解释「为什么有的结果被丢弃」「为什么显示已降级」：

| 层 | 位置 | 做法 | 失败场景 |
| --- | --- | --- | --- |
| 第一层：档位裁剪 | `quality._quality_cap` 上下文管理器，在 `with` 块内把各源音质档位表限制到目标 kbps，退出恢复 | 进程级全局，**引用计数 + 串行锁**保证并发搜索不互相踩踏 | 某源走了未打补丁的第三方分支 → 漏出高音质 URL |
| 第二层：结果侧硬校验 | `songinfo._estimate_bitrate` 按「文件大小 × 8 ÷ 时长」估算实际码率 | 超过上限直接丢弃，计入 `dropped` | 即使第一层失效也不会拿到超限文件 |

各源的档位映射各不相同（都在 `quality.py`）：

| 源 | 目标 ≥320 时 | 目标 <320 时 |
| --- | --- | --- |
| 酷狗 | `('320','128')` | `('128',)` |
| 网易云 | `['exhigh','standard']` | `['standard']` |
| 酷我 | `[(320,'mp3')]`（官方仅 flac/mp3 两档） | 同左 |
| QQ（非加密） | `[('M800','.mp3'),('M500','.mp3')]` | `[('M500','.mp3')]` |
| QQ（加密） | `[('O800','.mgg'),('O4M0','.mgg')]` | `[('O4M0','.mgg')]` |

**降级阶梯**：目标档位取不到结果时逐级放宽——`128 → [320, 最高]`、`320 → [最高]`、`最高 → []`。结果带 `quality_fallback=true` 与 `fallback_kbps` 标记，前端据此显示「已降级」。码率容差 12% + 8kbps（MP3 128k 实际常在 126–133k，避免误杀贴着上限的正常结果）。

## 搜索结果展示模式

| 模式 | 服务端行为 | 适用 |
| --- | --- | --- |
| `source` | 按源整批推送，某源全部搜完才出 `source` 事件 | 结果规整、想按源分组看 |
| `url`（默认） | 解析攒批、边搜边显示，每 3 首推一批 `songs` 事件 | 首结果快，体感最灵敏 |
| `song` | 逐首推送 | 暂缓启用（`search_result_mode` 可选但前端未完全支持） |

`search_size_per_source`（1–50，默认 5）控制每源条数——调大结果更多，但单源搜索更慢。默认的 5 源（咪咕/网易云/QQ/酷我/千千）是从 `DEFAULT_SEARCH_SOURCES` 来的，客户端不传 `sources` 时服务端回落至此。

## 下载数据流

```text
搜索结果 songs[]（每首含 source + 源内标识）
   │  原样回传，不能删改字段
   ▼
POST /api/download（SSE）
   │
   ├─ 按 source 分组，逐首调对应源解析真实音频 URL
   ├─ 下载到 cache/qsmcache_*（可推导文件名，无索引表）
   ├─ 逐批推 item 事件（缓存文件名回传给播放器）
   └─ 批量结算；play_cache=true 时进播放缓存
        │
        └─ v2 起成品始终留在缓存，不再剪切到下载目录
              （旧版会剪切，是 404 的常见原因；v2 已消除）
```

::: warning 条目必须原样回传
下载依赖 `source` 与各源内部标识字段（如 `identifier`、`ext`）。把搜索结果挑几个字段拼成新对象会导致解析失败——正确做法是把 `/api/search` 返回的 `songs[]` 整条塞进 `songs`。
:::

## 注意事项

- **下载条目必须原样回传**：`/api/download` 依赖 `source` + 各源内部标识字段，删改字段会导致解析失败。
- **音质是两层防护**：搜索阶段裁剪档位表 + 结果阶段按「大小×8÷时长」估算码率硬校验（容差 12% + 8kbps），超限计入 `dropped`。
- **联想词失败不影响搜索**：suggest 失败静默返回空列表，主搜索照常可用。
- 单源失败不影响其他源；流内错误走 `{type:"error"}` 事件。平台覆盖见[设置与自定义源](/projects/qsm/guide/04-settings-and-sources.html)，限制与错误见[安全与限制](/projects/qsm/reference/04-security-and-limits.html)。
