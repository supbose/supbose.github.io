<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '聚合音乐 (QSM)',
  icon: '🎵',
  iconBg: 'linear-gradient(135deg, rgba(76,154,243,0.25), rgba(76,154,243,0.08))',
  tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端',
  tags: ['桌面端', 'Windows', 'Tauri', '音乐'],
  platform: 'Windows x64',
  version: '最新版',
  type: '桌面应用',
  lang: '前端 Vue3 / 后端 Rust + Python'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目定位</h2>
      <p>
        QSM 是一款 Windows 桌面聚合音乐客户端，由桌面界面（Tauri 2 + Vue 3）与本机音乐下载服务（Python / Flask，即 musicdl-server）两部分组成。
        一次关键词搜索即可并发检索数十个国内外音乐平台，找到歌曲后可直接在线试听、批量下载，并自带基于 ffmpeg 的音视频转码能力。
      </p>
      <p>
        应用内置后端服务，安装即可用；后端只监听本机回环地址，不对外网或局域网开放。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>立项背景：待补充。</p>
      <p>
        项目基于 musicdl 聚合搜索生态构建，目标是把「多平台搜歌 → 试听 → 下载 → 转码」整合进一个桌面应用，
        做到一次搜索、多平台结果，并通过内置后端降低部署门槛；同时提供 .py 插件与 .js 洛雪脚本扩展音源，覆盖内置平台之外的来源。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>多音源聚合搜索：结果以 SSE 流式返回，边搜边显示，支持音质与数据源筛选</li>
        <li>歌单链接解析：粘贴歌单地址即可导入整张歌单的歌曲</li>
        <li>在线播放：即点即放、歌词面板（逐行高亮 / 扫色跟唱）、播放队列与连播模式</li>
        <li>批量下载：勾选多首一键下载，支持下载队列、失败记录与自动搬运到下载目录</li>
        <li>音视频转码：内置 ffmpeg，支持抽音轨、重编码与分辨率 / 码率调整，可联动下载后自动转码</li>
        <li>自定义音源：导入 .py 插件或 .js 洛雪脚本，支持社区源仓库同步与下载代理</li>
        <li>音源测速：国内 / 海外 / 全部三档范围，服务端每 24 小时自动测速</li>
        <li>本机后端 API：健康检查、源列表、搜索、歌单解析、下载、测速、配置读写、打开文件夹等接口</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>在多个平台集中搜索并试听歌曲，免去逐平台切换</li>
        <li>批量下载并归档歌曲到本地目录</li>
        <li>把视频抽成纯音频 MP3，或统一转码下载文件的格式</li>
        <li>通过自定义脚本接入内置列表之外的音乐源</li>
        <li>以本机 HTTP API 方式被其它桌面程序或调试页面调用</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>数十个国内外音源并发搜索，按延迟优选可用源，单源失败不影响整体</li>
        <li>「即点即放」边取边播与「缓存后播放」两种模式可选，播放过的歌曲命中本机缓存秒开</li>
        <li>下载完成后自动搬运到下载目录，可配置下载后自动转码；同名文件递增序号、不覆盖</li>
        <li>自定义源以后台独立 worker 执行，与后端主体隔离；社区源仓库可自动检测更新</li>
        <li>服务端每 24 小时自动测速，结果同步到搜索页的数据源选择</li>
        <li>暗色 / 亮色 / 护眼三主题循环切换，偏好保存在本机</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">操作系统</div>
          <div class="value">Windows 10 / 11（x64），安装包内置后端服务</div>
        </div>
        <div class="info-item">
          <div class="label">后端服务</div>
          <div class="value">默认监听 127.0.0.1:52341，仅本机访问、无需认证</div>
        </div>
        <div class="info-item">
          <div class="label">源码运行 · 后端</div>
          <div class="value">Python（文档实测 3.14）并安装 requirements.txt 依赖；.js 洛雪源另需 Node.js</div>
        </div>
        <div class="info-item">
          <div class="label">源码运行 · 客户端</div>
          <div class="value">Node.js / Vite（Tauri 2 + Vue 3 前端）</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>启动应用（qsm.exe），后端自动拉起；侧边栏底部状态点变绿即已连接</li>
        <li>在「搜索」页输入歌曲名 / 歌手 / 专辑，选择音质与数据源后回车搜索</li>
        <li>点击结果的播放按钮或双击行即可试听；勾选多首后点「下载选中」批量下载</li>
        <li>在播放条管理播放 / 队列 / 歌词，在下载抽屉查看进度与已完成记录</li>
        <li>需要转换格式时，到「转码管理」拖入文件、设置参数并提交</li>
        <li>首次使用建议先到「设置 → 数据源测速」跑一轮，让搜索自动优选低延迟音源</li>
      </ol>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>快捷键</strong>
          <p>空格播放 / 暂停（输入框聚焦时不触发）；Alt + → 下一首、Alt + ← 上一首；↑ / ↓ 选择联想词；Esc 关闭弹窗或抽屉。</p>
        </div>
        <div class="ui-item">
          <strong>界面分区</strong>
          <p>顶部标题栏提供视频播放窗口与主题切换；左侧为搜索、转码管理与设置入口；底部常驻播放条与下载列表按钮。</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一：搜索「晴天」→ 试听后勾选目标版本 → 点「下载选中」，文件保存到 <code>用户目录\Downloads\qsm-download</code>；
        开启「下载后自动转码」后，会一并按选定档案转成 MP3。
      </p>
      <p>场景二：程序化调用后端（服务默认在本机 52341 端口）：</p>
      <pre><code>GET  /api/sources          # 获取可用音源
POST /api/search           # 关键词搜索（SSE 流式，收集 songs）
POST /api/download         # 将选中的歌曲对象原样回传，逐首下载
POST /api/open-folder      # 打开下载目录或文件所在目录</code></pre>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>后端「未连接」怎么办？</h4>
          <p>进入「设置 → 关于 → 后端操作」依次尝试「重启」「启动」；频繁失败可点「安装服务」注册为 Windows 服务（需管理员权限）。改过 API 地址时可点「恢复默认」。</p>
        </div>
        <div class="faq-item">
          <h4>搜索结果少 / 没有结果？</h4>
          <p>搜索页默认只展示测速达标（连接成功且延迟低于 30 秒）的源。手动跑一轮测速或点「全选」扩大范围；单个源对某个关键词无货属正常现象，换源或换词即可。</p>
        </div>
        <div class="faq-item">
          <h4>下载的歌曲保存在哪里？</h4>
          <p>默认在 <code>用户目录\Downloads\qsm-download</code>，可在「设置 → 下载目录」修改；不建议指向 NAS / 映射盘，网络波动可能导致下载或搬运失败。</p>
        </div>
        <div class="faq-item">
          <h4>导入自定义源需要注意什么？</h4>
          <p>.py 插件无额外依赖；.js 洛雪脚本需服务端安装 Node.js。导入即在服务端执行脚本代码，请只导入可信来源；在线导入需填脚本直链 URL。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 后端仅监听 127.0.0.1 且无任何认证，请勿通过代理或端口转发把它暴露到局域网 / 公网；否则任何能访问该端口的程序都可调用全部接口。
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
  background: rgba(76, 154, 243, 0.1);
  border: 1px solid rgba(76, 154, 243, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
