import DefaultTheme from 'vitepress/theme'
import Layout from './Layout.vue'
import ProjectHeader from './components/ProjectHeader.vue'
import ProjectIcon from './components/ProjectIcon.vue'
import HomeContent from './components/HomeContent.vue'
import './style.css'

// 站点数据源（阶段2 从 src/config/site.js 原样复用）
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

    // 详情页头部外壳（Markdown 中以 <ProjectHeader /> 使用）
    app.component('ProjectHeader', ProjectHeader)
    // 统一图标渲染（首页 / 详情页共用）
    app.component('ProjectIcon', ProjectIcon)
    // 首页内容：Hero + 项目列表 + 场景 + 分类索引
    app.component('HomeContent', HomeContent)
  }
}
