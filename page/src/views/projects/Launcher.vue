<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '通用启动器 (Launcher)',
  icon: '🚀',
  iconBg: 'linear-gradient(135deg, rgba(126,231,135,0.22), rgba(126,231,135,0.06))',
  tagline: '通用程序下载安装器，支持自更新、必要库检测与离线安装',
  tags: ['桌面端', 'Windows', 'Rust', '启动器'],
  platform: 'Windows x64',
  version: 'v1.1.4',
  type: '桌面应用',
  lang: 'Rust + Wind UI'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目定位</h2>
      <p>
        通用启动器是一款面向 Windows 的程序分发与安装工具（QsLtd 独立更新程序），可从指定更新源下载客户端、检测并安装必要运行库，
        完成安装后继续自更新到最新版本。它把「检测 → 下载 → 校验 → 解压安装 → 启动」的完整链路做成统一界面。
      </p>
      <p>
        设计目标是让最终用户「一键安装、自动更新」——无需手动下载安装包，也无需关心 VC++ 运行时或 WebView2 等依赖，启动器会在后台自动处理。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>
        本项目为 QsLtd 独立更新程序，已从早期的 egui/eframe 实现迁移到 wind-ui-rust 作为唯一 UI 方案；业务逻辑核心 src-core 原样复用、未改动任何业务代码。
      </p>
      <p>
        目标是按 UI 设计方案落地 11 个状态屏，并提供断点续传、自动重试、失败回滚、强制更新阻断等可靠能力，为终端用户提供流畅的更新体验。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>自动检测系统缺少的必要运行库（如 WebView2、VC++ Runtime）并提示安装</li>
        <li>从更新源下载最新版本客户端，支持 HTTP Range 断点续传与真暂停 / 恢复</li>
        <li>自动重试退避、多镜像故障转移，网络抖动时切换备用清单地址</li>
        <li>SHA256 整包 + 分卷双重校验，防止下载内容损坏或被篡改</li>
        <li>一键安装客户端到用户目录，自动创建桌面快捷方式；安装失败自动回滚到上一版本</li>
        <li>服务端 min_version / force_update 驱动的强制更新阻断，支持 CVE 级安全补丁推送</li>
        <li>托盘浮窗 + 34px 胶囊双通道，切到后台只收起不取消；Ctrl+Alt+F/C 快捷键兜底</li>
        <li>离线安装模式：携带完整安装包，无需联网；后台清理残留 .part 分片与日志轮转</li>
        <li>配套 src-pkgtool 更新包打包工具：分卷 zip、sha256、多项目 SQLite 存储</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>Windows 桌面程序的首次安装与后续自动更新分发</li>
        <li>网络不稳定、需要断点续传与镜像容灾的下载更新</li>
        <li>需要强制推送安全补丁（CVE 级）的软件升级场景</li>
        <li>开发者制作更新包，并使用预览模式逐屏核对 11 个状态界面</li>
        <li>离线环境下用完整安装包进行部署</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>纯 Rust 实现，UI 层（src-windui，windui 信号驱动）与业务核心（src-core，321 单测）解耦</li>
        <li>11 个阶段共用单一状态机，生产链路全部可达；710×320 主窗口逐屏对齐设计稿</li>
        <li>暂停下载保留已下载分片，不丢流量；关窗拦截在安装态生效</li>
        <li>配置驱动的顺序化流程由 update.json 清单提供，含 size / changelog / parts / min_version / force_update 字段</li>
        <li>自提权安装（runas 副本自动重启）与单实例锁，避免重复运行</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">操作系统</div>
          <div class="value">Windows x64；安装到 {localappdata} 每用户目录，常规操作不请求 UAC</div>
        </div>
        <div class="info-item">
          <div class="label">运行依赖</div>
          <div class="value">日常使用无需 Python / Node；安装必要库（如 WebView2）时由系统弹出提示</div>
        </div>
        <div class="info-item">
          <div class="label">源码构建</div>
          <div class="value">Rust 工具链（文档标注 1.99.1 / edition 2024）、tokio 1；windui 为本地路径依赖 E:/test/wind-ui-rust-main</div>
        </div>
        <div class="info-item">
          <div class="label">打包工具</div>
          <div class="value">src-pkgtool 独立构建（被 workspace 排除，避免 profile 冲突）</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>首次运行启动器，自动检测系统环境和必要库</li>
        <li>如有缺失组件，按提示完成安装</li>
        <li>选择要安装的程序版本（默认最新稳定版）</li>
        <li>点「开始安装」，等待下载并自动安装完成；下载中可暂停或切到后台</li>
        <li>后续启动时自动检查更新，有新版本按提示升级；完成后点「立即重启」拉起目标程序</li>
      </ol>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>主界面</strong>
          <p>显示当前版本、目标版本、安装状态与进度；下载屏提供真暂停、切到后台与限速入口。</p>
        </div>
        <div class="ui-item">
          <strong>必要库检测</strong>
          <p>启动时自动运行，显示哪些组件已就绪、哪些需要安装。</p>
        </div>
        <div class="ui-item">
          <strong>日志面板</strong>
          <p>实时显示下载和安装日志，便于诊断异常。</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一（终端用户）：启动后检测到新版本 2.5.1（92 MB）→ 点「立即更新」→ 下载中可「暂停下载」保留分片，或「切到后台」由托盘胶囊显示进度 →
        校验通过后安装 → 点「立即重启」；若失败则自动回滚并提示重试或切换镜像源。
      </p>
      <p>场景二（开发者）：制作并核对更新包：</p>
      <pre><code>cargo build -p launcherclient-windui
cargo test -p qsltd-updater-core
launcherclient.exe --preview --stage 3 --screenshot artifacts/stage-3.png
cd src-pkgtool &amp;&amp; cargo build   # 制作分卷 zip + sha256 更新包</code></pre>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>启动器需要管理员权限吗？</h4>
          <p>常规操作都在当前用户目录下进行，不请求 UAC；仅安装必要库时由 Windows 弹出系统提示。自提权安装会使用 runas 副本自动重启。</p>
        </div>
        <div class="faq-item">
          <h4>下载缓存在哪里？旧版本正在运行怎么办？</h4>
          <p>缓存保存在 <code>%APPDATA%/Launcher/cache/</code>，安装完成后自动清理。提示旧版本运行时，先关闭窗口或在任务管理器结束进程，启动器会自动等待 5 秒。</p>
        </div>
        <div class="faq-item">
          <h4>离线安装怎么用？</h4>
          <p>从发布页下载完整「离线版」，运行时选择「离线模式」，启动器会从本地安装包安装，不需要联网。</p>
        </div>
        <div class="faq-item">
          <h4>有哪些待接 / 占位项？</h4>
          <p>「跳过此版本」、限速设置、查看日志 / 设置的完整行为等为待接项或仅打开 update.json；「取消 / 停止重试」为关窗退出语义。文案暂未外置为 JSON / 多语言。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 清单默认要求带 sha256，校验不通过会拒绝安装；放行开关仅限内网可信环境。强制更新由服务端字段驱动，错误 / 重试进度条颜色以交付截图的橄榄绿为基准。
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

.ui-guide {
  display: grid;
  gap: 12px;
  margin-top: 8px;
}

.ui-item {
  padding: 12px 16px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  strong {
    color: var(--text);
    display: block;
    margin-bottom: 4px;
    font-size: 14px;
  }

  p {
    margin: 0;
    font-size: 13px;
    color: var(--text-dim);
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
  background: rgba(126, 231, 135, 0.1);
  border: 1px solid rgba(126, 231, 135, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
