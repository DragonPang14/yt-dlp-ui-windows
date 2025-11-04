

# YouTube 视频下载工具 (基于 yt-dlp) ——kg23_plus v0.1

本程序是在原有“YouTube 视频下载工具 (基于 yt-dlp) ” 基础上进行功能扩展，基础功能与原有功能一致，每个版本会增加相应的功能。

## 功能特点
V 0.1
- 增加了音频，视频文件自动合并功能，测试youtube和Bilibili都可以
- 增加了保留上次配置功能，再次打开后，将自动使用上次修改后的配置

## 前置要求

- Windows 操作系统
- Python 3.9 及以上版本
- yt-dlp（会自动检查并提示安装）
- 需要安装 ffmpeg（将ffmpeg.exe ffplay.exe ffprobe.exe 三个文件放在程序目录下）

## 安装与使用

1. 克隆本仓库：
   ```bash
   git clone https://github.com/你的用户名/your-repo-name.git
   cd your-repo-name
   ```

2. 安装依赖（如提示缺少组件）：
   ```bash
   pip install yt-dlp
   ```

3. 运行工具：
   ```bash
   python yt-dlp-ui-win.py
   ```

4. 使用步骤：
   - 输入 YouTube 视频或播放列表 URL
   - （可选）点击「验证 URL」确认是否为播放列表
   - **如需绕过年龄限制或机器人验证**：
     1. 启用「使用 Cookie」选项
     2. 粘贴从浏览器导出的 Cookie 字符串
   - 配置其他下载参数（代理、目录、质量等）
   - 点击「开始下载」即可

## Cookie 使用说明

### 如何获取 YouTube Cookie

1. 打开 Chrome 或 Firefox 浏览器并登录 YouTube
2. 安装 "EditThisCookie" 扩展程序：
   - [Chrome 应用商店](https://chrome.google.com/webstore/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg)
   - [Firefox 附加组件](https://addons.mozilla.org/en-US/firefox/addon/editthiscookie/)
3. 访问 YouTube 网站
4. 点击扩展图标，选择「Export」导出完整 Cookie
5. 复制导出的 SSID 字符串
6. 粘贴到工具的 Cookie 输入框中

### 注意事项

- Cookie 有有效期，过期后需要重新获取
- 不要分享你的 Cookie 给他人，避免账号安全风险
- 某些受版权保护的视频可能仍然无法下载
- 使用 Cookie 下载的内容请遵守相关法律法规

## 注意事项

- 部分视频可能因版权限制无法下载
- 大文件下载速度取决于网络状况和视频质量
- 播放列表下载时，文件名将自动添加序号（如「1 - 视频标题.mp4」）
- 代理设置默认为 `socks5://127.0.0.1:7890`，可根据实际代理修改

## 项目结构

```
youtube-downloader/
├── yt-dlp-ui-win.py       # 主程序文件
├── .gitignore             # Git忽略配置
└── README.md              # 说明文档
```

## 许可证

本项目基于 [MIT 许可证](LICENSE) 开源

## 声明

- 本工具仅用于学习和研究目的，下载视频请遵守 YouTube 服务条款及相关法律法规
- 视频版权归原作者所有，请勿用于商业用途

## 关于

本项目由 **Trae CN** 协助编写，基于 yt-dlp 、ffmpeg 、yt-dlp-ui-windows 开发，旨在提供更便捷的 YouTube 视频下载体验。

如有问题或建议，欢迎提交 Issue 或 Pull Request。
