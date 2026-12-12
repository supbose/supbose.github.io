<script setup>
// qswui 专属的移动端组件预览窗（页面局部组件，不注册进站点 theme）。
// 用 iframe 加载随文档站一起发布的 qswui H5 demo 静态产物，在手机/平板外壳里
// 真实渲染 42 个组件。样式全部 scoped，且只在此页面出现，不影响其他项目文档。
import { computed, ref } from 'vue'

const props = defineProps({
  // demo 入口（相对站点根，走 withBase 需调用方自行处理；这里用绝对路径）
  src: { type: String, default: '/qswui-demo/index.html' },
})

const device = ref('mobile')
const collapsed = ref(false)
const copied = ref(false)
const frameWidth = computed(() => (device.value === 'mobile' ? '360px' : 'min(760px, 100%)'))
const devices = [
  { key: 'mobile', label: '手机' },
  { key: 'tablet', label: '平板' },
]

function openInNewTab() {
  if (typeof window !== 'undefined') window.open(props.src, '_blank', 'noopener')
}

async function copyLink() {
  if (typeof navigator === 'undefined' || !navigator.clipboard) return
  const url = typeof window !== 'undefined' ? window.location.origin + props.src : props.src
  try {
    await navigator.clipboard.writeText(url)
    copied.value = true
    window.setTimeout(() => { copied.value = false }, 1500)
  } catch {
    copied.value = false
  }
}
</script>

<template>
  <div class="qp" :class="{ 'qp--collapsed': collapsed }" :style="collapsed ? undefined : { width: frameWidth }">
    <div v-if="!collapsed" class="qp__bar">
      <span class="qp__title">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <rect x="1" y="1" width="6" height="6" rx="1.5" />
          <rect x="9" y="1" width="6" height="6" rx="1.5" />
          <rect x="1" y="9" width="6" height="6" rx="1.5" />
          <rect x="9" y="9" width="6" height="6" rx="1.5" />
        </svg>
        组件预览
      </span>
      <div class="qp__devices" role="group" aria-label="设备切换">
        <button
          v-for="d in devices"
          :key="d.key"
          class="qp__dev"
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
      <button class="qp__dev qp__link" title="在新窗口打开" aria-label="在新窗口打开" @click="openInNewTab">
        <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true">
          <path d="M14 4h6v6M20 4l-9 9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
          <path d="M18 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
        </svg>
      </button>
      <button class="qp__dev qp__copy" :title="copied ? '已复制' : '复制链接'" aria-label="复制链接" @click="copyLink">
        {{ copied ? '已复制' : '复制' }}
      </button>
      <button class="qp__dev qp__close" title="收起预览" aria-label="收起预览" @click="collapsed = true">
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
        </svg>
      </button>
    </div>

    <div v-if="!collapsed" class="qp__body">
      <div class="qp__frame" :class="`qp__frame--${device}`">
        <div class="qp__screen" :class="`qp__screen--${device}`">
          <div v-if="device === 'mobile'" class="qp__statusbar">
            <span class="qp__time">9:41</span>
            <span class="qp__notch" aria-hidden="true"></span>
            <span class="qp__indicators" aria-hidden="true">
              <svg viewBox="0 0 18 12" width="17" height="12"><rect x="0" y="8" width="3" height="4" rx="0.8" /><rect x="5" y="6" width="3" height="6" rx="0.8" /><rect x="10" y="3" width="3" height="9" rx="0.8" /><rect x="15" y="0" width="3" height="12" rx="0.8" /></svg>
              <svg viewBox="0 0 16 12" width="16" height="12"><path d="M8 11.2 5.8 8.7a3.4 3.4 0 0 1 4.4 0L8 11.2Z" /><path d="M8 5.6a6.6 6.6 0 0 1 4.7 1.9l1.4-1.6A8.8 8.8 0 0 0 8 3.3a8.8 8.8 0 0 0-6.1 2.6l1.4 1.6A6.6 6.6 0 0 1 8 5.6Z" /></svg>
              <svg viewBox="0 0 26 12" width="25" height="12"><rect x="0.5" y="0.5" width="21" height="11" rx="3" fill="none" stroke="currentColor" /><rect x="2.5" y="2.5" width="15" height="7" rx="1.5" /><rect x="23" y="4" width="2.5" height="4" rx="1" /></svg>
            </span>
          </div>
          <div class="qp__viewport">
            <iframe :src="src" class="qp__iframe" title="qswui 组件预览" loading="lazy" />
          </div>
          <div v-if="device === 'mobile'" class="qp__home" aria-hidden="true"></div>
        </div>
      </div>
    </div>

    <button v-else class="qp__reopen" @click="collapsed = false">
      <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
        <rect x="1" y="1" width="6" height="6" rx="1.5" /><rect x="9" y="1" width="6" height="6" rx="1.5" /><rect x="1" y="9" width="6" height="6" rx="1.5" /><rect x="9" y="9" width="6" height="6" rx="1.5" />
      </svg>
      组件预览
    </button>
  </div>
</template>

<style scoped>
.qp {
  border: 1px solid var(--vp-c-divider, #2a2e39);
  border-radius: 12px;
  background: var(--vp-c-bg-soft, #16181f);
  overflow: hidden;
}
.qp--collapsed { display: inline-block; width: auto !important; }
.qp__bar {
  display: flex; align-items: center; gap: 10px; height: 40px; padding: 0 12px;
  background: #2b2d31; color: #f2f2f2;
}
.qp__title { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; flex: 1; }
.qp__title svg { fill: currentColor; }
.qp__devices { display: inline-flex; gap: 2px; padding: 2px; border-radius: 7px; background: rgba(255,255,255,.08); }
.qp__dev {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 28px; height: 26px; padding: 0 6px; border: 0; border-radius: 5px;
  background: transparent; color: #b9bcc2; cursor: pointer; font-size: 12px;
  transition: background-color .15s ease, color .15s ease;
}
.qp__dev:hover { color: #fff; background: rgba(255,255,255,.12); }
.qp__dev.is-active { color: #fff; background: #4b8bf5; }
.qp__body { display: flex; justify-content: center; padding: 18px; }
.qp__frame { width: 100%; }
.qp__frame--mobile { padding: 10px; border-radius: 46px; background: linear-gradient(160deg,#3a3a3c,#111112); box-shadow: inset 0 0 0 2px #4a4a4c; }
.qp__frame--tablet { padding: 12px; border-radius: 24px; background: linear-gradient(160deg,#3a3a3c,#111112); box-shadow: inset 0 0 0 2px #4a4a4c; }
.qp__screen { width: 100%; display: flex; flex-direction: column; overflow: hidden; background: #fff; }
.qp__screen--mobile { aspect-ratio: 9 / 19.5; border-radius: 36px; }
.qp__screen--tablet { aspect-ratio: 4 / 3; border-radius: 20px; }
.qp__statusbar { position: relative; height: 44px; flex: 0 0 44px; display: flex; align-items: center; justify-content: space-between; padding: 0 22px; font-size: 13px; font-weight: 600; color: #1f2937; background: #fff; }
.qp__time { letter-spacing: .2px; }
.qp__notch { position: absolute; left: 50%; top: 0; transform: translateX(-50%); width: 108px; height: 26px; background: #111112; border-radius: 0 0 16px 16px; }
.qp__indicators { display: inline-flex; align-items: center; gap: 5px; }
.qp__indicators svg { fill: #1f2937; }
.qp__viewport { flex: 1 1 auto; min-height: 0; overflow: hidden; }
.qp__iframe { display: block; width: 100%; height: 100%; border: 0; background: #fff; }
.qp__home { flex: 0 0 4px; width: 108px; height: 4px; margin: 4px auto 8px; border-radius: 4px; background: #1f2937; opacity: .45; }
.qp__reopen { display: inline-flex; align-items: center; gap: 6px; padding: 8px 12px; font-size: 13px; color: var(--vp-c-text-1, #e5e7eb); background: transparent; border: 0; cursor: pointer; }
.qp__reopen svg { fill: currentColor; }
@media (max-width: 640px) { .qp { width: 100% !important; } }
</style>
