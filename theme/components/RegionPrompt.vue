<script setup>
// 地区提示弹窗：趣味活泼风格
// - 国外站 + 国内用户 → 提示回国内站
// - 国内站 + 国外用户 → 提示去国外站
// 用户选择「留在当前站」或关闭后，7 天内不再提示。
import { ref, onMounted } from 'vue'
import { site } from '../data/site'

const MEMORY_KEY = 'supbose-region-prompt-ts'
const MEMORY_DAYS = 7

const visible = ref(false)
const mode = ref('') // 'goForeign' | 'goCn'

const COPY = {
  goForeign: {
    emoji: '🌍',
    title: '检测到你从海外冲浪～',
    desc: '这边国内线路绕远路啦，国外站有专属加速通道，要不要瞬移过去？',
    action: '瞬移国外站 ✈️',
    dismiss: '留这儿逛逛',
    target: site.domains.foreign,
  },
  goCn: {
    emoji: '🏠',
    title: '嘿，你跑到国外站点啦～',
    desc: '检测到你人在国内，国内站走专线，速度更快哦，要不要搬回来？',
    action: '瞬移国内站 🚀',
    dismiss: '就在这逛',
    target: site.domains.cn,
  },
}

const copy = () => COPY[mode.value]

function remember() {
  localStorage.setItem(MEMORY_KEY, String(Date.now()))
}

function rememberDismiss() {
  remember()
  visible.value = false
}

function go() {
  const target = copy().target
  const host = window.location.hostname
  if (host === target) {
    visible.value = false
    return
  }
  // 保留当前路径与 hash，跳到对端域名
  window.location.href = `${window.location.protocol}//${target}${window.location.pathname}${window.location.search}${window.location.hash}`
}

onMounted(async () => {
  // 7 天内已做过选择 → 不再打扰
  const saved = Number(localStorage.getItem(MEMORY_KEY))
  if (saved && Date.now() - saved < MEMORY_DAYS * 24 * 60 * 60 * 1000) return

  const host = window.location.hostname
  const onForeign = host === site.domains.foreign || host === site.domains.github
  // GitHub Pages 只托管静态文件，跑不了边缘函数；跨站调用 foreign 站的 geo 接口
  const geoUrl = host === site.domains.github
    ? `https://${site.domains.foreign}/api/geo`
    : '/api/geo'

  try {
    const res = await fetch(geoUrl)
    if (!res.ok) return
    const geo = await res.json()

    // 国外站 + 国内用户 → 请回国内站；国内站 + 国外用户 → 引导去国外站
    if (onForeign && geo.isChina === true) {
      mode.value = 'goCn'
    } else if (!onForeign && geo.isChina === false) {
      mode.value = 'goForeign'
    } else {
      // 地区相符、无需提示：也记一次探测时间，避免每次访问都请求 /api/geo。
      // 用户所在地区通常稳定，7 天窗口内复用结果即可。
      remember()
      return
    }
    visible.value = true
  } catch {
    // geo 接口不可用 → 不弹窗，正常渲染
  }
})
</script>

<template>
  <Transition name="region-pop">
    <div v-if="visible" class="region-mask" @click.self="rememberDismiss">
      <div class="region-card" role="dialog" aria-modal="true" aria-label="地区切换提示">
        <button class="region-close" aria-label="关闭提示" @click="rememberDismiss">×</button>

        <div class="region-emoji">{{ copy().emoji }}</div>
        <h3 class="region-title">{{ copy().title }}</h3>
        <p class="region-desc">{{ copy().desc }}</p>

        <div class="region-actions">
          <button class="region-btn primary" @click="go">{{ copy().action }}</button>
          <button class="region-btn ghost" @click="rememberDismiss">{{ copy().dismiss }}</button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<style scoped lang="scss">
.region-mask {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--sp-24);
  background: var(--scrim);
  backdrop-filter: blur(6px);
}

.region-card {
  position: relative;
  width: min(380px, 100%);
  padding: var(--sp-32) 28px 26px;
  text-align: center;
  border: 1px solid var(--border-strong);
  border-radius: 16px;
  background: linear-gradient(160deg, var(--bg-elev-2), var(--bg-elev));
  box-shadow: 0 20px 60px var(--shadow-modal), 0 0 0 1px var(--accent-dim);
}

.region-close {
  position: absolute;
  top: 10px;
  right: 14px;
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  color: var(--text-mute);
  font-size: var(--fs-22);
  line-height: 1;
  cursor: pointer;
  border-radius: var(--radius-full);
  transition: color 0.18s, background 0.18s;

  &:hover {
    color: var(--text);
    background: var(--bg-hover);
  }
}

.region-emoji {
  font-size: var(--fs-44);
  line-height: 1;
  margin-bottom: 12px;
  animation: region-wobble 2.4s ease-in-out infinite;
}

.region-title {
  margin: 0 0 10px;
  font-size: var(--fs-2xl);
  font-weight: 700;
  color: var(--text);
  letter-spacing: 0.01em;
}

.region-desc {
  margin: 0 0 24px;
  font-size: var(--fs-md);
  line-height: 1.75;
  color: var(--text-dim);
}

.region-actions {
  display: flex;
  flex-direction: column;
  gap: var(--sp-10);
}

.region-btn {
  height: 40px;
  border-radius: var(--radius-xl);
  font-size: var(--fs-md);
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.16s, box-shadow 0.16s, background 0.16s, border-color 0.16s;

  &:active {
    transform: scale(0.97);
  }

  /* 按钮变体：primary / ghost 共用结构，@each 展开 */
  @each $variant in (primary, ghost) {
    &.#{$variant} {
      @if $variant == primary {
        border: 1px solid var(--accent);
        background: var(--accent);
        color: var(--ink-on-accent-2);
        box-shadow: 0 6px 20px var(--accent-glow);

        &:hover {
          box-shadow: 0 8px 26px var(--accent-glow);
          transform: translateY(-1px);
        }
      } @else {
        border: 1px solid var(--border-strong);
        background: transparent;
        color: var(--text-dim);

        &:hover {
          border-color: var(--accent);
          color: var(--accent);
        }
      }
    }
  }
}

@keyframes region-wobble {
  0%, 100% { transform: rotate(0deg) translateY(0); }
  50% { transform: rotate(-8deg) translateY(-3px); }
}

/* 过渡状态：进/出共用声明，用 @each 生成两组选择器 */
@each $phase in (enter-active, leave-active) {
  .region-pop-#{$phase} {
    transition: opacity 0.22s ease;

    .region-card {
      transition: transform 0.28s cubic-bezier(0.18, 0.89, 0.32, 1.28), opacity 0.22s ease;
    }
  }
}
@each $phase in (enter-from, leave-to) {
  .region-pop-#{$phase} {
    opacity: 0;

    .region-card {
      transform: translateY(18px) scale(0.94);
      opacity: 0;
    }
  }
}

@media (prefers-reduced-motion: reduce) {
  .region-emoji {
    animation: none;
  }
}
</style>
