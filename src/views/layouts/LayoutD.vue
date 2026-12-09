<script setup>
import { projects } from '../../config/site'
import ProjectIcon from '../ProjectIcon.vue'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const kw = ref('')
const filtered = computed(() => projects.filter(p => !kw.value || (p.name + p.fullName + p.desc).toLowerCase().includes(kw.value.toLowerCase())))
</script>

<template>
  <div class="d-page fade-up">
    <!-- Hero 区 -->
    <section class="d-hero">
      <div class="hero-bg"></div>
      <div class="hero-grid"></div>
      <div class="hero-accent"></div>
      <div class="hero-main">
        <div class="hero-content">
          <div class="mono hero-meta">
            <span class="dot">●</span>
            <span>// projects / home</span>
            <span class="sep">·</span>
            <span class="count">{{ projects.length }} projects</span>
          </div>
          <h1 class="hero-title">项目使用指南</h1>
          <p class="hero-tag">个人开发工具 · 桌面 / Web / 移动 / CLI</p>
          <p class="hero-desc">覆盖桌面端、Web、移动端、命令行 — 功能介绍、操作流程与使用示例。</p>
          <div class="hero-actions">
            <button class="btn-primary mono" @click="$refs.listRef?.scrollIntoView({behavior:'smooth'})">浏览全部 →</button>
            <button class="btn-ghost mono" @click="router.push('/qsm')">快速体验</button>
          </div>
          <div class="hero-stats">
            <div v-for="s in [['8', '项目'], ['4', '平台'], ['12+', '功能模块']]" :key="s[1]" class="stat">
              <div class="stat-num mono">{{ s[0] }}</div>
              <div class="stat-label mono">{{ s[1] }}</div>
            </div>
          </div>
        </div>
        <div class="hero-side-deco">
          <div class="deco-code mono">
            <div class="deco-head">
              <span class="deco-dot r"></span><span class="deco-dot y"></span><span class="deco-dot g"></span>
              <span class="deco-title">user@home: ~/projects</span>
            </div>
            <div class="deco-body">
              <div class="deco-line"><span class="prompt">user@home</span>:<span class="path">~/projects</span> $ <span class="cmd">ls</span> <span class="arg">./projects</span></div>
              <div class="deco-line"><span class="dim">qsm</span>          <span class="accent">🎵 聚合音乐</span>       <span class="dim">[Tauri]</span></div>
              <div class="deco-line"><span class="dim">launcher</span>     <span class="accent">🚀 通用启动器</span>     <span class="dim">[Rust]</span></div>
              <div class="deco-line"><span class="dim">qsPlayer</span>     <span class="accent">🎬 音视频播放器</span>   <span class="dim">[Rust]</span></div>
              <div class="deco-line"><span class="dim">NavPanel</span>     <span class="accent">🔖 导航网站</span>       <span class="dim">[Python]</span></div>
              <div class="deco-line"><span class="dim">inno-kit</span>     <span class="accent">📦 安装包工具</span>     <span class="dim">[Rust]</span></div>
              <div class="deco-line"><span class="dim">qsc</span>          <span class="accent">🛡️ 安全中心</span>       <span class="dim">[Android]</span></div>
              <div class="deco-line"><span class="dim">rbump</span>        <span class="accent">🔢 版本管理</span>       <span class="dim">[Rust]</span></div>
              <div class="deco-line"><span class="dim">ui-kit</span>       <span class="accent">🧩 UI 组件库</span>      <span class="dim">[egui]</span></div>
              <div class="deco-line sep">—</div>
              <div class="deco-line"><span class="prompt">user@home</span>:<span class="path">~/projects</span> $ <span class="cmd">cat</span> <span class="arg">features/qsm.md</span></div>
              <div class="deco-line comment"># 聚合音乐 · 核心功能</div>
              <div class="deco-line">✓ <span class="str">多音源聚合搜索</span>  跨平台即时返回</div>
              <div class="deco-line">✓ <span class="str">歌单解析 & 测速</span>  自动匹配最优源</div>
              <div class="deco-line">✓ <span class="str">批量下载 / 收藏</span>    支持 FLAC · MP3</div>
              <div class="deco-line">✓ <span class="str">桌面端 Tauri</span>       Win · macOS · Linux</div>
              <div class="deco-line sep">—</div>
              <div class="deco-line"><span class="prompt">user@home</span>:<span class="path">~/projects</span> $ <span class="cmd">npm</span> <span class="arg">run dev</span></div>
              <div class="deco-line ok">✓ vite ready · http://localhost:5173</div>
              <div class="deco-line blink"><span class="prompt">user@home</span>:<span class="path">~/projects</span> $ <span class="cursor">▊</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 项目列表（整体居中容器） -->
    <div ref="listRef" class="d-list-wrap">
      <h2 class="d-section-title mono">// PROJECTS</h2>

      <div class="d-search">
        <span class="mono d-prompt">λ</span>
        <input v-model="kw" placeholder="搜索项目名 / 描述 / 标签 ..." />
      </div>

      <div class="d-list">
        <div
          v-for="(p, i) in filtered"
          :key="p.id"
          class="d-row"
          :style="{ '--row-accent': p.accent, animationDelay: `${0.04 * i}s` }"
          @click="router.push('/' + p.id)"
        >
          <span class="d-num mono">{{ String(i + 1).padStart(2, '0') }}</span>
          <span class="d-emoji"><ProjectIcon :icon="p.icon" :size="20" /></span>
          <div class="d-main">
            <div class="d-title">{{ p.name }} <span class="d-full">· {{ p.fullName }}</span></div>
            <div class="d-desc">{{ p.desc }}</div>
          </div>
          <div class="d-tags mono">
            <span v-for="t in p.tags" :key="t">{{ t }}</span>
          </div>
          <span class="d-action mono">view →</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style lang="less" scoped>
.d-page { padding-bottom: 80px; }

// 列表区：居中 + 限制最大宽度
.d-list-wrap {
  max-width: 860px;
  margin: 0 auto;
  padding: 48px 28px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.d-section-title { width: 100%; text-align: center; }

.d-hero {
  position: relative;
  padding: 72px 28px 60px;
  overflow: hidden;
  min-height: 460px;
  display: flex;
  align-items: center;
  justify-content: center;
}

// 主组：文字 + 代码块 一起居中
.hero-main {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 56px;
  flex: 0 0 auto;
}

.hero-content {
  width: min(600px, calc(100vw - 56px));
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.hero-bg {
  position: absolute; inset: 0;
  background: linear-gradient(180deg, var(--bg) 0%, var(--bg-elev) 100%);
}
.hero-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(34,211,238,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(34,211,238,0.04) 1px, transparent 1px);
  background-size: 56px 56px;
}
.hero-accent {
  position: absolute;
  top: -200px; right: -100px;
  width: 600px; height: 600px;
  background: radial-gradient(circle, rgba(34,211,238,0.15) 0%, transparent 70%);
  pointer-events: none;
}

.hero-meta {
  font-size: 11px;
  color: var(--text-mute);
  margin-bottom: 22px;
  letter-spacing: 0.1em;

  .dot { color: var(--accent); margin-right: 6px; }
  .sep { margin: 0 8px; color: var(--border-strong); }
  .count { color: var(--accent); }
}
.hero-title {
  font-size: 5.4em;
  font-weight: 800;
  letter-spacing: -0.04em;
  line-height: 0.95;
  margin-bottom: 8px;
  background: linear-gradient(180deg, #fff 0%, var(--accent) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero-tag { font-size: 16px; color: var(--text); font-weight: 600; margin-bottom: 10px; letter-spacing: 0.01em; }
.hero-desc { font-size: 14px; color: var(--text-dim); line-height: 1.7; margin-bottom: 24px; max-width: 100%; }

.hero-actions { display: flex; gap: 12px; margin-bottom: 32px; justify-content: center; }

.btn-primary, .btn-ghost {
  font-family: "Cascadia Code", Consolas, monospace;
  font-size: 13px;
  padding: 10px 22px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.18s;
  border: none;
}
.btn-primary {
  background: var(--accent);
  color: var(--bg);
  font-weight: 700;
  &:hover { transform: translateY(-1px); box-shadow: 0 4px 14px rgba(34,211,238,0.4); }
}
.btn-ghost {
  background: transparent;
  color: var(--text);
  border: 1px solid var(--border-strong);
  &:hover { border-color: var(--accent); color: var(--accent); }
}

.hero-stats { display: flex; gap: 48px; justify-content: center; }
.stat .stat-num { font-size: 22px; font-weight: 700; color: var(--text); }
.stat .stat-label { font-size: 10.5px; color: var(--text-mute); letter-spacing: 0.1em; margin-top: 2px; }

// 装饰代码块（现在是 flex child，跟 hero-content 一起居中）
.hero-side-deco {
  flex-shrink: 0;
  opacity: 0.9;
  filter: drop-shadow(0 8px 24px rgba(0,0,0,0.35));
}

.deco-code {
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 10px;
  overflow: hidden;
  width: 460px;
}
.deco-head {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 14px;
  background: var(--bg-elev);
  border-bottom: 1px solid var(--border);
}
.deco-dot { width: 10px; height: 10px; border-radius: 50%; }
.deco-dot.r { background: #ff5f56; }
.deco-dot.y { background: #ffbd2e; }
.deco-dot.g { background: #27c93f; }
.deco-title {
  margin-left: 8px;
  font-size: 11px;
  color: var(--text-mute);
  letter-spacing: 0.04em;
}
.deco-body {
  padding: 16px 20px 18px;
  font-size: 12.5px;
  line-height: 1.85;
}

// token 类
.deco-line { color: var(--text-dim); white-space: pre; }
.deco-line.sep { color: var(--border-strong); text-align: center; margin: 2px 0; }

.prompt   { color: var(--text-mute); }
.path     { color: var(--accent); }
.cmd      { color: var(--accent); font-weight: 600; }
.arg      { color: #93c5fd; }
.dim      { color: var(--text-mute); }
.accent   { color: #fcd34d; }
.comment  { color: var(--cmd-comment); font-style: italic; }
.str      { color: #a5f3fc; }
.ok       { color: var(--ok); }
.cursor   { color: var(--accent); }
.blink    { animation: blink 1s step-end infinite; }
@keyframes blink { 50% { opacity: 0; } }

// —— 列表区 ——
.d-section-title {
  font-size: 13px;
  color: var(--text);
  letter-spacing: 0.08em;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}
.d-search {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  background: var(--bg-elev-2);
  border: 1px solid var(--border);
  border-radius: 6px;
  margin-bottom: 24px;
  transition: all 0.2s;

  &:focus-within { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-dim); }

  .d-prompt { color: var(--accent); font-size: 16px; font-weight: 700; }
  input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text);
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 13.5px;
    &::placeholder { color: var(--text-mute); }
  }
}
.d-list { width: 100%; display: flex; flex-direction: column; gap: 6px; }

.d-row {
  display: grid;
  grid-template-columns: 40px 32px 1fr auto auto;
  gap: 14px;
  align-items: center;
  padding: 14px 18px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.18s ease;
  position: relative;
  overflow: hidden;
  animation: dFadeIn 0.4s ease both;

  &::before {
    content: "";
    position: absolute; left: 0; top: 0;
    width: 0; height: 2px;
    background: var(--row-accent);
    transition: width 0.25s ease;
  }

  &:hover {
    border-color: var(--row-accent);
    background: var(--bg-hover);
    transform: translateX(2px);
    &::before { width: 100%; }
    .d-num, .d-action { color: var(--row-accent); }
  }
}
.d-num { font-size: 12px; color: var(--text-mute); transition: color 0.18s; }
.d-emoji { font-size: 20px; text-align: center; }
.d-title { font-size: 14px; font-weight: 600; color: var(--text); }
.d-title .d-full { font-size: 13px; font-weight: 400; color: var(--text-dim); }
.d-desc { font-size: 12.5px; color: var(--text-dim); margin-top: 2px; }
.d-tags { font-size: 11px; color: var(--text-mute); display: flex; gap: 6px; }
.d-tags span { padding: 1px 7px; background: var(--bg); border: 1px solid var(--border); border-radius: 2px; }
.d-action { font-size: 11px; color: var(--text-mute); transition: color 0.18s; }

@keyframes dFadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 900px) {
  .hero-side-deco { display: none; }
  .d-row { grid-template-columns: 32px 1fr auto; }
  .d-num, .d-tags { display: none; }
}
@media (max-width: 600px) {
  .hero-title { font-size: 3.6em; }
  .d-hero { padding: 48px 20px 40px; }
}
</style>
