---
layout: DocLayout
sidebar: false
title: '图标与背景图'
tagline: '卡片图标四来源与 64×64 落盘、后台图标库、账号级背景图与全站共享背景库'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

图标和背景图共用一条链路：抓取 / 上传 → 落盘 → 数据库引用 → 缓存。「图标不显示」「背景白屏」绝大多数落在这四步里的某一步，按链路顺序排查比逐项试错快。

图标写入 `data/icons/`，位图统一缩放为 **64×64 PNG**、按内容哈希命名，服务端对它下发 immutable 强缓存。背景图写入 `data/backgrounds/`，体积上限 **8MB**（`config.BACKGROUND_MAX_BYTES`），原样保存。

两者的共享范围不同：图标库是**全站共享**资源，所有登录用户可浏览、上传，删除仅管理员；背景图是**账号级**设置，但文件库同样全站共享——管理员上传，各账号挑选。

抓取侧的限制是防 SSRF 的硬约束，不是可调项：只允许 http/https、逐 IP 判断公网、重定向每跳复检且最多 3 跳；响应体积图标 512KB、页面 256KB，超时 8 秒。

## 核心特性

- **四种图标来源** — 优先级从高到低：图标库挑选（`/icons/<hash>.png`）、表单里直接粘贴图标地址（`icon` 字段，≤255 字符）、「自动获取」按卡片地址抓站点 favicon、都没有时显示标题首字母
- **落盘规则** — 统一缩放为 64×64 PNG，文件按内容哈希命名，同一图标重复抓取不会产生新文件，服务端下发强缓存
- **抓取接口** — `POST /api/icons/fetch`，body `{"url": "https://example.com"}`，返回 `{"icons": [{"icon": "/icons/ab12....png", "source": "https://example.com/favicon.ico"}]}`；入口是卡片编辑弹窗的「自动获取」或后台图标库的「一键补全」
- **候选与去重** — 解析页面声明的全部候选图标（`link rel=icon`、`apple-touch-icon`、`/favicon.ico` 等），去重后**最多返回 6 个**供挑选
- **SSRF 防护** — 只允许 http/https；解析域名后逐个 IP 判断是否公网，内网、回环、链路本地（含 `169.254.169.254`）全部拒绝；重定向手动跟随，每一跳都重新校验，最多 **3 跳**
- **抓取限额** — 图标响应 **512KB**、页面 **256KB**、超时 **8 秒**，像素数另有上限，避免超大图拖垮解码；启用 Redis 时按 IP 限流，默认每 IP 每小时 **30 次**（`NAVPANEL_ICON_FETCH_LIMIT`），超出返回 `429`
- **SVG 一律栅格化** — 抓取与上传的 SVG 都先转成 PNG 再落盘，不保存原始 SVG（SVG 可内嵌脚本，同源托管会变成存储型 XSS）
- **自动登记** — 抓取到的图标即时登记进图标库，分类「自动抓取」
- **一键补全** — `POST /api/icons/auto-fill`，body `{"limit": 12, "failed_ids": []}`；`limit` 为 1–50、默认 12，服务端按 4 路并发、每批 12 个处理；`failed_ids` 由前端回传上一轮失败的卡片 id，避免反复重试同一批；补全结果同样自动登记进图标库
- **图标库浏览** — `GET /api/icons/library` 返回 `{items:[{id, name, category, icon}]}`；分类为「自动抓取」「自定义」（上传时可选 / 填写），启动时自动收录 `/icons` 下尚未登记的历史缓存图标，支持按名称 / 分类搜索与复制地址，卡片表单里的「图标库」挑选器复用同一接口；所有登录用户可浏览、搜索、上传，删除仅管理员
- **上传** — `POST /api/icons/library`，multipart：`file`（必需）+ `name` / `category`（可选）；位图 **≤512KB**，超出返回 `413`，支持常见位图与 SVG
- **删除** — 单个 `DELETE /api/icons/library/{asset_id}`；批量 `POST /api/icons/library/delete`，`{ids:[...]}` 一次最多 **200** 个，返回 `{deleted}`；删除同时移除缓存文件，引用该图标的卡片回退为首字母而不报错
- **图标边框** — 卡片字段 `icon_bordered`：勾选后图标带浅色描边，适合白色 / 浅色 logo 在浅背景上看不清的情况；只影响渲染，不改变图标文件
- **背景图上传** — `POST /api/settings/background`，multipart `file`；位图 **≤8MB**，超出直接拒绝；保存到 `data/backgrounds/`，返回 `{"image": "/backgrounds/<文件名>"}`；**不接受 SVG**
- **账号级引用** — 设置字段 `background_image` / `background_opacity` / `background_enabled`；切换或清除背景只改账号引用，**不删除文件**
- **背景库管理（仅管理员）** — `GET /api/settings/backgrounds` 列出文件名、地址、大小、修改时间与 `used_by`（引用该图的账号数）；`DELETE /api/settings/backgrounds/{name}` 删文件并清空引用该图的账号背景，同时写审计 `background.delete`

## 使用场景

- **首次搭建批量补图标**：卡片只有地址没有图标时，用「一键补全」按批补，避免逐张卡片点「自动获取」
- **换掉抓不到的 favicon**：目标站点禁止外部抓取、超时或图标超限时，改从图标库挑选或直接粘贴外链地址
- **浅色 logo 看不清**：白色或浅色 logo 配浅色背景，勾选 `icon_bordered` 加描边，不用重做图片
- **团队统一外观**：管理员把品牌背景图上传到背景库，各账号在「⚙ 面板设置」里选用，不必每人各传一份
- **清理过期素材**：删图标前确认影响范围——图标删除会波及所有账号的卡片引用，背景删除前先看 `used_by`

## 快速上手

### 准备

服务已在跑，并拿到登录令牌（接口约定见[接口参考](/projects/navpanel/reference/01-api.html)）：

```bash
BASE=http://127.0.0.1:8000        # 换成自己的部署地址
TOKEN=<登录后拿到的 token>        # 请求头 Authorization: Bearer <token>
```

### 抓取图标候选

```bash
curl -fsS "$BASE/api/icons/fetch" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"url": "https://example.com"}'
```

返回的每个候选带 `icon` 与 `source`，挑中的 `icon` 路径直接填进卡片 `icon` 字段。

### 批量补全

```bash
curl -fsS "$BASE/api/icons/auto-fill" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"limit": 12, "failed_ids": []}'
```

上一篇结果里失败的卡片 id 放进 `failed_ids` 再跑一轮，避免重复打同一批。

### 上传图标与背景图

```bash
curl -fsS "$BASE/api/icons/library" \
  -H "Authorization: Bearer $TOKEN" \
  -F file=@./logo.png -F name=示例 -F category=自定义

curl -fsS "$BASE/api/settings/background" \
  -H "Authorization: Bearer $TOKEN" \
  -F file=@./bg.jpg
```

背景图返回 `{"image": "/backgrounds/<文件名>"}`，把它写进账号的 `background_image` 即生效。

## 配置

### 环境变量

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_ICON_FETCH_LIMIT` | `30` | 每 IP 每小时图标抓取上限，仅 Redis 启用时生效 |
| `NAVPANEL_ALLOW_PRIVATE_ICONS` | `0` | 是否允许抓内网图标（SSRF 防护总开关），保持 `0` |
| `config.BACKGROUND_MAX_BYTES` | 8MB | 背景图体积上限，定义在 `app/config.py` |

### 账号字段

| 字段 | 说明 |
| --- | --- |
| `icon` | 卡片图标地址，≤255 字符 |
| `icon_bordered` | 卡片图标是否带描边 |
| `background_image` | 空串=无背景；`/backgrounds/xxx`=本地上传；也允许 `http(s)` 外链 |
| `background_opacity` | 0–100，0 完全透明、100 完全显示 |
| `background_enabled` | 关闭后保留图片配置，只是不渲染 |

### 文件落盘与缓存

| 路径 | 内容 | 缓存策略 |
| --- | --- | --- |
| `data/icons/` | 图标 PNG，内容哈希命名 | 强缓存（immutable），URL 变化即新文件 |
| `data/backgrounds/` | 背景图原文件 | 长缓存，按文件名区分 |

- 服务端对 `/icons` 路径跳过 gzip（图片已压缩）；静态资源通过 `?v=<mtime>` 让长缓存随构建失效。
- 删除卡片**不会**回收图标文件：个人使用可忽略，量大时可另加清理任务。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>点「自动获取」一直失败？</h4>
    <p>先确认卡片地址能公网访问；目标站点可能禁止外部抓取、超时，或返回的图标超过体积限制。可改用图标库或手工粘贴图标地址。部署在无外网的环境时，抓取功能本身就不可用。</p>
  </div>
  <div class="faq-item">
    <h4>上传图标报 413？</h4>
    <p>图标上限 512KB，背景图上限 8MB。压缩后再传，或改用外链。</p>
  </div>
  <div class="faq-item">
    <h4>图标库删了图标，卡片变字母了？</h4>
    <p>这是预期行为：删除会移除缓存文件并让引用回退为首字母。重新挑选或抓取即可。</p>
  </div>
  <div class="faq-item">
    <h4>背景图设置了但看不到？</h4>
    <p>检查 <code>background_enabled</code> 是否为真、不透明度是否被调到 0、图片地址是否可访问；Docker 部署还要确认 <code>data/backgrounds</code> 在持久卷里。</p>
  </div>
  <div class="faq-item">
    <h4>能抓内网服务的 favicon 吗？</h4>
    <p>默认不能（SSRF 防护）。确有必要时设 <code>NAVPANEL_ALLOW_PRIVATE_ICONS=1</code> 并重启，但要清楚这会放开对内网地址的请求能力，只应在可信环境使用。</p>
  </div>
  <div class="faq-item">
    <h4>反向代理另配了缓存要注意什么？</h4>
    <p>不要缓存 <code>/api/*</code> 的鉴权响应；图标与背景图本身可以照常长缓存。</p>
  </div>
</div>