<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '青数安全中心 (qsc)',
  icon: '🛡️',
  iconBg: 'linear-gradient(135deg, rgba(248,81,73,0.22), rgba(248,81,73,0.06))',
  tagline: 'Android 动态验证码 App，替代 Google Authenticator，支持加密备份与扫码登录',
  tags: ['移动端', 'Android', '安全', '2FA'],
  platform: 'Android 手机',
  version: 'v1.0.15',
  type: '移动应用',
  lang: 'Kotlin + Jetpack Compose'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        青数安全中心是一款运行在 Android 手机上的动态验证码（TOTP）App，
        可以替代 Google Authenticator、Microsoft Authenticator 等同类工具。
      </p>
      <p>
        它不仅能生成 6/8 位一次性验证码用于各类网站的二次验证，还提供扫码确认登录、
        应用锁、加密备份与恢复等安全功能。所有密钥使用 SQLCipher 加密保存在本机，
        不上传任何服务器。
      </p>
    </section>

    <section class="section-card">
      <h2>核心功能</h2>
      <ul class="feature-list">
        <li><strong>打开即出码</strong> — 验证码在本机生成，不需要登录也不需要联网</li>
        <li><strong>多种添加方式</strong> — 扫码、粘贴 otpauth:// 链接、手动输入密钥</li>
        <li><strong>TOTP / HOTP / Steam</strong> — 支持三种验证码格式，满足不同网站需求</li>
        <li><strong>应用锁</strong> — 生物识别（指纹/人脸）+ 自定义密码双重保护</li>
        <li><strong>加密备份</strong> — 本机文件备份，或同步到自建的 GitHub / Gitee 仓库</li>
        <li><strong>扫码登录确认</strong> — 手机确认 PC 端扫码登录请求，杜绝自动通过</li>
        <li><strong>纯本地模式</strong> — 关闭所有网络功能，只保留本地生成验证码</li>
        <li><strong>多主题</strong> — 支持浅色/深色、跟随系统、多种主题色</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>快速上手</h2>
      <ol class="steps">
        <li>安装后首次打开，进入首页（令牌页）</li>
        <li>点击右上角「+」，选择添加方式（推荐扫码）</li>
        <li>对着网站上的二维码扫描，自动添加令牌</li>
        <li>验证码每 30 秒自动刷新，点按卡片即可复制</li>
        <li>登录网站时粘贴验证码到对应输入框</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>三种验证码类型</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">TOTP（最常见）</div>
          <div class="value">每 30 秒自动刷新，卡片右上圆环显示剩余时间</div>
        </div>
        <div class="info-item">
          <div class="label">HOTP（事件型）</div>
          <div class="value">不会自动刷新，点「使用此码」手动触发，计数器前进一次</div>
        </div>
        <div class="info-item">
          <div class="label">Steam</div>
          <div class="value">Steam 专用格式，固定 30 秒、5 位数字</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>备份与恢复</h2>
      <p>
        进入「设置」→「云备份」，可以选择本机文件备份或绑定 Git 仓库云备份。
      </p>
      <ul class="feature-list">
        <li><strong>本机备份</strong> — 导出加密的 <code>.qsc</code> 文件，换手机时导入</li>
        <li><strong>云备份</strong> — 绑定 GitHub/Gitee 仓库，令牌增删改自动同步</li>
        <li><strong>备份密码</strong> — 加密备份用的密码，不会保存在服务器，务必妥善记录</li>
      </ul>
      <p class="tip">
        ⚠️ 备份密码一旦丢失无法找回！建议记录在可靠的密码管理器中，导出后立刻试恢复一次验证可用性。
      </p>
    </section>

    <section class="section-card">
      <h2>安全设置建议</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>一定要登录吗？</h4>
          <p>不需要。生成验证码完全本地化。只有扫码确认登录、云备份授权才需要账号。</p>
        </div>
        <div class="faq-item">
          <h4>应用锁保护什么？</h4>
          <p>每次进入 App（冷启动或从后台切回）需验证身份。注意这是「进门验证」，解锁后验证码仍是明文显示，公共场合注意遮挡。</p>
        </div>
        <div class="faq-item">
          <h4>纯本地模式是什么？</h4>
          <p>开启后 App 不再联网，停止更新检查和登录功能。验证码生成、应用锁、本机备份等本地功能不受影响。</p>
        </div>
      </div>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.tip {
  margin-top: 12px;
  padding: 12px 16px;
  background: rgba(248, 81, 73, 0.1);
  border: 1px solid rgba(248, 81, 73, 0.3);
  border-radius: var(--radius-sm);
  color: var(--danger);
  font-size: 13px;
}

.faq {
  .faq-item {
    padding: 14px 0;
    border-bottom: 1px solid var(--border);

    &:last-child { border-bottom: none; }

    h4 {
      font-size: 14px;
      color: var(--text);
      margin: 0 0 6px 0;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: var(--text-dim);
      line-height: 1.6;
    }
  }
}
</style>
