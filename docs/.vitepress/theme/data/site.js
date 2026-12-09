// ============================================================
// 站点唯一数据源 —— 展示信息全部集中在这里，改这里即可更新全站
// ============================================================

// 站点级信息（version 由 vite.config.js 从根目录 package.json 注入）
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
}

// 项目列表（首页各布局与详情页共用同一份数据）
// icon 支持 emoji 或图片路径/URL（png/svg/jpg/webp/gif 自动按图片渲染，本地图片放 public/icons/）
// github / download / website / version 留空则详情页不显示对应项
// detailTitle / tagline / iconBg / platform / type / lang 供详情页头部使用
export const projects = [
  {
    id: 'qsm', name: 'QSM', fullName: '聚合音乐',
    desc: '多音源搜索 / 在线播放 / 一键下载',
    tags: ['桌面端', 'Windows', 'Tauri'], accent: '#22d3ee',
    icon: '/icons/qsm.svg',
    github: 'https://cnb.cool/supbose/qsm',
    download: '',
    website: 'https://qsm.us.ci/',
    version: 'v1.1.5',
    detailTitle: '聚合音乐 (QSM)',
    tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端',
    iconBg: 'linear-gradient(135deg, rgba(76,154,243,0.25), rgba(76,154,243,0.08))',
    platform: 'Windows x64',
    type: '桌面应用',
    lang: '前端 Vue3 / 后端 Rust + Python',
  },
  {
    id: 'launcher', name: 'Launcher', fullName: '通用启动器',
    desc: '自更新 / 必要库检测 / 一键安装',
    tags: ['桌面端', 'Windows', 'Rust'], accent: '#4ade80',
    icon: '/icons/launcher.svg',
    github: 'https://cnb.cool/supbose/rust/wind-ui/newLauncherclient',
    download: 'https://1827033908.share.123pan.cn/123pan/tVd8jv-L3Ewh',
    website: 'https://launcherclient.qsw.us.ci/',
    version: 'v1.1.4',
    detailTitle: '通用启动器 (Launcher)',
    tagline: '通用程序下载安装器，支持自更新、必要库检测与离线安装',
    iconBg: 'linear-gradient(135deg, rgba(126,231,135,0.22), rgba(126,231,135,0.06))',
    platform: 'Windows x64',
    type: '桌面应用',
    lang: 'Rust + Wind UI',
  },
  {
    id: 'qsplayer', name: 'qsPlayer', fullName: '音视频播放器',
    desc: 'libmpv 硬解 / ffmpeg 转码 / 视频裁剪',
    tags: ['桌面端', 'Windows', 'Rust'], accent: '#fbbf24',
    icon: '/icons/qsplayer.svg',
    github: 'https://cnb.cool/supbose/rust/player/qsPlayer',
    download: 'https://cnb.cool/supbose/rust/player/qsPlayer',
    website: 'https://qsplayer.traesite.cn/',
    version: 'v1.2.16',
    detailTitle: '音视频播放器 (qsPlayer)',
    tagline: '基于 libmpv 的桌面音视频播放器，支持转码、裁剪与加密视频播放',
    iconBg: 'linear-gradient(135deg, rgba(210,153,34,0.22), rgba(210,153,34,0.06))',
    platform: 'Windows x64',
    type: '桌面应用',
    lang: 'Rust + egui + libmpv',
  },
  {
    id: 'navpanel', name: 'NavPanel', fullName: '导航网站',
    desc: '分组管理 / 访客只读 / Docker 一键部署',
    tags: ['Web', 'Linux', 'Docker'], accent: '#c084fc',
    icon: '/icons/navpanel.svg',
    github: 'https://cnb.cool/supbose/python/siteWeb',
    download: '',
    website: 'https://37oa4gewztgroq3sqgm.traesite.cn/',
    version: 'v0.0.1',
    detailTitle: '导航网站 (NavPanel)',
    tagline: '自建导航面板，分组管理常用网站，支持访客只读访问和多用户',
    iconBg: 'linear-gradient(135deg, rgba(188,140,255,0.22), rgba(188,140,255,0.06))',
    platform: 'Linux / 自建服务器',
    type: 'Web 应用',
    lang: 'Python FastAPI + TypeScript',
  },
  {
    id: 'innokit', name: 'inno-kit', fullName: 'Windows 安装包',
    desc: '图形化配置 / Inno Setup 打包',
    tags: ['工具', 'Windows', '安装器'], accent: '#fb923c',
    icon: '/icons/innokit.svg',
    github: 'https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust',
    download: 'https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust',
    website: 'https://37o3u85x3zk0c8z1k2a.traesite.cn/',
    version: 'v1.1.6',
    detailTitle: 'Inno Setup 打包工具 (inno-kit)',
    tagline: '图形化 Windows 安装包制作工具，配置集中、打包一键完成',
    iconBg: 'linear-gradient(135deg, rgba(255,166,87,0.22), rgba(255,166,87,0.06))',
    platform: 'Windows x64',
    type: '开发者工具',
    lang: 'Rust + Wind UI',
  },
  {
    id: 'qsc', name: 'qsc', fullName: '安全中心',
    desc: 'Android TOTP 验证器 / 应用锁 / 加密备份',
    tags: ['移动端', 'Android', '安全'], accent: '#f87171',
    icon: '/icons/qsc.svg',
    github: 'https://cnb.cool/qingshu.work/Android/qsc',
    download: 'https://qsc.us.ci/',
    website: 'https://qsc.us.ci/',
    version: 'v1.0.15',
    detailTitle: '青数安全中心 (qsc)',
    tagline: 'Android 动态验证码 App，替代 Google Authenticator，支持加密备份与扫码登录',
    iconBg: 'linear-gradient(135deg, rgba(248,81,73,0.22), rgba(248,81,73,0.06))',
    platform: 'Android 手机',
    type: '移动应用',
    lang: 'Kotlin + Jetpack Compose',
  },
  {
    id: 'rbump', name: 'rbump', fullName: '版本管理',
    desc: '零 Node 依赖 / Monorepo / Git Tag 发布',
    tags: ['CLI', 'Rust', '工具'], accent: '#93c5fd',
    icon: '/icons/rbump.svg',
    github: 'https://cnb.cool/mznjs/rbump',
    download: '',
    website: '',
    version: '',
    detailTitle: 'rbump',
    tagline: '企业级版本管理工具，纯 Rust 实现、零 Node 依赖，支持单包和 Monorepo',
    iconBg: 'linear-gradient(135deg, rgba(165,214,255,0.22), rgba(165,214,255,0.06))',
    platform: 'Windows / Linux / macOS',
    type: '命令行工具',
    lang: 'Rust',
  },
  {
    id: 'uikit', name: 'ui-kit', fullName: '组件库',
    desc: '基于 egui · 52 组件 · 令牌化主题',
    tags: ['组件库', 'Rust', 'egui'], accent: '#67e8f9',
    icon: '/icons/uikit.svg',
    github: 'https://cnb.cool/supbose/rust/egui/ui-kit',
    download: '',
    website: '',
    version: 'v0.0.1',
    detailTitle: 'ui-kit (egui)',
    tagline: '基于 egui 的独立 UI 组件库，令牌化主题，52 个开箱即用组件',
    iconBg: 'linear-gradient(135deg, rgba(121,192,255,0.22), rgba(121,192,255,0.06))',
    platform: '跨平台（egui 支持的系统）',
    type: 'Rust Library',
    lang: 'Rust + egui 0.37',
  },
]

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
