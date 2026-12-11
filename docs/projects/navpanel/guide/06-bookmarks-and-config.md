---
layout: DocLayout
sidebar: false
title: '书签与配置迁移'
tagline: '书签四类格式与 navpanel-config v1 配置导入导出：合并语义、2000 条与 100 组上限'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

后台管理页提供两套迁移工具，解决的是不同问题：**书签导入 / 导出**面向「从浏览器搬家」与「导出给浏览器」，文件是浏览器书签 HTML、OPML 或面板 JSON，只关心「分组 + 链接 + 标题」；**配置导入 / 导出**面向 NavPanel 之间的迁移与版本留档，文件是版本化的 `navpanel-config` JSON，含分组属性与卡片全部可编辑字段。

两者都是**合并**语义：只新增，不覆盖、不删除现有数据。想把面板恢复到「和文件完全一致」，需要先手动清理，或走数据库回滚（见 [数据库管理页](/projects/navpanel/guide/09-database-console.html)）。

配置格式当前只有 `version: 1`，导入时 `format` 必须为 `navpanel-config` 且 `version` 必须等于当前支持版本。

## 核心特性

- **书签四类格式** — Netscape 书签 HTML（内容含 `<html` / `<dl` / `<!doctype netscape`）、OPML（含 `<opml` / `<?xml`）、面板 JSON（以 `{` 开头且非浏览器 Bookmarks 结构）、浏览器原始 `Bookmarks`（JSON 且符合 Chrome/Edge 结构，无扩展名也能按内容识别）
- **先预览再写入** — `POST /api/bookmarks/preview` 只读解析，返回格式、分组数、卡片数、总数、跳过数与分组名，不写库；确认后 `POST /api/bookmarks/import`
- **同名分组复用** — 文件里的文件夹路径映射为分组名，同名分组复用不重复创建；指定目标分组 `group_id` 时忽略文件分组结构，所有卡片进入该组
- **按 URL 去重** — 同一账号下已存在相同 `url` 的卡片跳过并计入 `duplicates`，因此可重复执行，第二次导入同一文件绝大多数条目会被跳过
- **导入清洗** — 只保留 http/https 地址，其他协议与空地址计入 `skipped`；标题截断到 60 字、描述截断到 200 字、地址截断到 2048 字符
- **单次上限** — 2000 条书签、100 个分组，超出直接报错
- **导出三种格式** — `GET /api/bookmarks/export?format=html|opml|json`，默认 HTML；覆盖当前账号全部分组与卡片，标签不参与书签导出
- **配置 v1 结构** — 分组带标题、`login_required`、排序，卡片带地址、内网地址、描述、图标地址、打开方式、图标边框、仅登录可见、置顶、标签，未分组卡片放在 `loose_items`
- **配置里没有的** — 访问次数、图标二进制内容、账号、用户组、站点设置都不导出；图标文件需单独备份 `data/icons/`
- **审计留痕** — `bookmarks.import`（格式、新建分组数、卡片数、重复数）、`bookmarks.export`、`config.import`

## 使用场景

- **从浏览器搬几百个书签**：导出 Chrome / Edge / Firefox 书签文件，预览后合并进 NavPanel，同名分组自动归位
- **面板换实例**：配置导出 → 另一个实例配置导入，组属性、置顶、标签、内网地址都保留
- **定期留档**：把配置导出纳入备份，保留「组属性 + 卡片全部字段」的版本快照
- **给浏览器留一份可导入的备份**：书签导出成 Netscape HTML，Chrome / Edge / Firefox 可直接导入
- **整库迁移、换数据库方言**：这类需求走数据库管理页的转换或备份，不走书签 / 配置工具

## 快速上手

### 导入书签（先预览再写入）

1. 后台「书签导入 / 导出」→「导入书签」→「浏览本地文件」，或在文件选择器里切到「所有文件」，选中 Chrome/Edge 用户目录下**无扩展名**的 `Bookmarks` 文件。
2. 只读预览：`POST /api/bookmarks/preview` 返回格式、分组数、卡片数、总数、跳过数与分组名，核对无误再继续。
3. 确认导入：`POST /api/bookmarks/import`，可选指定目标分组 `group_id`。

不支持 Firefox 的 `places.sqlite`（SQLite 二进制，且浏览器会锁库）；网页也无法直接读取浏览器内置书签，这是浏览器安全限制。用浏览器「导出书签」生成的文件最稳妥。

### 导出书签

```bash
# 默认 HTML；format 可取 html / opml / json
curl 'http://127.0.0.1:8000/api/bookmarks/export?format=html' \
  -H "Authorization: Bearer $TOKEN" -o bookmarks.html
curl 'http://127.0.0.1:8000/api/bookmarks/export?format=opml' \
  -H "Authorization: Bearer $TOKEN" -o bookmarks.opml
```

### 迁移到另一个实例

1. 源实例 `GET /api/config/export`，得到 `navpanel-config-YYYY-MM-DD.json`。
2. 目标实例先 `POST /api/config/preview` 只读解析，校验 `format` 与 `version`。
3. `POST /api/config/import` 合并写入；再把 `data/icons/` 一并拷到新实例，否则图标地址指向旧实例的 `/icons/...`。

## 配置

### 格式识别

| 格式 | 识别方式 | 说明 |
| --- | --- | --- |
| Netscape 书签 HTML | 内容含 `<html` / `<dl` / `<!doctype netscape` | Chrome、Edge、Firefox 导出的书签文件 |
| OPML | 内容含 `<opml` / `<?xml` | 部分阅读器、RSS 工具导出的订阅列表 |
| 面板 JSON | 内容以 `{` 开头且非浏览器 Bookmarks 结构 | 本系统导出的面板 JSON |
| 浏览器原始 `Bookmarks` | JSON 且符合 Chrome/Edge 结构 | 无扩展名文件也能按内容识别 |

### 导入规则

| 规则 | 行为 |
| --- | --- |
| 分组映射 | 文件夹路径映射为分组名，同名分组复用 |
| 去重 | 同账号下相同 `url` 跳过，计入 `duplicates` |
| 协议 | 只留 http/https，其他协议与空地址计入 `skipped` |
| 长度截断 | 标题 60 字、描述 200 字、地址 2048 字符 |
| 单次上限 | 2000 条书签、100 个分组，超出直接报错 |
| 指定 `group_id` | 忽略文件分组结构，所有卡片进入该组 |

### 导出格式

| 格式 | 用途 |
| --- | --- |
| `html` | Netscape Bookmark File，可被 Chrome/Edge/Firefox 直接导入 |
| `opml` | 通用大纲格式，适合阅读器或跨工具交换 |
| `json` | 面板 JSON，可再导入本系统 |

### `navpanel-config` v1 结构

`GET /api/config/export` 生成 `navpanel-config-YYYY-MM-DD.json`：

```json
{
  "format": "navpanel-config",
  "version": 1,
  "groups": [
    {
      "title": "常用",
      "login_required": false,
      "sort": 0,
      "items": [
        {
          "title": "GitHub",
          "url": "https://github.com",
          "lan_url": "",
          "description": "代码托管",
          "icon": "/icons/xxxxxxxx.png",
          "open_method": "new",
          "icon_bordered": false,
          "login_required": false,
          "pinned": true,
          "tags": "工作,常用"
        }
      ]
    }
  ],
  "loose_items": []
}
```

导入侧对应 `POST /api/config/preview`（只读校验）与 `POST /api/config/import`（写入）：

| 项 | 行为 |
| --- | --- |
| `format` | 必须为 `navpanel-config` |
| `version` | 必须等于当前支持版本（目前为 `1`），否则提示「暂不支持配置版本」 |
| 分组 | 同名分组复用（标题匹配），不新建重复组 |
| 卡片 | 同链接跳过并计入 `duplicates`；置顶、标签、打开方式、内网地址等字段原样保留 |
| 现有数据 | 不覆盖、不删除 |

### 场景选择

| 场景 | 选择 |
| --- | --- |
| 从 Chrome 搬几百个书签到 NavPanel | 书签导入 |
| 把 NavPanel 的面板给另一个实例 | 配置导出 → 配置导入 |
| 定期留档（组属性 + 卡片全部字段） | 配置导出，纳入备份 |
| 给浏览器留一份可导入的备份 | 书签导出（HTML） |
| 整库迁移、换数据库方言 | 数据库管理页的转换或备份 |

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>导入后卡片都在「未分组」？</h4>
    <p>文件本身没有文件夹结构（例如扁平 HTML / JSON），或导入时指定了 <code>group_id</code> 覆盖了原结构。可先不指定分组再导入一次。</p>
  </div>
  <div class="faq-item">
    <h4>提示「文件里没有可导入的书签」？</h4>
    <p>通常是非 http/https 地址（如 <code>javascript:</code>、<code>file://</code>、<code>chrome://</code>），或文件格式未被识别。用浏览器「导出书签」生成的文件最稳妥。</p>
  </div>
  <div class="faq-item">
    <h4>重复导入会不会产生重复卡片？</h4>
    <p>不会。同账号下 URL 相同即跳过；但若两张卡片本来就 URL 不同、标题相同，会各自保留。</p>
  </div>
  <div class="faq-item">
    <h4>导出的配置能直接恢复到旧版本吗？</h4>
    <p>配置版本目前只有 <code>1</code>，跨大版本导入前先确认 <code>version</code> 字段；数据库回滚的兼容性要求更严格，见 <a href="/projects/navpanel/deploy/04-upgrade-backup-rollback.html">升级、备份与回滚</a>。</p>
  </div>
  <div class="faq-item">
    <h4>换机后图标全挂了？</h4>
    <p>配置文件不含图标二进制与访问计数，<code>icon</code> 里是旧实例的 <code>/icons/...</code> 地址。把 <code>data/icons/</code> 一并拷贝过去即可，必要时在图标库跑一次「一键补全」。</p>
  </div>
  <div class="faq-item">
    <h4>标签在哪一层？</h4>
    <p>标签是逗号分隔的短文本，不建独立表，也不参与书签导出；只在完整配置（<code>navpanel-config</code> 的 <code>tags</code> 字段）里保留。</p>
  </div>
</div>