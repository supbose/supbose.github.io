import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'
import { defineConfig } from 'vitepress'
import { projects } from '../../theme/data/projects.js'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const pkg = JSON.parse(readFileSync(resolve(root, 'package.json'), 'utf-8'))

// 侧边栏：每个产品固定包含「总览 + 子项目页 + 第三方依赖」目录树，
// 子项目来自 projects.js 的 subprojects 字段，依赖专页统一为 /projects/<id>/deps.html
const sidebar = {}
for (const p of projects) {
  const items = []
  if (Array.isArray(p.subprojects) && p.subprojects.length > 0) {
    items.push({
      text: p.fullName || p.name,
      collapsed: false,
      items: [
        { text: '总览', link: `/projects/${p.id}/` },
        ...p.subprojects.map((s) => ({ text: s.name, link: s.path })),
      ],
    })
  } else {
    items.push({ text: '总览', link: `/projects/${p.id}/` })
  }
  items.push({ text: '第三方依赖', link: `/projects/${p.id}/deps.html` })
  sidebar[`/projects/${p.id}/`] = items
}

export default defineConfig({
  title: '项目使用指南',
  description: '个人项目主页与文档站：桌面端、Web、移动端与命令行工具的使用指南',
  lang: 'zh-CN',
  // 关闭 cleanUrls：项目主页 index.md 产物为 /projects/qsm/（目录 index.html），
  // 未来功能页为真实 .html（如 /projects/qsm/features.html）；三站纯静态零回退直达。
  // 若开启，链接为 /qsm 但文件是 qsm.html，EdgeOne 的 SPA 回退会误返首页、GitHub Pages 会 404。
  cleanUrls: false,
  ignoreDeadLinks: true,
  // 关闭 VitePress 自带外观切换（html.dark），改用自定义 data-theme 机制保持工业深色为默认
  appearance: false,

  head: [
    ['link', { rel: 'icon', href: '/favicon.svg', type: 'image/svg+xml' }],
    ['link', { rel: 'alternate icon', href: '/favicon.ico' }]
  ],

  vite: {
    define: {
      __APP_VERSION__: JSON.stringify(pkg.version)
    },
    // 用 Dart Sass 现代 API 编译 scss，避免 legacy-js-api 弃用警告
    css: {
      preprocessorOptions: {
        scss: { api: 'modern-compiler' }
      }
    },
    // 沙箱环境的批量删除保护会拦截 Vite 的 emptyDir，跳过自动清理直接覆盖
    build: {
      emptyOutDir: false
    }
  },

  themeConfig: {
    // 顶栏品牌按设计稿显示 projects.；页面 title 仍用站点完整标题
    siteTitle: 'projects<span class="gp-dot">.</span>',
    nav: [],
    sidebar,
    // footer 由自定义 Layout 的 layout-bottom 插槽渲染（含备案与托管徽章）
    search: {
      provider: 'local',
      options: {
        // 默认开启详细视图：结果项直接显示命中关键词的正文摘要，仍可点搜索框右侧按钮切回简洁
        detailedView: true,
        translations: {
          button: { buttonText: '搜索项目名 / 描述 / 标签 ...', buttonAriaLabel: '搜索' },
          modal: {
            noResultsText: '没有找到匹配项',
            displayDetailsLabel: '显示详情',
            resetButtonTitle: '重置搜索'
          }
        }
      }
    }
  }
})
