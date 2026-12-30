# SunoSync 中文版 — AI 音乐库同步助手

> 本仓库 Fork 自社区分支 **[Caeldeth/SunoSync](https://github.com/Caeldeth/SunoSync)**（原项目作者 **[@InternetThot / sunsetsacoustic](https://github.com/sunsetsacoustic/SunoSync)**），在此基础上完成了**全套中文汉化**与**「星夜黑胶 / Midnight Studio」现代暗黑视觉重设计**。

## ✨ 本分支特性

- **全新「星夜黑胶」暗黑音乐界面**：采用深邃午夜蓝黑分层卡片、电光紫高亮交互、柔和圆角与高对比度层次，告别沉闷灰暗风格。
- **完整简体中文界面**：涵盖制作人仪表盘、批量下载、下载暂存区、精选曲库、已忽略列表、提示词灵感库、歌词侧边栏、元数据编辑器、偏好设置及 Chrome 配套扩展。
- **Windows 沉浸式深色标题栏**：在 Windows 10/11 上自动启用深色标题栏，视觉一体感更强。
- **中文字体优化**：统一采用 `Microsoft YaHei UI`（微软雅黑 UI），清晰锐利不发虚。
- **继承 Caeldeth 分支全部增强特性**：
  - 下载暂存区 / 精选曲库 / 已忽略列表三段式管理
  - Manifest 去重与 UUID 本地缓存（扫描极快，避免重复下载）
  - Chrome & Firefox 双浏览器自动同步 Token 扩展
  - 自动内嵌歌曲封面、歌词与完整 ID3 元数据（支持 MP3 / WAV）

## 🚀 快速启动（从源码运行）

### 环境要求
- **Python 3.10+**
- **VLC Media Player (64-bit)**（用于内置音频播放引擎）

### 安装与运行
```bash
git clone https://github.com/blockwhitegum/SunoSync.git
cd SunoSync
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Windows 用户也可直接双击根目录的 `Start_SunoSync.bat` 无黑窗启动。

## 🔌 安装浏览器自动同步扩展

1. 在 Chrome / Edge 地址栏输入 `chrome://extensions/`。
2. 打开右上角 **开发者模式**。
3. 点击 **加载已解压的扩展程序**，选择本项目的 `chrome_extension` 文件夹。
4. 登录 `suno.com` 后，扩展会自动把登录态同步给桌面客户端，无需手动复制 Cookie。

## 🙏 致谢
- 原项目作者：[sunsetsacoustic/SunoSync](https://github.com/sunsetsacoustic/SunoSync)
- 上游社区分支：[Caeldeth/SunoSync](https://github.com/Caeldeth/SunoSync)
