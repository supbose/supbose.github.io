<script setup>
// qswui 组件页专属的右侧固定多端预览窗（页面局部组件，不注册进站点 theme）。
// 行为照搬 qsw/ui 文档站 MobilePreview：fixed 右侧、手机/平板切换、iframe 带 #/组件名
// hash 加载对应 demo、可收起、可新窗口打开与复制链接。样式全部 scoped，只在本项目组件页出现。
import { computed, onMounted, ref } from 'vue'

const props = defineProps({
  // demo 入口（站点根绝对路径），调用方追加 #/组件名
  src: { type: String, default: '/qswui-demo/index.html' },
  // 组件 hash 名，如 alert、button、input-otp
  component: { type: String, required: true },
})

const device = ref('mobile')
const collapsed = ref(false)
const copied = ref(false)
const frameUrl = computed(() => `${props.src}#/${props.component}`)
const panelWidth = computed(() => (device.value === 'mobile' ? '340px' : '560px'))
const devices = [
  { key: 'mobile', label: '手机' },
  { key: 'tablet', label: '平板' },
]

function openInNewTab() {
  if (typeof window !== 'undefined') window.open(frameUrl.value, '_blank', 'noopener')
}

async function copyLink() {
  if (typeof navigator === 'undefined' || !navigator.clipboard) return
  const url = typeof window !== 'undefined' ? window.location.origin + frameUrl.value : frameUrl.value
  try {
    await navigator.clipboard.writeText(url)
    copied.value = true
    window.setTimeout(() => { copied.value = false }, 1500)
  } catch {
    copied.value = false
  }
}

// 窄屏（<=1080px）下右侧本页目录本就隐藏，预览窗改为常规文档内卡片，避免遮挡正文。
const floating = ref(true)
onMounted(() => {
  if (typeof window === 'undefined') return
  const mq = window.matchMedia('(max-width: 1080px)')
  const sync = () => { floating.value = !mq.matches }
  sync()
  mq.addEventListener ? mq.addEventListener('change', sync) : mq.addListener(sync)
})
</script>

<template>
  <div
    class="qcp"
    :class="{ 'qcp--collapsed': collapsed, 'qcp--inline': !floating }"
    :style="floating && !collapsed ? { width: panelWidth } : undefined">
    <div v-if="!collapsed" class="qcp__bar">
      <span class="qcp__title">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <rect x="1" y="1" width="6" height="6" rx="1.5" />
          <rect x="9" y="1" width="6" height="6" rx="1.5" />
          <rect x="1" y="9" width="6" height="6" rx="1.5" />
          <rect x="9" y="9" width="6" height="6" rx="1.5" />
        </svg>
        组件预览
      </span>
      <div class="qcp__devices" role="group" aria-label="设备切换">
        <button
          v-for="d in devices"
          :key="d.key"
          class="qcp__btn"
          :class="{ 'is-active': device === d.key }"
          :aria-pressed="device === d.key"
          :title="d.label"
          @click="device = d.key">
          <svg v-if="d.key === 'mobile'" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
            <rect x="7" y="2" width="10" height="20" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8" />
            <path d="M11 18.5h2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          </svg>
          <svg v-else viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
            <rect x="2" y="6" width="20" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8" />
            <path d="M11 16h2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
          </svg>
        </button>
      </div>
      <button class="qcp__btn" title="在新窗口打开" aria-label="在新窗口打开" @click="openInNewTab">
        <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true">
          <path d="M14 4h6v6M20 4l-9 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
          <path d="M18 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
        </svg>
      </button>
      <button class="qcp__btn qcp__copy" :title="copied ? '已复制' : '复制链接'" @click="copyLink">
        {{ copied ? '已复制' : '复制' }}
      </button>
      <button class="qcp__btn" title="收起预览" aria-label="收起预览" @click="collapsed = true">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
        </svg>
      </button>
    </div>

    <div v-if="!collapsed" class="qcp__body">
      <div class="qcp__frame" :class="`qcp__frame--${device}`">
        <div class="qcp__screen" :class="`qcp__screen--${device}`">
          <div v-if="device === 'mobile'" class="qcp__statusbar">
            <span class="qcp__time">9:41</span>
            <span class="qcp__notch" aria-hidden="true"></span>
            <span class="qcp__indicators" aria-hidden="true">
              <svg viewBox="0 0 18 12" width="17" height="12"><rect x="0" y="8" width="3" height="4" rx="0.8" /><rect x="5" y="6" width="3" height="6" rx="0.8" /><rect x="10" y="3" width="3" height="9" rx="0.8" /><rect x="15" y="0" width="3" height="12" rx="0.8" /></svg>
              <svg viewBox="0 0 16 12" width="16" height="12"><path d="M8 11.2 5.8 8.7a3.4 3.4 0 0 1 4.4 0L8 11.2Z" /><path d="M8 5.6a6.6 6.6 0 0 1 4.7 1.9l1.4-1.6A8.8 8.8 0 0 0 8 3.3a8.8 8.8 0 0 0-6.1 2.6l1.4 1.6A6.6 6.6 0 0 1 8 5.6Z" /></svg>
              <svg viewBox="0 0 26 12" width="25" height="12"><rect x="0.5" y="0.5" width="21" height="11" rx="3" fill="none" stroke="currentColor" /><rect x="2.5" y="2.5" width="15" height="7" rx="1.5" /><rect x="23" y="4" width="2.5" height="4" rx="1" /></svg>
            </span>
          </div>
          <div class="qcp__viewport">
            <iframe :src="frameUrl" class="qcp__iframe" :title="`${component} 组件预览`" loading="lazy" />
          </div>
          <div v-if="device === 'mobile'" class="qcp__home" aria-hidden="true"></div>
        </div>
      </div>
    </div>

    <button v-else class="qcp__reopen" @click="collapsed = false">
      <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
        <rect x="1" y="1" width="6" height="6" rx="1.5" /><rect x="9" y="1" width="6" height="6" rx="1.5" />
        <rect x="1" y="9" width="6" height="6" rx="1.5" /><rect x="9" y="9" width="6" height="6" rx="1.5" />
      </svg>
      组件预览
    </button>
  </div>
</template>

<style scoped>
.qcp {
  border: 1px solid var(--vp-c-divider, #2a2e39);
  border-radius: 12px;
  background: var(--vp-c-bg-soft, #16181f);
  overflow: hidden;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
}
.qcp:not(.qcp--inline) {
  position: fixed;
  right: 24px;
  top: 96px;
  z-index: 25;
  max-width: calc(100vw - 48px);
  max-height: calc(100vh - 120px);
  overflow-y: auto;
  transition: width 0.2s ease;
}
.qcp--collapsed { width: auto !important; }
.qcp--inline { width: 100% !important; margin: 18px 0; }
.qcp__bar {
  display: flex; align-items: center; gap: 10px; height: 40px; padding: 0 12px;
  background: #2b2d31; color: #f2f2f2;
  position: sticky; top: 0; z-index: 1;
}
.qcp__title { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; flex: 1; }
.qcp__title svg { fill: currentColor; }
.qcp__devices { display: inline-flex; gap: 2px; padding: 2px; border-radius: 7px; background: rgba(255,255,255,.08); }
.qcp__btn {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 28px; height: 26px; padding: 0 6px; border: 0; border-radius: 5px;
  background: transparent; color: #b9bcc2; cursor: pointer; font-size: 12px;
  transition: background-color .15s ease, color .15s ease;
}
.qcp__btn:hover { color: #fff; background: rgba(255,255,255,.12); }
.qcp__btn.is-active { color: #fff; background: #4b8bf5; }
.qcp__body { display: flex; justify-content: center; padding: 18px; }
.qcp__frame { width: 100%; }
.qcp__frame--mobile { padding: 10px; border-radius: 46px; background: linear-gradient(160deg,#3a3a3c,#111112); box-shadow: inset 0 0 0 2px #4a4a4c; }
.qcp__frame--tablet { padding: 12px; border-radius: 24px; background: linear-gradient(160deg,#3a3a3c,#111112); box-shadow: inset 0 0 0 2px #4a4a4c; }
.qcp__screen { width: 100%; display: flex; flex-direction: column; overflow: hidden; background: #fff; }
.qcp__screen--mobile { aspect-ratio: 9 / 19.5; border-radius: 36px; }
.qcp__screen--tablet { aspect-ratio: 4 / 3; border-radius: 20px; }
.qcp__statusbar { position: relative; height: 44px; flex: 0 0 44px; display: flex; align-items: center; justify-content: space-between; padding: 0 22px; font-size: 13px; font-weight: 600; color: #1f2937; background: #fff; }
.qcp__time { letter-spacing: .2px; }
.qcp__notch { position: absolute; left: 50%; top: 0; transform: translateX(-50%); width: 108px; height: 26px; background: #111112; border-radius: 0 0 16px 16px; }
.qcp__indicators { display: inline-flex; align-items: center; gap: 5px; }
.qcp__indicators svg { fill: #1f2937; }
.qcp__viewport { flex: 1 1 auto; min-height: 0; overflow: hidden; }
.qcp__iframe { display: block; width: 100%; height: 100%; border: 0; background: #fff; }
.qcp__home { flex: 0 0 4px; width: 108px; height: 4px; margin: 4px auto 8px; border-radius: 4px; background: #1f2937; opacity: .45; }
.qcp__reopen { display: inline-flex; align-items: center; gap: 6px; padding: 8px 12px; font-size: 13px; color: var(--vp-c-text-1, #e5e7eb); background: transparent; border: 0; cursor: pointer; }
.qcp__reopen svg { fill: currentColor; }
</style>
