---
layout: DocLayout
sidebar: false
title: '安全与限制'
tagline: '回环+无认证前提、Host/Origin 防护、路径白名单、代理语义与已知限制'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲后端服务的安全边界与已知限制。核心结论先说在前面：**后端无认证、仅监听回环地址，这是安全模型的前提**，一旦破坏（暴露到局域网/公网或代理转发），任何能访问该端口的程序都可调用全部接口。接口清单见[HTTP 接口参考](/projects/qsm/reference/01-api.html)。

## 核心特性

### 安全模型

- **只监听回环**：默认 `127.0.0.1:52341`，不对外网卡绑定。
- **无认证**：没有口令/令牌，任何本机进程都能调用全部 HTTP 接口。
- **Host 白名单**：全局 `before_request` 校验，防 DNS rebinding。
- **Origin 防护**：正则白名单只放行 localhost 系与 tauri origin，挡浏览器跨站 CSRF；CORS 头只管读响应，真正的闸门是 `guard_origin`。
- **路径白名单**：所有文件操作（下载根 / 缓存 / 目标目录 / 转码产物）都走白名单校验。
- **代理隔离**：启动期清空系统代理环境变量并置 `NO_PROXY=*`，仅 `QSM_PROXY` 显式生效。
- **自定义源是代码执行**：导入的 .py/.js 在服务端以本机权限运行，只导入可信来源。

### 已知限制

- 音质档位由服务端裁剪并校验实际码率，超限丢弃；无货时阶梯降级并打 `quality_fallback` 标记。
- PyInstaller onefile 冷启动首次解压可达数秒，客户端就绪等待默认 20s、冒烟测试轮询上限 120s。
- 下载条目必须原样回传（依赖源内标识字段）。
- 缓存有容量与 TTL 双重上限，超限按最旧优先清理（下载中的 `.part` 不参与）。
- 洛雪 .js 源依赖 PATH 上的 `node`，缺失时 .js 源导入报错，其余功能不受影响。

## 使用场景

- **本机程序调用**：直接 curl/REST，无需认证，但要确保不被本机恶意进程滥用。
- **浏览器页面调用**：会被 Origin 白名单挡下（除非来自允许的 localhost/tauri origin）。
- **服务化部署**：NSSM 以 SYSTEM 账户常驻时，更要确认端口未对外暴露。

## 快速上手

```bash
# 确认只监听回环（应显示 127.0.0.1:52341，而非 0.0.0.0）
netstat -ano | findstr :52341

# 验证 Origin 防护：带外部 Origin 的请求应被拒绝
curl -i -X POST http://127.0.0.1:52341/api/search \
  -H "Origin: https://evil.example" -H "Content-Type: application/json" \
  -d '{"keyword":"x"}'
```

验证：netstat 显示回环绑定；带外部 Origin 的请求返回拒绝/空，正常本机调用不受影响。

## 配置

| 相关项 | 默认值 | 安全含义 |
| --- | --- | --- |
| 监听地址 | `127.0.0.1` | 改绑 `0.0.0.0` 会破坏安全前提，不要这样做 |
| `QSM_PROXY` | 空 | 唯一生效的代理；其余系统代理被清空 |
| 洛雪 worker | PATH 上的 `node` | .js 源以子进程隔离，段错误/OOM 可自动重启 |

## 三层请求防护的具体分工

后端没有认证，靠三道防护把"谁能调用"约束在本机浏览器/客户端范围内。它们各管一层，缺一不可：

| 防护 | 检查对象 | 挡住什么 | 挡不住什么 |
| --- | --- | --- | --- |
| 仅绑回环 | 监听地址 `127.0.0.1` | 外部主机直接连端口 | 本机进程；端口转发/代理暴露 |
| Host 白名单 | `Host` 请求头 | DNS rebinding（恶意域名解析到 127.0.0.1 时 Host 是攻击域名） | 本机进程伪造合法 Host |
| Origin 闸门 | `Origin` 请求头 | 浏览器跨站写请求（CSRF）：带 `Origin` 且不匹配正则 → 403 | 不发 Origin 的原生 HTTP 客户端（Tauri 桌面端设计上就不发） |

关键区分：**CORS 响应头只管"浏览器能否读响应"，真正的写防护是 `guard_origin`**。很多人看到 CORS 头就以为有鉴权，其实 curl 带个假 Host 照样能调——因为无认证模型下"本机进程可调用"是设计前提，不是漏洞。

## 路径白名单的判定方式

`/api/local-file`（读）、`DELETE /api/local-file`（删）、`/api/open-folder`（定位）共用一套白名单：

```text
请求 path
   │
   ├─ Path(raw).expanduser().resolve()   ← 解析 ~ 与符号链接
   │
   ├─ _path_allowed / _in_allowed_roots  ← resolve + relative_to 判包含关系
   │     允许的根：下载根目录 / 缓存目录 / 用户配置的目标目录
   │
   ├─ 不在白名单 → 403 "路径不在允许的目录内"
   ├─ 不是文件 → 404 "文件不存在（可能已被移动或删除）"
   └─ 是文件 → 下发 / 删除 / 在资源管理器定位
```

- `resolve()` 把符号链接与 `..` 都展开后再判包含关系，所以"看起来在白名单内但实际指向外部"的穿越会被挡下
- 删除接口判定不含会话源（`_in_allowed_roots`）——可删的都是服务自己产出的文件，必然在白名单内
- Session 0 服务模式下 `/api/open-folder` 不直接以 SYSTEM 弹桌面，而是**入队等客户端 `claim` 认领**

## 代理语义：为什么只认 QSM_PROXY

启动期会强制清空 `http_proxy`/`https_proxy`/`ALL_PROXY` 等系统代理变量并置 `NO_PROXY=*`。原因：不可达的代理会让**所有音乐源静默失败**（请求走代理超时，表现像"源全挂了"），排查成本极高。需要代理时只设 `QSM_PROXY`，语义唯一、可控。

## 已知限制清单

| 限制 | 表现 | 规避 |
| --- | --- | --- |
| 无认证 + 仅回环 | 本机任何进程可调用全部接口 | 不要暴露端口；不信任的本机程序是前提外风险 |
| 自定义源即代码 | 导入即以本机权限执行 | 只导入可信来源 |
| .js 源依赖 node | PATH 无 node 时 .js 导入失败 | 装 Node.js；.py 源不受影响 |
| onefile 冷启动 | 首次解压数秒 | 就绪等待 20s，别反复双击 |
| 音质降级 | 无目标档位时 `quality_fallback` | 换源或放宽档位 |
| 缓存双上限 | 超限按最旧清理，`.part` 不动 | 调 `cache_limit_mb` / `cache_ttl_hours` |

## 注意事项

::: danger 不要暴露端口
绝不要把后端端口通过代理、端口转发、防火墙放行等方式暴露到局域网/公网。Host/Origin 防护只挡浏览器，不挡本机进程与外部转发。
:::

::: warning 自定义源即代码
导入即在服务端以本机权限执行脚本代码。洛雪 .js worker 的隔离只防进程崩溃，不防恶意代码读取本机资源。
:::

- **协议合规**：musicdl 为 PolyForm-Noncommercial-1.0.0（非商业），随包 ffmpeg 含 GPL-3.0-or-later 组件，商用前逐项评估；详见[第三方依赖](/projects/qsm/deps.html)。
- **路径越权防护**：`/api/open-folder` 走白名单，Session 0 服务模式下入队等认领，不直接以 SYSTEM 打开文件管理器。
- 遇到疑似被滥用或端口异常时见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
