---
layout: DocLayout
sidebar: false
title: '限制与错误'
tagline: '字段与文件上限、限流阈值、状态码与常见错误处理'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 的数值上限、状态码与已知限制分散在 Pydantic 模型、上传校验与中间件里，按字段、文件、限流、状态码、指标、边界六组集中成可对照的表，开发与排障时直接查数。

上限的判定位置：字段级由 schema 校验（`schemas.*In`，返回 `422`），文件级由上传与抓取逻辑判定（超限 `413` 或直接拒绝），限流由进程内滑动窗口加可选 Redis 承担。状态码沿用 FastAPI 默认语义，业务层只在防枚举、限流等场景做固定化处理。

表格里的数值对应当前实现；接口字段与请求体细节见[接口参考](/projects/navpanel/reference/01-api.html)，表结构见[数据模型](/projects/navpanel/reference/03-data-model.html)。

## 核心特性

- **字段上限集中在 schema** — 卡片标题 1–60、`url`/`lan_url` 2048、`description` 200、`slug` 3–32，越界一律 `422`
- **文件上限分两档** — 上传类（图标 512KB、背景图 8MB）超限 `413`；抓取类另设体积上限（单张图标 512KB、页面 256KB）
- **批量操作有硬顶** — 图标批删 200 个、卡片排序 500 个 id、书签导入 2000 条 / 100 组、配置导入 5MB
- **限流分应用层与反代层** — 登录失败 15 分钟 10 次（进程内始终生效），图标抓取每 IP 每小时 30 次（需 Redis），Nginx 再叠一层
- **状态码语义固定** — `404` 兼作防枚举，`429` 对应登录锁定与图标超限，`304` 只用于页面 ETag
- **指标可直接抓取** — `GET /api/metrics` 输出 Prometheus 文本，含 5 类指标，标签用路由模板

## 字段长度

| 对象 | 字段 | 上限 | 来源 |
| --- | --- | --- | --- |
| 用户 | `username` | 64；仅字母/数字/`_`/`-` | `schemas.UserCreateIn` |
| 用户 | 口令 | 8–128 | `PasswordChangeIn` / `UserCreateIn` |
| 用户 | `slug` | 3–32；小写字母/数字/`_`/`-`，首尾字母或数字 | `slug.SLUG_RE` |
| 分组 | `title` | 接口 1–60；数据库列 120 | `GroupIn` / `models.Group` |
| 卡片 | `title` | 1–60 | `ItemIn` |
| 卡片 | `url` / `lan_url` | 2048 | `ItemIn` |
| 卡片 | `description` | 200 | `ItemIn` |
| 卡片 | `icon` | 255 | `ItemIn` |
| 卡片 | `tags` | 500；最多 10 个 | `ItemIn._clean_tags` |
| 用户组 | `name` | 1–60 | `UserGroupCreateIn` |
| 站点 | `title` | 64 | `SiteSettingsUpdate` |
| 站点 | `footer` | 500 | `SiteSettingsUpdate` |
| 设置 | `background_image` | 500 | `SettingsUpdate` |

## 文件与批量上限

| 项 | 上限 | 说明 |
| --- | --- | --- |
| 图标上传 | 512KB | 超限 `413` |
| 背景图上传 | 8MB | 位图；拒收 SVG |
| 图标抓取：图标 | 512KB | 单张 |
| 图标抓取：页面 | 256KB | 用于解析候选图标 |
| 图标候选 | 6 个 | 去重后返回 |
| 一键补全 | `limit` 1–50，默认 12 | 4 路并发，每批 12 |
| 图标批量删除 | 200 个 | `ids` 长度上限 |
| 卡片排序 | 500 个 id | `ReorderIn` |
| 书签导入 | 2000 条 / 100 组 | 超出报错 |
| 配置导入 | 5MB / 2000 条 / 100 组 | `config_transfer` |
| 审计详情 | 500 字符 | 截断存储 |

## 限流阈值

| 项 | 阈值 | 生效条件 |
| --- | --- | --- |
| 登录失败 | 15 分钟 10 次（IP + 用户名） | 进程内始终生效；Redis 启用时双写 |
| 图标抓取 | 每 IP 每小时 30 次 | Redis 启用时 |
| Nginx 登录 | 10 次/分钟，burst 5 | 使用示例配置时 |
| Nginx 图标 | 60 次/分钟，burst 20 | 同上 |

## 状态码语义

| 状态码 | 典型场景 |
| --- | --- |
| `400` | 地址不合法、slug 保留字、目标分组不属于当前账号、配置版本不支持 |
| `401` | 未登录、令牌过期、令牌版本不匹配（改密/吊销后） |
| `403` | 非管理员访问管理接口；预览令牌尝试写操作 |
| `404` | 资源不存在；`/api/panels/{slug}` 统一防枚举；访客关闭时的公开面板 |
| `409` | 用户名/slug/组名重复 |
| `413` | 图标 >512KB、背景 >8MB |
| `422` | 字段长度/枚举值校验失败（Pydantic） |
| `429` | 登录锁定、图标抓取超限 |
| `500` | 未预期异常（服务端会记日志并计入指标） |
| `304` | 首页/后台页 ETag 命中 |

## 可观测性指标

`GET /api/metrics` 输出 Prometheus 文本（`text/plain; version=0.0.4`）：

| 指标 | 类型 | 含义 |
| --- | --- | --- |
| `navpanel_http_requests_total{method,path,status}` | counter | 请求量；`path` 为路由模板 |
| `navpanel_http_request_duration_seconds_bucket/sum/count` | histogram | 耗时，桶 5ms–10s，含 `+Inf` |
| `navpanel_redis_degraded_total{action}` | counter | Redis 运行期降级次数，不受日志节流影响 |
| `navpanel_uptime_seconds` | gauge | 进程运行秒数 |
| `navpanel_build_info{version,database,redis}` | gauge | 版本、方言、Redis 开关 |

常用 PromQL：

```promql
# 5xx 比例
sum(rate(navpanel_http_requests_total{status=~"5.."}[5m]))
  / sum(rate(navpanel_http_requests_total[5m]))

# P95 延迟
histogram_quantile(0.95,
  sum by (le) (rate(navpanel_http_request_duration_seconds_bucket[5m])))

# Redis 降级速率
rate(navpanel_redis_degraded_total[5m])
```

指标是**进程内**累积，多 worker 各一份，需要监控侧聚合；重启后归零。

## 已知限制

### 功能边界

- **页内弹窗（iframe）**：依赖目标站点的 `X-Frame-Options` / CSP；被拒绝时只能新窗口打开。彻底解决需要反向代理并改写响应头。
- **访客只输出默认面板**：不支持 `?username=` 枚举账号；也没有“访客口令/分享链接有效期”这类细分控制。
- **无公开注册**：账号只能由管理员创建。
- **配置导入是合并**：不删除现有分组/卡片，不支持“导入后与文件完全一致”的覆盖式恢复。
- **配置不含图标二进制与访问计数**：换机后图标文件需单独拷贝。
- **标签**是逗号分隔短文本，不建独立表，不参与书签导出。
- **访问次数**只累计总数，不记录时间/IP；最近访问顺序由浏览器本地维护。
- **书签导出**只覆盖分组与链接，不含置顶/标签等完整字段（用配置导出）。

### 未实现

按 Sun-Panel 1.7.x 能力面列的下一步：系统状态（CPU/内存/磁盘）、Docker 管理、多语言、OpenAPI token。已实现：图标库与背景图管理、书签批量导入导出、完整配置导入导出、`/api/metrics`、标签/置顶/访问计数、HSTS 应用侧兜底、可选日志轮转。

### 运行边界

- **JWT 无状态**：未启用 Redis 时，登出无法让旧令牌立即失效，只能等过期或改密/吊销全部设备；
- **SQLite 并发写**：锁粒度是库级，不适合大量并发写；多进程/高并发请切 MySQL/PostgreSQL；
- **指标多进程**：每个 worker 各一份，需要聚合；重启归零；
- **HSTS**：不提供 `preload`；`includeSubDomains` 需确认所有子域都支持 HTTPS；
- **图标去重**：靠内容哈希，删除卡片不回收图标文件；量大需另加清理任务；
- **旧备份兼容**：升级前生成的快照缺新列，不能直接导入/回滚，需先补列或用同版本旧代码恢复（见 [数据模型](/projects/navpanel/reference/03-data-model.html)）。

## 常见错误与处理

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| 登录返回 401 | 口令错、账号被禁用、令牌过期 | 核对口令；管理员检查 `is_active`；重新登录 |
| 登录返回 429 | 同 IP+账号 15 分钟内失败 10 次 | 等待窗口过期；换账号；清 Redis 对应键（若启用） |
| 改密后立刻 401 | 预期行为：旧令牌全部失效 | 用新口令重新登录 |
| 保存设置返回 422 | 字段超长或枚举值非法 | 对照字段长度一节的上限 |
| 上传图标 413 | 超过 512KB | 压缩或换图 |
| 图标抓取 429 | 超过每 IP 每小时配额 | 等待或调大 `NAVPANEL_ICON_FETCH_LIMIT`（需 Redis） |
| 组名保存 409 | 用户组重名 | 换组名 |
| slug 保存 409 | 地址被当前或历史账号占用 | 换一个 slug |
| `/api/panels/x` 恒 404 | 未授权、账号不存在或已禁用 | 确认登录身份、slug、`allow_guest` 与站点开关 |
| 公开面板 404 | 站点 `public_mode` 关闭或账号 `allow_guest` 关闭 | 打开两层开关 |
| 数据库导入提示缺列 | 快照来自旧版本 | 补列或用同版本旧代码恢复 |
| 转换后数据没变 | 只写了目标库，当前进程仍连原库 | 按提示改 `NAVPANEL_DATABASE_URL` 并重启 |
| 预览页能读不能写 | 预览令牌强制只读 | 正常行为，去正式页面操作 |
| `/api/metrics` 401 | 未配置静态 token 且 JWT 过期 | 配 `NAVPANEL_METRICS_TOKEN` 或重新登录 |

更多启动/部署类问题见[故障排查](/projects/navpanel/dev/04-troubleshooting.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>上限是精确值还是约数？</h4>
    <p>都是精确值：字段上限由 schema 校验，文件上限由上传与抓取逻辑按字节与像素判定。撞上限时的返回码分得清——字段超长 `422`，文件超限 `413`，配额超限 `429`。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 <code>/api/panels/x</code> 永远 404，而不是 401 或 403？</h4>
    <p>这是防枚举设计：所有失败路径统一返回 <code>404 {"detail":"面板不可用"}</code>，不区分“不存在 / 无权限 / 已禁用”。排障时别只看状态码，要连同登录身份、slug、<code>allow_guest</code> 与站点开关一起核对。</p>
  </div>
  <div class="faq-item">
    <h4>多 worker 时指标要不要担心不准？</h4>
    <p>指标在进程内累加，每个 worker 各一份、重启归零。按实例聚合（<code>sum by (instance)</code>）再算速率与分位数即可；不要直接把单个 worker 的值当全局值。</p>
  </div>
  <div class="faq-item">
    <h4>为什么日志里看到 <code>500</code> 但接口返回体是空的？</h4>
    <p><code>500</code> 表示未预期异常，服务端记日志并计入指标，不向客户端暴露堆栈；定位要靠日志和 <code>navpanel_http_requests_total{status="500"}</code> 的增量。</p>
  </div>
  <div class="faq-item">
    <h4>旧备份导入报“缺列”，能强行导入吗？</h4>
    <p>不能。恢复流程会校验快照列结构，缺新列（如 <code>groups.login_required</code>）会被拒绝。做法只有两种：用同版本旧代码恢复，或手工补列后重试。</p>
  </div>
</div>