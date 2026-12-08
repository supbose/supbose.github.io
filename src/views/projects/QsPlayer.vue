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
      <h2>项目定位</h2>
      <p>
        qsPlayer 是一款基于 libmpv + egui 的桌面音视频播放器。解码、音画同步、seek 与硬件解码全部交给 mpv，
        本项目只负责窗口、控件与交互。除基础播放外，还集成了视频转码压缩、裁剪与加密视频容器等工具。
      </p>
      <p>
        产品拆分为多个独立可执行程序（播放器主窗口、转码、裁剪、加密容器、加密库列表、系统托盘），各工具之间通过同目录 sibling exe 或收件箱目录协作，不共享进程内存。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>立项背景：待补充。</p>
      <p>
        技术选型上刻意让画面经 mpv render API 直出 GPU 纹理、无 CPU 拷贝，因此禁用 wgpu、只启用 glow（OpenGL）。
        目标是提供一套轻量、自绘控件的播放工作台，把播放、转码、裁剪、加密播放统一在一个绿色分发包里，并支持静态 CRT、免装运行时库。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li><strong>qsPlayer</strong> — 主播放器，打开文件 / 命令行传参 / 窗口拖放，底部状态栏显示时长、分辨率、编码器、丢帧</li>
        <li><strong>qsTranscode</strong> — 视频/音频格式转换与压缩，批量四态主按钮、进程级挂起实现真暂停</li>
        <li><strong>qsCut</strong> — 视频裁剪，按时间点剪切生成新文件</li>
        <li><strong>qsVault / qsVaultList</strong> — 把媒体加密为 .qsv 容器，经 qsv:// 协议解锁播放，明文不落盘；配套加密库列表</li>
        <li><strong>qsTray</strong> — 系统托盘，后台常驻时快速拉起或激活播放器</li>
        <li>播放列表与歌词面板，支持连播模式、进度拖动、音量、倍速与全屏</li>
        <li>自绘 UI 模版（设计令牌 → 基础组件 → 页面模板），转码窗口已整体套用</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>本地音视频播放，尤其是需要硬件解码零拷贝输出的场景</li>
        <li>批量转码压缩：视频重编码、视频抽音轨成 MP3、统一文件格式</li>
        <li>按时间点裁剪视频片段</li>
        <li>把敏感视频加密成 .qsv 容器后分发，解锁播放且明文不落盘</li>
        <li>开发调试：用 --uitpl / --demo 等参数查看 UI 模版与转码窗口示例数据</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>libmpv2 v7.0 + eframe 0.37（default-features = false + glow），画面经 GPU 纹理直出</li>
        <li>多 exe 以 sibling exe / 临时收件箱目录协作，收件箱请求文件写 .tmp 再 rename 成 .txt，支持非 UTF-8 路径无损传递</li>
        <li>批量转换主按钮四态：全部转换 → 全部暂停 → 继续转码 → 停止中…；暂停为进程级挂起 ffmpeg，.part 保留、恢复后续写</li>
        <li>内置 HarmonyOS Sans SC 三字重字体，按「exe 同级/fonts → 源码目录 → cwd」顺序探测，缺失自动回退系统字体</li>
        <li>静态链接 MSVC CRT，干净 Windows 10 无需安装 VC++ 运行库；随包携带 vulkan-1.dll 等运行时</li>
        <li>转码输出格式同时决定封装器、编码器与扩展名，不兼容组合在下拉中置灰，编码前另有预检</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">操作系统</div>
          <div class="value">Windows 10 / 11（x64）；CI 用 cargo-xwin 交叉编译，无需安装 Visual Studio</div>
        </div>
        <div class="info-item">
          <div class="label">mpv 运行时</div>
          <div class="value">需 libmpv-2.dll 与 MSVC 格式 mpv.lib（脚本由 dll 生成），build.rs 自动复制 dll 与字体</div>
        </div>
        <div class="info-item">
          <div class="label">运行库</div>
          <div class="value">exe 静态 CRT；libmpv-2.dll 仍依赖系统 UCRT（Win10 自带），精简系统需先补 Windows Update</div>
        </div>
        <div class="info-item">
          <div class="label">分发布局</div>
          <div class="value">6 个 exe 与 fonts/ 放主目录；libmpv-2.dll、vulkan-1.dll、d3dcompiler_47.dll 放 bin/ 子目录</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>准备 mpv 运行时到 lib/（dll + 头文件），运行脚本生成 lib/mpv.lib</li>
        <li>cargo build 或 cargo build --release；build.rs 自动复制 dll 与字体</li>
        <li>cargo run 启动，或 cargo run -- "D:\path\to\movie.mp4" 命令行直接打开；也可拖放文件到窗口</li>
        <li>播放条点「转码」拉起 qsTranscode（当前文件自动带入），工具箱「剪裁」拉起 qsCut</li>
        <li>用 qsVault 加密媒体为 .qsv，解锁后经 qsv:// 协议播放</li>
      </ol>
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
      <h2>典型应用示例</h2>
      <p>
        场景一：播放 H.265 / 部分 MKV 等播放器内核不支持的格式时，点失败提示中的「本地转码后播放」，
        qsPlayer 用内置 ffmpeg 先转成兼容格式（如 H264 + MP4）再自动播放。
      </p>
      <p>
        场景二：把多个视频拖入 qsTranscode，目标选纯音频 MP3、音频编码「保持原始」批量提交；
        运行中可点「全部暂停」保留 .part，稍后「继续转码」接着写同一文件。
      </p>
      <p>
        场景三：用 qsVault 把敏感视频加密成 .qsv 容器，解锁后明文直接送入播放器、不落磁盘；删除源文件仅在重新解锁成品并逐字节校验一致后才执行。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>为什么必须禁用 wgpu、只用 glow？</h4>
          <p>mpv 的 render API 只支持 OpenGL。若同时启用 wgpu，画面要绕一圈系统内存才能送进 UI，硬件解码的零拷贝优势全部作废。</p>
        </div>
        <div class="faq-item">
          <h4>字体与分发包要注意什么？</h4>
          <p>egui 0.37 不认 woff2，须先转成 ttf；内置字体缺失会回退系统字体。发布包 bin/ 相对位置不能改，vulkan-1.dll 是 libmpv 静态导入，缺失会无窗口静默退出。</p>
        </div>
        <div class="faq-item">
          <h4>加密播放的保护边界是什么？</h4>
          <p>能挡第三方播放器 / ffprobe 直读与离线爆破提速；挡不住同账户进程读内存、翻拍 / HDMI 采集、播放中篡改。口令丢失不可恢复。</p>
        </div>
        <div class="faq-item">
          <h4>打包与许可？</h4>
          <p>用 npm run package 按白名单出包，不要直接压缩整个 dist/ 目录。mpv 主体 GPLv2+，闭源分发前需评估；libmpv-2.dll 约 121 MB。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 当前版本不提供任何防截屏能力：F4 的防截屏、失焦遮罩、记住密码、主窗口「加密播放」入口均未实现，屏幕内容可被 OBS、Win+Shift+S、任务栏缩略预览正常捕获。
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

.kbd-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 8px;

  td {
    padding: 8px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 14px;

    &:first-child { width: 160px; }
    &:last-child { color: var(--text-dim); }
  }

  tr:last-child td { border-bottom: none; }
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
  background: rgba(210, 153, 34, 0.1);
  border: 1px solid rgba(210, 153, 34, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
