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
      <h2>项目定位</h2>
      <p>
        青数安全中心（包名 com.qingshu.securitycenter）是一款本地优先的 Android 身份与隐私守护工具，
        可替代 Google Authenticator、Microsoft Authenticator 等同类工具。
      </p>
      <p>
        它在本机生成一次性验证码用于各类网站的二次验证，并提供扫码确认登录、应用锁、加密备份与在线升级等功能。
        所有密钥使用 SQLCipher 加密保存在本机，不上传任何第三方服务器。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>立项背景：待补充。</p>
      <p>
        目标是把「动态验证码 + 扫码登录 + 应用锁 + 令牌备份」集中到一个本地优先的 App 中，
        在替代短信验证码、防 SIM 卡劫持的同时，保证密钥不出本机，并支持换机不丢码与纯本地离线使用。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li><strong>打开即出码</strong> — 验证码在本机生成，不需要登录也不需要联网</li>
        <li><strong>多种添加方式</strong> — 扫码、粘贴 otpauth:// 链接、手动输入 Base32 密钥</li>
        <li><strong>TOTP / HOTP / Steam</strong> — 支持三种验证码格式，满足不同网站需求</li>
        <li><strong>应用锁</strong> — 系统验证（指纹 / 人脸 / 设备凭据）+ 应用锁密码双通道</li>
        <li><strong>加密备份</strong> — 本机加密 .qsc 文件，或同步到自建的 GitHub / Gitee 私有仓库</li>
        <li><strong>扫码登录确认</strong> — 手机确认 PC 端扫码登录请求，带来源校验、防钓鱼</li>
        <li><strong>纯本地模式</strong> — 关闭所有网络功能，只保留本地生成验证码</li>
        <li><strong>在线升级</strong> — 自动 + 手动检查更新，多地址故障转移，模态升级抽屉</li>
        <li><strong>多主题与多语言</strong> — 浅色 / 深色 / 跟随系统，多种主题色；简体中文 / English</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>为重要账号开启二次验证，替代短信验证码、防 SIM 卡劫持</li>
        <li>一个手机集中管理数十个网站的动态码</li>
        <li>在 PC 端扫码登录时，用手机免密确认，拒绝来源异常的钓鱼请求</li>
        <li>换手机 / 重装前备份令牌，并在多设备间通过私有仓库同步</li>
        <li>高隐私诉求或临时离线场景，开启纯本地模式仅保留本机功能</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>令牌用 SQLCipher 本机加密，不上传任何第三方服务器</li>
        <li>进入「令牌」页开启防截屏（窗口安全标志），截图 / 录屏为黑屏，最近任务缩略图为空白</li>
        <li>验证码 / 扫码结果复制后 30 秒自动从剪贴板清除，降低长期滞留泄露风险</li>
        <li>应用锁是进程级全屏遮挡：验证通过前任何内容都不可见、不可交互</li>
        <li>升级抽屉为模态：下载中遮罩吞掉背景点击，只能通过抽屉内按钮关闭 / 取消</li>
        <li>恢复按密钥去重合并，已存在的令牌自动跳过，不重复添加</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">系统版本</div>
          <div class="value">最低 Android 8.0（API 26）；推荐 / 目标版本 Android 16（API 36）</div>
        </div>
        <div class="info-item">
          <div class="label">所需权限</div>
          <div class="value">相机（扫码时）、安装未知来源应用（升级安装时，由系统授予）</div>
        </div>
        <div class="info-item">
          <div class="label">账号</div>
          <div class="value">令牌功能无需登录；扫码确认登录、云备份授权才需要账号</div>
        </div>
        <div class="info-item">
          <div class="label">云备份</div>
          <div class="value">需自有 GitHub / Gitee 私有仓库及对应令牌（PAT / 私人令牌）</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>安装后首次打开，进入首页「令牌」页</li>
        <li>点右上角「+」，选择添加方式（推荐扫码），也可粘贴链接或手动填 Base32 密钥</li>
        <li>对着网站上的二维码扫描，自动识别并入库（已存在会提示不重复添加）</li>
        <li>验证码按周期自动刷新（TOTP 每 30 秒），轻点卡片即可复制</li>
        <li>登录网站时粘贴验证码；需要保护时在「我的 → 应用锁」开启验证</li>
        <li>换机前在「我的 → 云备份」导出本机 .qsc 或绑定私有仓库同步</li>
      </ol>
      <div class="info-grid" style="margin-top: 16px;">
        <div class="info-item">
          <div class="label">TOTP（最常见）</div>
          <div class="value">每 30 秒自动刷新，卡片右上圆环显示剩余时间</div>
        </div>
        <div class="info-item">
          <div class="label">HOTP（事件型）</div>
          <div class="value">不自动刷新，点「使用此码」手动触发，计数器 +1</div>
        </div>
        <div class="info-item">
          <div class="label">Steam</div>
          <div class="value">Steam 专用格式，固定 30 秒、字母码</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一：为重要账号开启二次验证 → 用扫一扫录入令牌 → 登录网站时粘贴 6 位动态码；
        公共场合注意遮挡屏幕，解锁后验证码以明文显示。
      </p>
      <p>
        场景二：在 PC 网页点「扫码登录」→ 手机扫二维码 → 应用弹出来源确认卡片 → 核对网站 / 设备是本人操作后点「确认登录」；
        若来源不在可信白名单会被直接拒绝，可随时取消（二维码约 120 秒有效）。
      </p>
      <p>
        场景三：换机前在「我的 → 云备份」绑定自己的 GitHub 私有仓库并设置备份密码，联网自动同步；
        新机登录后「恢复最近备份」，已存在令牌自动跳过。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>备份密码忘了怎么办？</h4>
          <p>备份密码是唯一解密钥匙，不保存在远端、无任何找回手段，遗忘后对应备份永久无法解密。请记在可靠的密码管理器中，并在导出后立刻试恢复一次验证可用性。</p>
        </div>
        <div class="faq-item">
          <h4>删除令牌 / 删除仓库配置会怎样？</h4>
          <p>删除令牌只移除本机记录，历史备份文件不会被删除；删除仓库配置只清本机配置与授权令牌，远端仓库里的备份文件仍在。</p>
        </div>
        <div class="faq-item">
          <h4>应用锁保护什么？忘记密码怎么办？</h4>
          <p>它是「进入门槛」、不加密数据本身，解锁后验证码仍明文显示。忘记密码可用系统验证兜底关闭 / 改密码；若设备也无系统验证，只能清除应用数据（会丢失本机令牌，务必提前备份）。</p>
        </div>
        <div class="faq-item">
          <h4>纯本地模式的影响？</h4>
          <p>开启后更新检查 / 下载、登录 / 注册 / 扫码确认、云端备份停止；令牌增删改出码、应用锁、本机 .qsc 备份正常。这是应用层限制，不影响设备上其它应用。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 密钥即凭证：删除应用或重装前务必先备份令牌。若二维码来源不在可信白名单，应用会提示「来源校验未通过」，请务必确认确认卡片中的网站是本人主动操作的。
      </p>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
  margin-top: 8px;
}

.info-item {
  padding: 12px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  .label {
    font-size: 12px;
    color: var(--text-mute);
    margin-bottom: 4px;
  }

  .value {
    font-size: 13px;
    color: var(--text-dim);
    line-height: 1.6;
  }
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

.tip {
  margin-top: 12px;
  padding: 12px 16px;
  background: rgba(248, 81, 73, 0.1);
  border: 1px solid rgba(248, 81, 73, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
