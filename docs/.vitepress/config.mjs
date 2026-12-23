import { readFileSync, readdirSync, existsSync, statSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, resolve, join } from 'node:path'
import { defineConfig } from 'vitepress'
import { projects } from '../../theme/data/projects.js'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const pkg = JSON.parse(readFileSync(resolve(root, 'package.json'), 'utf-8'))
const SITE_TITLE = '项目使用指南'
const SITE_DESC = '个人项目主页与文档站：桌面端、Web、移动端与命令行工具的使用指南'
// 主域名：仅用于 sitemap 的绝对 URL（sitemap 协议要求绝对地址）。
// 三域名部署的 canonical 用相对 URL 自动指向当前站，不写死域名，见 transformHead。
const SITE_ORIGIN = 'https://www.qingshu.work'

// SEO：把 md 相对路径转成站点 URL 路径（cleanUrls:false，但 index.md 产物为目录 index.html）。
// index.md → /；projects/qsm/index.md → /projects/qsm/；其余 → /path.html。
// canonical 用相对 URL，各域名自动解析为自身。
function pageToUrlPath(page) {
  let p = String(page || '').replace(/\.md$/, '')
  if (p === 'index' || p === '') return '/'
  if (p.endsWith('/index')) return '/' + p.slice(0, -'/index'.length) + '/'
  return '/' + p + '.html'
}

// 项目文档树：构建期扫描 docs/projects/<id>/ 下的 md，按顶层子页与一级子目录分组，
// 注入 themeConfig.projectDocs 供 DocTree 渲染；同时带出每篇的 h2 供 DocToc 在 SSR 阶段生成目录。
// 这样新增文章（含 guide/reference/deploy/dev 多目录）无需登记 projects.js，目录自动出现。
const SUBDIR_LABELS = {
  guide: '使用指南', reference: '参考手册', components: '组件', deploy: '部署运维', dev: '开发维护', license: '开源协议',
}
const TOP_EXCLUDE = new Set(['index.md', 'deps.md', 'readme.md'])

function fm(text, key) {
  const m = text.match(new RegExp('^' + key + ":\\s*(.+)$", 'm'))
  return m ? m[1].trim().replace(/^['"]|['"]$/g, '') : ''
}

// 与 VitePress 内置 slugify 保持完全一致（见 vitepress/dist/node/chunk-*.js 的 slugify），
// 否则 DocToc 的锚点 href 与实际 <h2 id> 不匹配，点击目录无法跳转、滚动高亮也会错位。
const rControl = /[\u0000-\u001f]/g
const rSpecial = /[\s~`!@#$%^&*()\-_+=[\]{}|\\;:"'“”‘’<>,.?/]+/g
const rCombining = /[\u0300-\u036F]/g
function vpSlugify(str) {
  return str
    .normalize('NFKD')
    .replace(rCombining, '')
    .replace(rControl, '')
    .replace(rSpecial, '-')
    .replace(/-{2,}/g, '-')
    .replace(/^-+|-+$/g, '')
    .replace(/^(\d)/, '_$1')
    .toLowerCase()
}

// 提取二级标题纯文本：去掉行内代码反引号、链接、加粗等常见 markdown 记号。
// 注意保留下划线（如 serve_html.py / QSM_PROXY）：VitePress 生成锚点时下划线会转成 '-'，
// 若提前删掉反会导致 slug 与真实 id 不符。
function h2s(text) {
  const body = text.replace(/^---[\s\S]*?---\s*/, '')
  const out = []
  for (const line of body.split(/\r?\n/)) {
    const m = line.match(/^##\s+(.+?)\s*$/)
    if (!m) continue
    const title = m[1]
      .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
      .replace(/[`*~]/g, '')
      .trim()
    const slug = vpSlugify(title)
    if (title) out.push({ level: 2, title, slug })
  }
  return out
}

function scanProjectDocs() {
  const docsRoot = resolve(root, 'docs', 'projects')
  const result = {}
  for (const p of projects) {
    const dir = join(docsRoot, p.id)
    if (!existsSync(dir) || !statSync(dir).isDirectory()) continue
    const entry = { top: [], groups: [], heads: {} }
    for (const name of readdirSync(dir).sort()) {
      const full = join(dir, name)
      if (statSync(full).isDirectory()) {
        const files = readdirSync(full).filter((f) => f.toLowerCase().endsWith('.md')).sort()
        if (!files.length) continue
        const items = []
        for (const f of files) {
          const text = readFileSync(join(full, f), 'utf-8')
          const href = `/projects/${p.id}/${name}/${f.replace(/\.md$/, '.html')}`
          const headKey = href.replace(/\.html$/, '')
          items.push({ name: fm(text, 'title') || f.replace(/\.md$/, ''), href })
          entry.heads[headKey] = h2s(text)
        }
        entry.groups.push({ key: name, name: SUBDIR_LABELS[name] || name, items })
      } else if (name.toLowerCase().endsWith('.md')) {
        if (TOP_EXCLUDE.has(name.toLowerCase())) continue
        const text = readFileSync(full, 'utf-8')
        const href = `/projects/${p.id}/${name.replace(/\.md$/, '.html')}`
        const headKey = href.replace(/\.html$/, '')
        entry.top.push({ name: fm(text, 'title') || name.replace(/\.md$/, ''), href })
        entry.heads[headKey] = h2s(text)
      }
    }
    // 按约定顺序排列四类，未知目录排最后
    const order = Object.keys(SUBDIR_LABELS)
    entry.groups.sort((a, b) => {
      const ia = order.indexOf(a.key)
      const ib = order.indexOf(b.key)
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib)
    })
    // 开源协议分组仅对配置了 openSource 的项目显示；未配置的项目不进左树，
    // 与 Hero 芯片的显示条件保持一致（ProjectHeader 同样按 openSource 判断）。
    if (!p.openSource) {
      entry.groups = entry.groups.filter((g) => g.key !== 'license')
    }
    result[p.id] = entry
  }
  return result
}

const projectDocs = scanProjectDocs()

// 更新日志单一真源：构建期解析仓库根 CHANGELOG.md（由 commits 自动生成），
// 注入到 /changelog.html 页的 frontmatter，时间轴组件只负责渲染。
// - 版本：`## [x.y.z] - YYYY-MM-DD`
// - 分类：`### emoji 分类名`
// - 提交：`- [短哈希](相对链接) 描述 (文件列表)`
// commit 相对链接 /-/commit/<sha> 改为 CNB 完整地址，静态站可直接跳转。
const COMMIT_BASE = 'https://cnb.cool/supbose/homepage'
// 分类 tone：设计稿的彩色圆点。未知分类统一用 other。
const CHANGELOG_TONES = {
  '新增功能': 'feature', '修复 Bug': 'fix', '性能优化': 'perf',
  '文档更新': 'doc', '代码格式': 'style', '代码重构': 'refactor',
  'CI/CD': 'ci', '构建系统': 'build', '工具变更': 'tool', '其他': 'other',
}

function parseChangelog() {
  const p = resolve(root, 'CHANGELOG.md')
  if (!existsSync(p)) return []
  const text = readFileSync(p, 'utf-8')
  const releases = []
  let cur = null
  let group = null
  for (const line of text.split(/\r?\n/)) {
    const vm = line.match(/^##\s+\[([^\]]+)\]\s*-\s*(\d{4}-\d{2}-\d{2})/)
    if (vm) {
      cur = { version: vm[1], date: vm[2], groups: [] }
      releases.push(cur)
      group = null
      continue
    }
    if (!cur) continue
    const gm = line.match(/^###\s+(.+)$/)
    if (gm) {
      // 分类名去掉行首 emoji（如「🚀 新增功能」→「新增功能」）
      const raw = gm[1].trim()
      const name = raw.replace(/^[^\p{L}\p{N}]+\s*/u, '').trim() || raw
      group = { name, tone: CHANGELOG_TONES[name] || 'other', commits: [] }
      cur.groups.push(group)
      continue
    }
    if (!group) continue
    const cm = line.match(/^- \[([0-9a-f]+)\]\(([^)]+)\)\s+(.*)$/)
    if (!cm) continue
    let textPart = cm[3].trim()
    let files = ''
    const tail = textPart.match(/^(.*?)\s+\(([^()]*)\)$/)
    if (tail) {
      textPart = tail[1]
      files = tail[2]
    }
    const sha = cm[2].match(/([0-9a-f]{7,})$/)?.[1] || cm[1]
    group.commits.push({
      hash: cm[1],
      url: `${COMMIT_BASE}/-/commit/${sha}`,
      text: textPart,
      files,
    })
  }
  return releases
}

const changelog = parseChangelog()

// 项目级字段单一真源：把 projects.js 的展示字段注入项目文档 frontmatter，
// 让 ProjectHeader 等只读 frontmatter 的组件拿到真源值。以后只改 projects.js 一处即可，
// 无需再手动同步各 index.md / 子页的 frontmatter（md 文件本身不改动）。
// 路径形如 projects/<id>/... 或 projects/<id>.md；仅对已登记项目注入，空值保留 md 原值。
//
// 字段映射：projects.js 字段 → frontmatter 键。
// - lang → stack：projects.js 用 lang，md/组件用 stack（组件读 fm.stack || fm.lang，stack 优先）。
// - icon / tags / version / platform / type / 三个链接：所有项目页（总览 + 子页）共享。
const PROJECT_FIELD_MAP = {
  github: 'github',
  download: 'download',
  website: 'website',
  version: 'version',
  platform: 'platform',
  type: 'type',
  lang: 'stack',
  icon: 'icon',
  tags: 'tags',
}
// 仅总览页注入：子页的 title/tagline 是各自内容（如「安装与首次启动」），
// 绝不能被项目级 detailTitle/tagline 覆盖。
const OVERVIEW_FIELD_MAP = {
  detailTitle: 'title',
  tagline: 'tagline',
}
// 刻意不注入：
// - iconBg：projects.js 是首页卡片渐变，md 是详情页透明底，同名但语义不同，注入会破坏透明头部。
// - headerIcon / headerIconLarge / headerIconSize：projects.js 无此字段，仅 md 用。
const projectById = Object.fromEntries(projects.map((p) => [p.id, p]))

function syncProjectLinks(data) {
  // 更新日志页：注入解析好的版本数组（单一真源，md 文件保持精简）
  if ((data.relativePath || '') === 'changelog.md') {
    const fm = data.frontmatter || (data.frontmatter = {})
    fm.changelog = changelog
    return
  }
  const rel = data.relativePath || ''
  const m = rel.match(/^projects\/([^/]+?)(?:\.md|\/|$)/)
  const p = m && projectById[m[1]]
  if (!p) return
  const fm = data.frontmatter || (data.frontmatter = {})

  // 按页注入文档树子集（瘦身）：不再把全量 projectDocs（74KB，含所有项目的 h2）
  // 塞进 themeConfig 让每页重复携带，而是每页只带当前项目的 top/groups 与当前页
  // 的 h2 —— 由 DocTree / DocToc 从 frontmatter 读取。head key 与 scanProjectDocs
  // 约定一致（/projects/<id>/<path>，无 .html/.md 后缀）。
  const entry = projectDocs[p.id]
  if (entry) {
    fm.projectDoc = { top: entry.top, groups: entry.groups }
    fm.pageHeads = entry.heads['/' + rel.replace(/\.md$/, '')] || []
  }
  // 所有项目页共享的项目级字段
  for (const [src, key] of Object.entries(PROJECT_FIELD_MAP)) {
    if (p[src]) fm[key] = p[src]
  }
  // 仅总览页（projects/<id>/index.md 或 projects/<id>.md）注入项目名与简介
  const tail = rel.replace(/^projects\/[^/]+/, '')
  const isOverview = tail === '' || tail === '/' || tail === '.md' || tail === '/index.md'
  if (isOverview) {
    for (const [src, key] of Object.entries(OVERVIEW_FIELD_MAP)) {
      if (p[src]) fm[key] = p[src]
    }
  }

  // SEO：项目页 <title> 都带项目名。写 pageData.titleTemplate 只改浏览器标题，
  // 不动 fm.title —— ProjectHeader 的可见头部仍显示原本的页面标题。
  // 注意必须写在 data 上：VitePress 在 transformPageData 之前就从 frontmatter
  // 取过一次 titleTemplate，此时再改 frontmatter 已来不及。
  // 项目名取 projects.js 的 fullName（如 QSM → 聚合音乐），不是 detailTitle（聚合音乐 (QSM)）。
  // 总览页 title 已是 detailTitle，本身包含 fullName，不重复追加。
  const projectTitle = p.fullName || p.name
  if (!String(fm.title || '').includes(projectTitle)) {
    data.titleTemplate = `:title - ${projectTitle} | ${SITE_TITLE}`
  }

  // SEO：description 注入。md 的 tagline 是作者手写的一句话简介，质量高于从正文猜测，
  // 直接作为 <meta name="description">。总览页 tagline 已由 OVERVIEW_FIELD_MAP 提供。
  // 若某页既无 description 又无 tagline，用「页面标题 - 项目名」兜底，保证每页都有描述。
  if (!fm.description) {
    fm.description = fm.tagline || `${fm.title || fm.name || ''} - ${projectTitle}`.trim()
  }
}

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
  title: SITE_TITLE,
  description: SITE_DESC,
  lang: 'zh-CN',
  // SEO：VitePress 内置 sitemap（构建期自动生成 dist/sitemap.xml）。
  // hostname 用主域名；三域名部署时各站提交给搜索引擎的 sitemap 指向主站，配合 canonical 归一。
  sitemap: {
    hostname: SITE_ORIGIN,
    lastmodDateOnly: true,
  },
  // 关闭 cleanUrls：项目主页 index.md 产物为 /projects/qsm/（目录 index.html），
  // 未来功能页为真实 .html（如 /projects/qsm/features.html）；三站纯静态零回退直达。
  // 若开启，链接为 /qsm 但文件是 qsm.html，EdgeOne 的 SPA 回退会误返首页、GitHub Pages 会 404。
  cleanUrls: false,
  ignoreDeadLinks: true,
  // 构建/开发期把 projects.js 的项目级链接同步进 frontmatter（单一真源）
  transformPageData: syncProjectLinks,
  // 关闭 VitePress 自带外观切换（html.dark），改用自定义 data-theme 机制保持工业深色为默认
  appearance: false,

  head: [
    // 首屏主题：在水合前按 localStorage 立即设置 data-theme，避免浅色/暖色用户刷新时闪一下深色；
    // theme-color 等 transformHead 注入的 meta 就绪后再同步（Layout.vue 的 applyTheme 也会维护）。
    ['script', {}, `(function(){try{var t=localStorage.getItem('supbose-homepage-theme');if(t==='dark'||t==='light'||t==='warm'){document.documentElement.setAttribute('data-theme',t);document.addEventListener('DOMContentLoaded',function(){var m=document.querySelector('meta[name="theme-color"]');if(m)m.setAttribute('content',t==='dark'?'#0b0f14':(t==='warm'?'#f4ecdc':'#f3f4f5'));});}}catch(e){}})()`],
    ['link', { rel: 'icon', href: '/favicon.svg', type: 'image/svg+xml' }],
    ['link', { rel: 'alternate icon', href: '/favicon.ico' }]
  ],

  // SEO：按页注入社交/meta 标签。静态 head 无法拿到每页 title/description，
  // 必须用 transformHead 在写 HTML 前拿到构建期上下文再生成。
  // canonical 用相对 URL（如 /projects/qsm/），浏览器自动解析为当前域名，
  // 三域名部署无需写死域名即可"各站指向自身"，也避免被判重复内容。
  transformHead({ page, title, description, pageData }) {
    // description 用 transformPageData 注入到 fm 的值（VitePress 的 ctx.description
    // 来自构建早期 frontmatter 副本，拿不到注入值），meta 会按 name 去重覆盖旧的。
    const desc = pageData?.frontmatter?.description || description || SITE_DESC
    const fullTitle = String(title || '').includes(SITE_TITLE) ? title : `${title} | ${SITE_TITLE}`
    const urlPath = pageToUrlPath(page)
    // pageData.frontmatter 上的 titleTemplate 已把项目名带进 title，这里直接用 ctx.title。
    const ogTitle = fullTitle
    const canonicalHref = urlPath
    return [
      ['meta', { name: 'description', content: desc }],
      ['link', { rel: 'canonical', href: canonicalHref }],
      ['meta', { property: 'og:type', content: 'website' }],
      ['meta', { property: 'og:site_name', content: SITE_TITLE }],
      ['meta', { property: 'og:title', content: ogTitle }],
      ['meta', { property: 'og:description', content: desc }],
      ['meta', { property: 'og:url', content: canonicalHref }],
      ['meta', { name: 'twitter:card', content: 'summary' }],
      ['meta', { name: 'twitter:title', content: ogTitle }],
      ['meta', { name: 'twitter:description', content: desc }],
      ['meta', { name: 'theme-color', content: '#0b0f14' }],
    ]
  },

  // SEO：robots.txt 在构建末尾写入 dist（sitemap 由 VitePress 内置生成，在 buildEnd 之前）。
  buildEnd(siteConfig) {
    const robots = [
      'User-agent: *',
      'Allow: /',
      '',
      `Sitemap: ${SITE_ORIGIN}/sitemap.xml`,
      '',
    ].join('\n')
    writeFileSync(join(siteConfig.outDir, 'robots.txt'), robots, 'utf-8')
  },

  vite: {
    define: {
      __APP_VERSION__: JSON.stringify(pkg.version)
    },
    // 用精简字体声明替换 VitePress 默认 fonts.css：全站等宽栈，Inter 只留 roman-latin
    // 兜底，去掉本站用不到的 cyrillic/greek/vietnamese/latin-ext 与全部 italic 子集，
    // 产物字体从 14 份降到 1 份（约 620KB → 66KB）。不改动 node_modules。
    resolve: {
      alias: [
        {
          find: /^\.\/styles\/fonts\.css$/,
          replacement: resolve(root, 'theme/fonts/fonts.min.css'),
        },
      ],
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
    // 项目文档树不放在全局 themeConfig：全量约 74KB 会被每页 SSR 重复内联。
    // 改由 transformPageData 按页注入当前项目子集到 frontmatter（见 syncProjectLinks）。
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
