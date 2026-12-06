// 项目公共数据（4 套 layout 共享）
export const projects = [
  { id: 'qsm',      name: 'QSM',         fullName: '聚合音乐',   desc: '多音源搜索 / 在线播放 / 一键下载',           tags: ['桌面端', 'Windows', 'Tauri'],     emoji: '🎵', accent: '#22d3ee' },
  { id: 'launcher', name: 'Launcher',    fullName: '通用启动器', desc: '自更新 / 必要库检测 / 一键安装',             tags: ['桌面端', 'Windows', 'Rust'],      emoji: '🚀', accent: '#4ade80' },
  { id: 'qsplayer', name: 'qsPlayer',    fullName: '音视频播放器', desc: 'libmpv 硬解 / ffmpeg 转码 / 视频裁剪',     tags: ['桌面端', 'Windows', 'Rust'],      emoji: '🎬', accent: '#fbbf24' },
  { id: 'navpanel', name: 'NavPanel',    fullName: '导航网站',   desc: '分组管理 / 访客只读 / Docker 一键部署',       tags: ['Web', 'Linux', 'Docker'],         emoji: '🔖', accent: '#c084fc' },
  { id: 'innokit',  name: 'inno-kit',    fullName: 'Windows 安装包', desc: '图形化配置 / Inno Setup 打包',            tags: ['工具', 'Windows', '安装器'],      emoji: '📦', accent: '#fb923c' },
  { id: 'qsc',      name: 'qsc',         fullName: '安全中心',   desc: 'Android TOTP 验证器 / 应用锁 / 加密备份',     tags: ['移动端', 'Android', '安全'],      emoji: '🛡️', accent: '#f87171' },
  { id: 'rbump',    name: 'rbump',       fullName: '版本管理',   desc: '零 Node 依赖 / Monorepo / Git Tag 发布',      tags: ['CLI', 'Rust', '工具'],            emoji: '🔢', accent: '#93c5fd' },
  { id: 'uikit',    name: 'ui-kit',      fullName: '组件库',     desc: '基于 egui · 52 组件 · 令牌化主题',            tags: ['组件库', 'Rust', 'egui'],         emoji: '🧩', accent: '#67e8f9' }
]

export const navCategories = [
  { name: '播放 / 媒体', icon: '▶', ids: ['qsplayer'] },
  { name: '音乐 / 下载', icon: '🎵', ids: ['qsm'] },
  { name: '安全 / 身份', icon: '🛡', ids: ['qsc'] },
  { name: '工具 / 自动化', icon: '⚙', ids: ['launcher', 'innokit', 'rbump'] },
  { name: '组件 / UI', icon: '🧩', ids: ['uikit'] },
  { name: 'Web / 导航', icon: '🔗', ids: ['navpanel'] }
]
