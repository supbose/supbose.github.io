// ============================================================
// 站点唯一数据源 —— 展示信息全部集中在这里，改这里即可更新全站
// 项目列表数据在 ./projects.js（纯数据，供 config.mjs 生成侧边栏共用）
// ============================================================

// 站点级信息（version 由 config.mjs 从根目录 package.json 注入）
export const site = {
  author: 'supbose',
  name: 'projects',
  version: __APP_VERSION__,
  // ICP 备案号，留空则不显示
  icp: '蜀ICP备12005073号-3',
  icpQueryUrl: 'https://beian.miit.gov.cn',
  // 公安备案号，留空则不显示
  police: '川公网安备51011302000204号',
  // 站点部署域名：顶部切换按钮在国内/国外域名间跳转，国外含 Netlify 与 GitHub Pages
  domains: {
    cn: 'www.qingshu.work',            // 国内（EdgeOne 加速）
    foreign: 'foreign.qingshu.work',   // 国外（Netlify）
    github: 'supbose.github.io',       // 国外（GitHub Pages）
  },
  // GitHub Pages 站点页脚徽章跳转地址
  githubUrl: 'https://github.com/supbose',
  // 开源标识配置：仅列出的项目在详情页 Hero 显示状态灯芯片。
  // 每项格式 { id, license, notice, licenseUrl }：
  //   id         —— 项目 id，对应 docs/projects/<id>/，按路由匹配
  //   license    —— 开源协议名，如 MIT / Apache-2.0 / GPL-3.0
  //   notice     —— 声明文字，如「仅供开发学习使用」，与协议一起显示在芯片上
  //   licenseUrl —— 协议原文地址，芯片上的协议名可点击跳转；留空则纯文字不跳
  // 留空数组则全站不显示。
  openSourceProjects: [{ id: 'qsm', license: 'MIT', notice: '仅供开发学习使用', licenseUrl: 'https://opensource.org/license/mit' }],
}

// 项目列表（首页各布局、详情页与侧边栏共用同一份数据）
export { projects } from './projects.js'

// 首页「功能分类索引」（Home.vue 默认工业列表布局使用）
export const homeCategories = [
  {
    name: '播放 / 媒体',
    items: [
      { label: 'mpv 硬解播放器', id: 'qsplayer' },
      { label: '视频裁剪',      id: 'qsplayer' },
      { label: '视频转码压缩',  id: 'qsplayer' },
      { label: '加密视频容器',  id: 'qsplayer' }
    ]
  },
  {
    name: '音乐 / 下载',
    items: [
      { label: '多音源搜索',   id: 'qsm' },
      { label: '歌单解析',     id: 'qsm' },
      { label: '音源测速',     id: 'qsm' },
      { label: '批量下载',     id: 'qsm' }
    ]
  },
  {
    name: '安全 / 身份',
    items: [
      { label: 'TOTP 动态码',  id: 'qsc' },
      { label: '应用锁',       id: 'qsc' },
      { label: '加密备份',     id: 'qsc' },
      { label: '扫码确认登录', id: 'qsc' }
    ]
  },
  {
    name: '工具 / 自动化',
    items: [
      { label: '启动器自更新', id: 'launcher' },
      { label: '安装包制作',   id: 'innokit' },
      { label: '版本号管理',   id: 'rbump' },
      { label: 'Git Tag 发布', id: 'rbump' }
    ]
  }
]

// 首页分类筛选（LayoutC 侧边导航使用）
export const navCategories = [
  { name: '播放 / 媒体', icon: '▶', ids: ['qsplayer'] },
  { name: '音乐 / 下载', icon: '🎵', ids: ['qsm'] },
  { name: '安全 / 身份', icon: '🛡', ids: ['qsc'] },
  { name: '工具 / 自动化', icon: '⚙', ids: ['launcher', 'innokit', 'rbump'] },
  { name: '组件 / UI', icon: '🧩', ids: ['uikit'] },
  { name: 'Web / 导航', icon: '🔗', ids: ['navpanel'] }
]
