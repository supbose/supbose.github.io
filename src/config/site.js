// ============================================================
// 站点唯一数据源 —— 展示信息全部集中在这里，改这里即可更新全站
// ============================================================

// 站点级信息（version 由 vite.config.js 从根目录 package.json 注入）
export const site = {
  name: 'supbose',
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

// 项目列表（首页 4 套布局 + 详情页共享）
// icon 支持 emoji 或图片路径/URL（png/svg/jpg/webp/gif 自动按图片渲染，本地图片放 public/icons/）
// github / download / website / version 留空则详情页不显示对应项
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
  },
]

// 首页功能分类索引
export const navCategories = [
  { name: '播放 / 媒体', icon: '▶', ids: ['qsplayer'] },
  { name: '音乐 / 下载', icon: '🎵', ids: ['qsm'] },
  { name: '安全 / 身份', icon: '🛡', ids: ['qsc'] },
  { name: '工具 / 自动化', icon: '⚙', ids: ['launcher', 'innokit', 'rbump'] },
  { name: '组件 / UI', icon: '🧩', ids: ['uikit'] },
  { name: 'Web / 导航', icon: '🔗', ids: ['navpanel'] }
]
