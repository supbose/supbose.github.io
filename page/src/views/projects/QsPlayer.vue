<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '音视频播放器 (qsPlayer)',
  icon: '🎬',
  iconBg: 'linear-gradient(135deg, rgba(210,153,34,0.22), rgba(210,153,34,0.06))',
  tagline: '基于 libmpv 的桌面音视频播放器，支持转码、裁剪与加密视频播放',
  tags: ['桌面端', 'Windows', 'Rust', '播放器', 'ffmpeg'],
  platform: 'Windows x64',
  version: 'v1.2.16',
  type: '桌面应用',
  lang: 'Rust + egui + libmpv'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        qsPlayer 是一款功能完备的桌面音视频播放器，底层基于 libmpv（mpv 播放器的开发库），
        上层使用 Rust + egui 自绘界面。除了基础的播放能力外，还集成了视频转码压缩、
        视频裁剪、加密视频容器等实用工具。
      </p>
      <p>
        整个产品拆分为多个独立的可执行程序：播放器主窗口、转码工具、裁剪工具、
        加密容器工具、加密库列表工具、系统托盘进程。各工具之间通过同目录协作。
      </p>
    </section>

    <section class="section-card">
      <h2>包含的工具</h2>
      <ul class="feature-list">
        <li><strong>qsPlayer</strong> — 主播放器，打开文件 / 拖放播放 / 命令行传参</li>
        <li><strong>qsTranscode</strong> — 视频/音频格式转换与压缩</li>
        <li><strong>qsCut</strong> — 视频裁剪，精确时间点剪切成新文件</li>
        <li><strong>qsVault</strong> — 加密视频容器，将敏感视频加密存储并解密播放</li>
        <li><strong>qsVaultList</strong> — 加密库列表管理，批量加密/解密</li>
        <li><strong>qsTray</strong> — 系统托盘，后台常驻时快速拉起播放器</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>播放器功能</h2>
      <ul class="feature-list">
        <li>硬件解码自动启用（NVDEC / DXVA），GPU 直出无 CPU 拷贝</li>
        <li>支持几乎所有常见音视频格式（MP4 / MKV / MOV / WebM 等）</li>
        <li>窗口拖放直接播放，支持同时拖入多个文件加入播放列表</li>
        <li>显示时长、分辨率、编码器、丢帧率等播放信息</li>
        <li>空格键播放/暂停，方向键快进快退，F 全屏，M 静音</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>转码功能</h2>
      <p>播放器窗口点击控制条上的「转码」按钮即可打开转码工具，当前播放的视频会自动带入转码列表。</p>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">视频输出格式</div>
          <div class="value">MP4 / MKV / MOV / AVI / WebM</div>
        </div>
        <div class="info-item">
          <div class="label">音频输出格式</div>
          <div class="value">MP3 / M4A / AAC / WAV / OGG / FLAC</div>
        </div>
        <div class="info-item">
          <div class="label">质量控制</div>
          <div class="value">CRF 质量模式 / 固定码率</div>
        </div>
        <div class="info-item">
          <div class="label">硬件加速</div>
          <div class="value">自动探测 GPU 编码器</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>快捷键</h2>
      <table class="kbd-table">
        <tbody>
          <tr><td><kbd>Space</kbd></td><td>播放 / 暂停</td></tr>
          <tr><td><kbd>←</kbd> / <kbd>→</kbd></td><td>快退 / 快进 5 秒</td></tr>
          <tr><td><kbd>↑</kbd> / <kbd>↓</kbd></td><td>音量增 / 减</td></tr>
          <tr><td><kbd>M</kbd></td><td>静音开关</td></tr>
          <tr><td><kbd>F</kbd></td><td>全屏开关</td></tr>
          <tr><td><kbd>Ctrl</kbd> + <kbd>O</kbd></td><td>打开文件对话框</td></tr>
          <tr><td><kbd>Esc</kbd></td><td>退出全屏 / 关闭弹窗</td></tr>
        </tbody>
      </table>
    </section>

    <section class="section-card">
      <h2>加密视频 (qsVault)</h2>
      <p>
        qsVault 可以把普通视频文件加密成 <code>.qsv</code> 容器，加密后的视频需要通过 qsVault 解锁后才能播放，
        解密后的视频数据直接传给播放器，不会在磁盘上留下明文。
      </p>
      <p>
        支持两种加密模式：<strong>单密码模式</strong>（加密时设置一个口令）和 <strong>许可证 + TOTP</strong>（更安全的授权模式）。
      </p>
      <p class="tip">
        ⚠️ 加密口令一旦丢失无法找回，请务必妥善保存并提前做好备份。
      </p>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.kbd-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 8px;

  td {
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 14px;

    &:first-child {
      width: 160px;
    }

    &:last-child {
      color: var(--text-dim);
    }
  }

  tr:last-child td {
    border-bottom: none;
  }
}

.tip {
  margin-top: 12px;
  padding: 12px 16px;
  background: rgba(210, 153, 34, 0.1);
  border: 1px solid rgba(210, 153, 34, 0.3);
  border-radius: var(--radius-sm);
  color: var(--warning);
  font-size: 13px;
}
</style>
