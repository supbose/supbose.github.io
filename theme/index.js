import DefaultTheme from 'vitepress/theme'
import Layout from './Layout.vue'
import ProjectHeader from './components/ProjectHeader.vue'
import ProjectIcon from './components/ProjectIcon.vue'
import HomeContent from './components/HomeContent.vue'
import DocLayout from './components/DocLayout.vue'
import ChangeLogTimeline from './components/ChangeLogTimeline.vue'
import './src/theme.scss'

// 站点数据源
// version 由 config.mjs 的 vite.define 注入 __APP_VERSION__
import { site, projects, homeCategories, navCategories } from './data/site.js'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    // 注入全局属性，供后续阶段的 Layout / 首页 / 详情页组件读取
    app.config.globalProperties.$site = site
    app.config.globalProperties.$projects = projects
    app.config.globalProperties.$homeCategories = homeCategories
    app.config.globalProperties.$navCategories = navCategories

    // 详情页头部 Hero（Markdown 中仍可写 <ProjectHeader /> 单独使用）
    app.component('ProjectHeader', ProjectHeader)
    // 统一图标渲染（首页 / 详情页共用）
    app.component('ProjectIcon', ProjectIcon)
    // 首页内容：Hero + 项目列表 + 场景 + 分类索引
    app.component('HomeContent', HomeContent)
    // 文档页布局：frontmatter `layout: DocLayout` 时由 VPContent 按名解析，
    // 渲染「返回链接 + 通栏 Hero + 三栏（左文档树 / 正文 / 右目录）」
    app.component('DocLayout', DocLayout)
    // 更新日志时间轴：数据由 config.mjs 构建期解析根 CHANGELOG.md 注入 frontmatter
    app.component('ChangeLogTimeline', ChangeLogTimeline)
  }
}
