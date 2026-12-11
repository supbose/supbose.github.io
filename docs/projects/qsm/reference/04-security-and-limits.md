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
