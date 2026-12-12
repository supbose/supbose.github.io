---
layout: DocLayout
sidebar: false
title: '面板设置'
tagline: '面板右上角设置弹窗：显示 / 访客 / 工具三标签页、四档卡片布局、双层访客开关与改密'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

面板设置弹窗由面板右上角「⚙ 面板设置」打开，按 **显示 / 访客 / 工具** 三个标签分页，底部固定「取消 / 保存」。它承载的是个人偏好与账号级开关：卡片布局、访客可见性、公开地址、页脚文案与改密。

保存是一次性提交：点「保存」后统一写 `PATCH /api/settings` 或 `PATCH /api/site`，立即生效，无需重启服务。切换标签不会丢失未保存的修改；脚本或接口调用时只传要改的字段，未传字段保持原值。

边界很清楚：站点信息（`public_mode`、`title`、`footer`）只有管理员能改，普通用户看不到「站点信息」分组。整页背景图、外观令牌、图标库、用户与数据库这类「全站 / 资源管理」项不在这个弹窗里，入口在后台 `/admin`。

## 核心特性

- **三标签一次提交** — 显示 / 访客 / 工具之间切换保留未保存改动，点「保存」后一次写入 `PATCH /api/settings` 或 `PATCH /api/site`，生效不需要重启
- **五项显示设置** — 搜索框显隐（`show_search`）、顶栏隐藏（`hide_topbar`）、弹窗样式（`card_popup_style`）、卡片布局（`card_layout`）、每行卡片数（`card_columns`）
- **四档卡片布局** — `center` 图标居中、`horizontal` 左图标右文字、`text` 纯文字、`split` 分栏；每行卡片数 `0` 自动或固定 `2`–`6`，移动端始终一行一张
- **访客双层开关** — 站点 `public_mode` 与该账号 `allow_guest` 同时为真，访客才看得到面板；管理员关总闸即全站关闭
- **环境变量强制** — 部署时设 `NAVPANEL_PUBLIC_MODE=0/1`，环境变量覆盖数据库值，界面开关置灰并提示去改 `.env`
- **地址校验两档** — `strict_public_url` 默认关闭（零 DNS，只拦内网 IP 字面量与 `localhost`），开启后并发解析域名，只放行 IP 全为公网的链接
- **页脚白名单 HTML** — 仅保留 `a`、`b`、`strong`、`i`、`em`、`span`、`br`、`small` 与 `a` 的 `href`、`title`、`target`，协议限 `http`、`https`、`mailto`、`tel`，其余标签、脚本、样式、图片、iframe 一律剔除
- **`{year}` 占位保留** — 页脚存原始文本（`footer_template`），响应同时给出已替换年份的 `footer`，设置面板回填不丢占位符
- **改密全端下线** — 提交 `POST /api/auth/password`（新密码至少 8 位）后旧令牌全部失效，包括当前设备，页面要求重新登录

## 使用场景

- **调面板观感**：图标居中 / 左图标右文字 / 纯文字 / 分栏四档切换，收紧每行卡片数，或隐藏顶栏做全屏导航墙——都只影响自己账号
- **对外发布只读导航**：管理员先开站点总开关，各账号再开自己的访客开关与 `public_slug`，拿到 `/u/<slug>` 只读地址
- **公网部署加一道校验**：内网地址不外泄之外，再开严格地址校验，挡住 DNS 指向内网的绕过
- **页脚挂运维信息**：用受限 HTML 写版权 + 服务状态链接，`{year}` 自动跟年份
- **应急关停访客**：在 `.env` 里设 `NAVPANEL_PUBLIC_MODE=0` 并重启，界面开关置灰，全站访客视图关闭
- **自助改密**：账号本人在「账号安全 → 修改密码」换口令，不必找管理员重置

## 快速上手

### 调整显示

1. 面板右上角点「⚙ 面板设置」，停在 **显示** 页。
2. 按需关掉搜索框（`/` 快捷键同时失效）、隐藏顶栏、选弹窗样式与卡片布局、设每行卡片数。
3. 点「保存」，页面按新值立即重绘。

### 发布访客视图（两步开关）

1. 管理员：**访客 → 站点信息 → 允许未登录访客访问**（`public_mode`）打开并保存。
2. 账号本人：**访客 → 允许未登录访客查看面板**（`allow_guest`，默认已开）保持打开，确认或填写「我的公开导航地址」（`public_slug`）。
3. 用 `http://<你的域名>/u/<slug>` 验证；公开视图不输出内网地址，私网 `url` 置空。

### 只改一个字段

接口调用时 body 只放要改的字段，其余字段保持原值：

```bash
curl -X PATCH http://127.0.0.1:8000/api/settings \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"card_layout": "text", "card_columns": 4}'
```

### 修改密码

**工具 → 账号安全 → 修改密码**：填当前密码、新密码（至少 8 位）、确认新密码，提交 `POST /api/auth/password`。成功后所有旧令牌失效，包括当前设备，页面会要求重新登录。

## 配置

### 显示项

| 设置项 | 字段 | 说明 |
| --- | --- | --- |
| 在内容区正上方显示搜索框 | `show_search` | 关闭后属主与访客视图都隐藏搜索框；`/` 快捷键同时失效 |
| 隐藏顶部标题栏 | `hide_topbar` | 隐藏后右上角保留悬浮「⚙」，点击临时展开顶栏 |
| 卡片弹窗样式 | `card_popup_style` | `Modal 弹窗`（居中）或 `Drawer 抽屉`（右侧滑出） |
| 卡片布局 | `card_layout` | `center` 图标居中 / `horizontal` 左图标右文字 / `text` 纯文字 / `split` 分栏 |
| 每行卡片数 | `card_columns` | `0` 自动，或固定 `2`–`6`；移动端始终一行一张 |

四档布局的取舍：图标居中把图标放上、标题居中、描述在下，适合图标为主的导航墙；左图标右文字是横向卡片，标题在上、描述在下，信息密度更高；纯文字只显示标题，适合文字型入口；分栏把卡片区域分成多栏排布，适合分组内条目较多的场景。设置保存在账号上（`users` 表对应列），访问者看到的是面板主人的设置，访客不会覆盖属主选择。

### 访客项

| 设置项 | 字段 | 范围 | 说明 |
| --- | --- | --- | --- |
| 允许未登录访客查看面板 | `allow_guest` | 账号级 | 默认开启；仍需站点总开关打开，访客才看得到 |
| 严格校验访客卡片地址 | `strict_public_url` | 账号级 | 默认关闭；开启后解析域名，只放行 IP 全为公网的链接 |
| 我的公开导航地址 | `public_slug` | 账号级 | 3–32 位小写字母、数字、`_`、`-`，首尾为字母或数字；留空随机生成 |
| 允许未登录访客访问 | `public_mode` | 站点级（管理员） | 全站总开关，默认关闭 |
| 网站标题 | `title` | 站点级（管理员） | ≤64 字；留空则不显示标题 |
| 底部版权信息 | `footer` | 站点级（管理员） | ≤500 字，支持受限 HTML，可用 `{year}` 占位当前年份 |

两层开关的判定关系：

```text
访客能看到某个账号的面板 = 站点 public_mode 为真 AND 该账号 allow_guest 为真
```

- 站点开关是「总闸」，账号开关是「个人闸」：管理员关掉总闸，所有账号的访客视图一起关闭。
- 若部署时显式设置了 `NAVPANEL_PUBLIC_MODE=0/1`，环境变量强制覆盖数据库值，界面开关置灰并提示去改 `.env`（需要重启）。
- 公开地址不等于私密链接：知道 `/u/<slug>` 的人在开关打开时就能只读浏览，请勿在 slug 中放敏感信息。

### 地址校验两档

| 模式 | 是否做 DNS | 拦截范围 | 首屏开销 |
| --- | --- | --- | --- |
| 简化（默认） | 否 | 内网 / 回环 IP 字面量、`localhost` 及 `*.localhost` | 零解析，最快 |
| 严格 | 是 | 域名解析后所有 IP 必须都是公网地址，能挡 DNS 指向内网的绕过 | 多一次并发解析 |

两种模式都不向访客输出 `lan_url`；`url` 若填的是私网地址，公开视图同样置空。数据处理细节见 [访客、共享与用户管理](/projects/navpanel/guide/05-visitors-and-sharing.html) 与 [安全设计](/projects/navpanel/reference/05-security.html)。

### 页脚 HTML 白名单

页脚允许少量排版标签，由服务端清洗后才输出：

- 允许标签：`a`、`b`、`strong`、`i`、`em`、`span`、`br`、`small`
- 允许属性：`a` 的 `href`、`title`、`target`
- 允许协议：`http`、`https`、`mailto`、`tel`
- 其余标签、脚本、样式、图片、iframe 一律剔除

```html
© {year} 运维组 · <a href="https://example.com/status" target="_blank">服务状态</a>
```

### 不在这个弹窗里的设置

有些配置放在后台管理页（`/admin`），因为它们属于「全站 / 资源管理」而非个人偏好：

| 功能 | 入口 | 谁能改 |
| --- | --- | --- |
| 整页背景图（上传、选择、不透明度、开关） | 后台「背景图片」 | 上传 / 删除仅管理员；选择与开关所有登录用户 |
| 外观令牌（颜色、字号、圆角、透明度） | 后台「外观令牌」 | 仅管理员 |
| 默认明暗主题 | 后台「外观令牌」/ 站点设置 | 仅管理员 |
| 图标库 | 后台「图标库」 | 浏览 / 上传所有登录用户；删除仅管理员 |
| 用户、用户组、审计、数据库 | 后台对应模块 | 仅管理员 |

背景图与外观令牌详见 [后台管理台](/projects/navpanel/guide/08-admin-console.html)，背景图本身也见 [图标与背景图](/projects/navpanel/guide/07-icons-and-backgrounds.html)。

### 设置如何生效

- 个人设置写 `users` 表，`PATCH /api/settings` 成功后清掉该用户缓存，下次请求立即拿到新值。
- 站点设置写 `site_settings` 单行表（id=1），改后首页渲染缓存与公开面板缓存一起失效；标题与主题注入到首页、后台页、数据库页的 `<head>`。
- 明暗主题优先级：**个人浏览器偏好 > 站点默认主题**；个人切换只写 localStorage，不影响他人。
- 主题令牌只接受 `--` 开头的合法 CSS 变量名、每套最多 100 项、值长度 ≤100 且不含 `<>{};\`，其余静默丢弃。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>保存后站点标题 / 页脚没变化？</h4>
    <p>站点项（<code>public_mode</code>、<code>title</code>、<code>footer</code>）只有管理员能改，普通用户在弹窗里看不到「站点信息」分组。若已是管理员仍无变化，检查是否被 <code>NAVPANEL_PUBLIC_MODE</code> 强制覆盖——此时开关置灰，只能改 <code>.env</code> 后重启。</p>
  </div>
  <div class="faq-item">
    <h4>访客开关打开了，别人还是看不到面板？</h4>
    <p>按三层排查：站点总开关 <code>public_mode</code>、该账号 <code>allow_guest</code>、是否设了 <code>NAVPANEL_PUBLIC_MODE=0</code>。三者都满足时，公开地址 <code>/u/&lt;slug&gt;</code> 才可匿名只读访问。</p>
  </div>
  <div class="faq-item">
    <h4>隐藏顶栏后进不了设置？</h4>
    <p>不会。隐藏顶栏时右上角保留悬浮「⚙」，点击即临时展开顶栏，可继续操作或恢复显示。</p>
  </div>
  <div class="faq-item">
    <h4>改密后其他设备要重新登录吗？</h4>
    <p>需要，而且包括当前设备：改密使 <code>users.token_version</code> 自增，所有旧令牌立即失效，页面会要求用新口令重新登录。</p>
  </div>
  <div class="faq-item">
    <h4>页脚里加的样式和图片为什么被去掉了？</h4>
    <p>页脚走白名单清洗，只保留 <code>a</code>、<code>b</code>、<code>strong</code>、<code>i</code>、<code>em</code>、<code>span</code>、<code>br</code>、<code>small</code> 与 <code>a</code> 的 <code>href</code>/<code>title</code>/<code>target</code>，协议限 <code>http</code>/<code>https</code>/<code>mailto</code>/<code>tel</code>。样式、脚本、图片、iframe 都会被剔除。</p>
  </div>
  <div class="faq-item">
    <h4>每行卡片数设成 6，为什么手机上还是一张一行？</h4>
    <p>移动端固定一行一张，<code>card_columns</code> 只影响桌面宽度下的排布；<code>0</code> 表示按屏幕宽度自动计算。</p>
  </div>
</div>