<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const projects = ref([
  {
    id: 'qsm',
    name: '聚合音乐',
    icon: '🎵',
    shortDesc: '聚合多个音乐源，一站式搜索、播放与下载',
    tags: ['桌面端', 'Windows', 'Tauri'],
    color: '#4c9af3'
  },
  {
    id: 'launcher',
    name: '通用启动器',
    icon: '🚀',
    shortDesc: '通用程序下载安装器，支持自更新与必要库检测',
    tags: ['桌面端', 'Windows', 'Rust'],
    color: '#7ee787'
  },
  {
    id: 'qsplayer',
    name: '音视频播放器',
    icon: '🎬',
    shortDesc: '基于 libmpv 的桌面播放器，支持转码、裁剪与加密播放',
    tags: ['桌面端', 'Windows', 'Rust', 'ffmpeg'],
    color: '#d29922'
  },
  {
    id: 'navpanel',
    name: '导航网站',
    icon: '🔖',
    shortDesc: '自建导航面板，分组管理常用网站，支持访客只读',
    tags: ['Web', 'Linux', 'Docker'],
    color: '#bc8cff'
  },
  {
    id: 'innokit',
    name: 'Inno Setup 打包工具',
    icon: '📦',
    shortDesc: '图形化 Windows 安装包制作工具，配置集中、打包一键',
    tags: ['工具', 'Windows', '安装器'],
    color: '#ffa657'
  },
  {
    id: 'qsc',
    name: '安全中心',
    icon: '🛡️',
    shortDesc: '动态验证码 App，替代 Google Authenticator，支持加密备份',
    tags: ['移动端', 'Android', '安全'],
    color: '#f85149'
  },
  {
    id: 'rbump',
    name: 'rbump',
    icon: '🔢',
    shortDesc: '企业级版本管理工具，零 Node 依赖，支持单包和 Monorepo',
    tags: ['CLI', 'Rust', '开发者工具'],
    color: '#a5d6ff'
  },
  {
    id: 'uikit',
    name: 'ui-kit',
    icon: '🧩',
    shortDesc: '基于 egui 的 UI 组件库，令牌化主题，52 个开箱即用组件',
    tags: ['组件库', 'Rust', 'egui'],
    color: '#79c0ff'
  }
])

const keyword = ref('')

const filtered = computed(() => {
  if (!keyword.value.trim()) return projects.value
  const kw = keyword.value.toLowerCase().trim()
  return projects.value.filter(p =>
    p.name.toLowerCase().includes(kw) ||
    p.shortDesc.toLowerCase().includes(kw) ||
    p.tags.some(t => t.toLowerCase().includes(kw))
  )
})

function goProject(id) {
  router.push(`/${id}`)
}
</script>

<template>
  <div class="home">
    <header class="hero">
      <div class="hero-inner">
        <div class="brand">
          <span class="brand-icon">✦</span>
          <span class="brand-name">supbose</span>
        </div>
        <h1 class="hero-title">
          项目使用指南
        </h1>
        <p class="hero-subtitle">
          个人开发的各类工具与应用，涵盖桌面端、Web、移动端与命令行工具
        </p>
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input
            v-model="keyword"
            type="text"
            placeholder="搜索项目名称、描述或标签..."
          />
        </div>
      </div>
    </header>

    <main class="projects-grid">
      <TransitionGroup name="list">
        <div
          v-for="project in filtered"
          :key="project.id"
          class="project-card"
          @click="goProject(project.id)"
        >
          <div class="card-header">
            <span class="card-icon">{{ project.icon }}</span>
            <h2 class="card-title">{{ project.name }}</h2>
          </div>
          <p class="card-desc">{{ project.shortDesc }}</p>
          <div class="card-tags">
            <span v-for="tag in project.tags" :key="tag" class="mini-tag">{{ tag }}</span>
          </div>
          <div class="card-action">
            查看详情 →
          </div>
        </div>
      </TransitionGroup>

      <div v-if="filtered.length === 0" class="empty-state">
        <span class="empty-icon">🔍</span>
        <p>没有找到匹配的项目</p>
      </div>
    </main>

    <footer class="footer">
      <p>© supbose · 项目使用文档</p>
    </footer>
  </div>
</template>

<style lang="less" scoped>
.home {
  min-height: 100vh;
  background: var(--bg);
}

.hero {
  position: relative;
  padding: 80px 24px 60px;
  background:
    radial-gradient(ellipse 80% 50% at 50% -20%, rgba(76, 154, 243, 0.15), transparent),
    linear-gradient(180deg, #121826 0%, #0d1117 100%);
  border-bottom: 1px solid var(--border);
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle at 30% 30%, rgba(76, 154, 243, 0.05) 0%, transparent 50%);
    pointer-events: none;
  }
}

.hero-inner {
  max-width: 720px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  background: rgba(76, 154, 243, 0.1);
  border: 1px solid rgba(76, 154, 243, 0.3);
  border-radius: 20px;
  margin-bottom: 28px;

  .brand-icon {
    color: var(--primary);
  }

  .brand-name {
    font-size: 14px;
    font-weight: 600;
    color: var(--primary);
    letter-spacing: 1px;
  }
}

.hero-title {
  font-size: 2.8em;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 16px;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.hero-subtitle {
  font-size: 1.05em;
  color: var(--text-dim);
  line-height: 1.6;
  margin-bottom: 36px;
}

.search-box {
  position: relative;

  .search-icon {
    position: absolute;
    left: 16px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 16px;
    opacity: 0.6;
  }

  input {
    width: 100%;
    padding: 14px 16px 14px 46px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    color: var(--text);
    font-size: 15px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;

    &::placeholder {
      color: var(--text-dim);
    }

    &:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(76, 154, 243, 0.15);
    }
  }
}

.projects-grid {
  max-width: 1080px;
  margin: 0 auto;
  padding: 48px 24px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.project-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  cursor: pointer;
  transition: all 0.25s ease;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--primary), transparent);
    opacity: 0;
    transition: opacity 0.25s;
  }

  &:hover {
    transform: translateY(-3px);
    border-color: rgba(76, 154, 243, 0.4);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.4);

    &::before {
      opacity: 1;
    }

    .card-action {
      color: var(--primary);
      transform: translateX(4px);
    }
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.card-icon {
  font-size: 28px;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(76, 154, 243, 0.1);
  border-radius: var(--radius-sm);
}

.card-title {
  font-size: 1.15em;
  font-weight: 600;
  color: var(--text);
  margin: 0;
}

.card-desc {
  font-size: 14px;
  color: var(--text-dim);
  line-height: 1.55;
  margin-bottom: 14px;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 14px;
}

.mini-tag {
  font-size: 11px;
  padding: 2px 8px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border);
  border-radius: 10px;
  color: var(--text-dim);
}

.card-action {
  font-size: 13px;
  color: var(--text-dim);
  font-weight: 500;
  transition: all 0.2s;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
  color: var(--text-dim);

  .empty-icon {
    font-size: 40px;
    display: block;
    margin-bottom: 12px;
    opacity: 0.5;
  }
}

.footer {
  text-align: center;
  padding: 32px 24px;
  color: var(--text-dim);
  font-size: 13px;
  border-top: 1px solid var(--border);
}

.list-enter-active,
.list-leave-active {
  transition: all 0.3s ease;
}
.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

@media (max-width: 640px) {
  .hero {
    padding: 48px 20px 40px;
  }

  .hero-title {
    font-size: 2em;
  }

  .projects-grid {
    padding: 24px 16px;
    gap: 16px;
  }

  .project-card {
    padding: 20px;
  }
}
</style>
