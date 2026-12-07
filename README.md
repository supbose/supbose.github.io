# supbose/homepage

个人项目主页与文档站：集中展示 supbose 开发的桌面端、Web、移动端与命令行工具，提供面向终端用户的功能介绍、操作流程与使用示例。站点基于 Vue 3 + Vite 构建。

## 核心能力

- **项目一览**：收录 QSM 聚合音乐、Launcher 通用启动器、qsPlayer 播放器、NavPanel 导航面板、inno-kit 安装包工具、qsc 安全中心、rbump 版本管理、ui-kit 组件库等项目。
- **多风格首页**：默认「工业列表」风格，另提供终端控制台、画廊大卡、侧边导航、Hero 增强四套布局，可在首页顶部切换。
- **搜索与分类**：按项目名、描述、标签实时筛选；按播放/媒体、音乐/下载、安全/身份、工具/自动化等场景分类浏览。
- **项目详情页**：每个项目都有独立路由页面，涵盖功能特性、使用场景与注意事项。
- **深浅主题**：支持深色/浅色切换，偏好保存在本地；风格选择通过 URL 与 localStorage 持久化。
- **自动化部署**：`.cnb.yml` 同步站点文件至 GitHub，`.github/workflows/deploy.yml` 构建并发布到 GitHub Pages。

## 技术栈

Vue 3、Vue Router 4（hash 模式）、Vite 8、Less。

## 安装与使用

需要 Node.js 20 或以上版本。

```bash
# 安装页面依赖
npm install --prefix page

# 本地开发（默认 http://localhost:5173）
npm run dev

# 生产构建，产物在 page/dist/
npm run build

# 本地预览构建产物
npm run preview
```

根 `package.json` 封装了上述脚本，直接执行即可。清理构建产物：

```bash
npm run clean
```

## 目录结构

```
.
├── page/                  # Vue 3 + Vite 站点源码
│   ├── src/
│   │   ├── views/         # 首页、项目详情页、多套布局
│   │   ├── router/        # 路由定义
│   │   └── style.less     # 全局样式与主题变量
│   └── public/            # 静态资源
├── page.md                # 项目清单与源码位置备注
├── CHANGELOG.md           # 版本变更记录
└── package.json           # 根脚本与元信息
```

## 许可证

本项目采用 [MIT](./LICENSE) 许可证。
