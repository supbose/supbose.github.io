import { reactive } from 'vue'

// 顶栏分类导航与首页 Bento 网格共享的筛选状态
// 模块级单例：首页改状态即时生效，详情页点分类则先跳回首页
export const uiState = reactive({
  filter: 'all'
})

// 分类定义（label + key），与 site.js 的 type 字段关键词对应
export const filters = [
  { label: '全部', key: 'all' },
  { label: '桌面', key: 'desktop' },
  { label: 'Web', key: 'web' },
  { label: '移动', key: 'mobile' },
  { label: '工具', key: 'tool' }
]

// 按 key 判断是否匹配项目的 type 字段
export const matchType = (p, key) => {
  if (key === 'all') return true
  if (key === 'desktop') return p.type.includes('桌面')
  if (key === 'web') return p.type.includes('Web')
  if (key === 'mobile') return p.type.includes('移动')
  if (key === 'tool') return /工具|命令行|Library/.test(p.type)
  return false
}
