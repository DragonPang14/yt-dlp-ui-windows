import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import sys
from threading import Thread
import re
import json
import atexit

class YtDlpDownloader:
    def __init__(self, root):
        # 窗口基本设置
        self.root = root
        self.root.title("YouTube 视频下载工具")
        self.root.geometry("650x600")
        self.root.resizable(True, True)
        self.root.iconbitmap(default="")  # 可替换为自定义图标路径
        
        # 配置文件路径
        self.config_file = os.path.join(os.path.expanduser("~"), ".ytdlp_ui_config.json")

        # 确保中文字体正常显示
        self.style = ttk.Style()
        self.style.configure(".", font=("SimHei", 10))

        # 下载进程控制
        self.download_process = None
        self.is_downloading = False
        
        # 注册程序退出时保存配置
        atexit.register(self.save_config)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 创建UI组件
        self.create_widgets()
        
        # 加载配置
        self.load_config()

    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. 视频URL输入
        ttk.Label(main_frame, text="视频URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(main_frame, textvariable=self.url_var, width=60)
        url_entry.grid(row=0, column=1, columnspan=2, sticky=tk.W+tk.E, pady=5)
        
        # 验证URL按钮
        self.verify_btn = ttk.Button(
            main_frame, text="验证URL", command=self.verify_url, width=12
        )
        self.verify_btn.grid(row=0, column=3, sticky=tk.W, pady=5, padx=5)

        # 2. 代理设置
        ttk.Label(main_frame, text="代理地址:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.proxy_var = tk.StringVar(value="socks5://127.0.0.1:7890")
        proxy_entry = ttk.Entry(main_frame, textvariable=self.proxy_var, width=40)
        proxy_entry.grid(row=1, column=1, sticky=tk.W+tk.E, pady=5)
        
        self.use_proxy_var = tk.BooleanVar(value=True)
        proxy_check = ttk.Checkbutton(
            main_frame, text="使用代理", variable=self.use_proxy_var
        )
        proxy_check.grid(row=1, column=2, sticky=tk.W, pady=5)

        # 3. Cookie设置（新增）
        ttk.Label(main_frame, text="YouTube Cookie:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.cookie_var = tk.StringVar()
        cookie_entry = ttk.Entry(main_frame, textvariable=self.cookie_var, width=40)
        cookie_entry.grid(row=2, column=1, sticky=tk.W+tk.E, pady=5)
        
        self.use_cookie_var = tk.BooleanVar(value=False)
        cookie_check = ttk.Checkbutton(
            main_frame, text="使用Cookie", variable=self.use_cookie_var
        )
        cookie_check.grid(row=2, column=2, sticky=tk.W, pady=5)
        
        # Cookie帮助按钮
        ttk.Button(
            main_frame, text="如何获取Cookie", command=self.show_cookie_help, width=12
        ).grid(row=2, column=3, sticky=tk.W, pady=5, padx=5)

        # 4. 下载目录设置
        ttk.Label(main_frame, text="下载目录:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.path_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads", "YouTube"))
        path_entry = ttk.Entry(main_frame, textvariable=self.path_var, width=40)
        path_entry.grid(row=3, column=1, sticky=tk.W+tk.E, pady=5)
        
        browse_btn = ttk.Button(main_frame, text="浏览", command=self.browse_directory)
        browse_btn.grid(row=3, column=2, sticky=tk.W, pady=5, padx=5)

        # 5. 转换选项
        ttk.Label(main_frame, text="格式转换:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.convert_mp4_var = tk.BooleanVar(value=True)
        convert_check = ttk.Checkbutton(
            main_frame, text="自动转换为MP4", variable=self.convert_mp4_var
        )
        convert_check.grid(row=4, column=1, sticky=tk.W, pady=5)
        
        # 6. 视频音频合成选项
        self.merge_av_var = tk.BooleanVar(value=True)
        merge_check = ttk.Checkbutton(
            main_frame, text="合成视频和音频", variable=self.merge_av_var
        )
        merge_check.grid(row=5, column=1, sticky=tk.W, pady=5)

        # 7. 视频质量选择
        ttk.Label(main_frame, text="视频质量:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.quality_var = tk.StringVar(value="best")
        quality_options = [
            "best", "worst", "144p", "240p", "360p", 
            "480p", "720p", "1080p", "1440p", "2160p"
        ]
        quality_combo = ttk.Combobox(
            main_frame, textvariable=self.quality_var, values=quality_options, state="readonly"
        )
        quality_combo.grid(row=6, column=1, sticky=tk.W, pady=5)

        # 8. 播放列表选项
        self.is_playlist_var = tk.BooleanVar(value=False)
        self.playlist_frame = ttk.LabelFrame(main_frame, text="播放列表选项", padding="10")
        self.playlist_frame.grid(row=7, column=0, columnspan=3, sticky=tk.W+tk.E, pady=5)
        
        self.download_all_var = tk.BooleanVar(value=True)
        self.playlist_radio_all = ttk.Radiobutton(
            self.playlist_frame, text="下载整个合集", variable=self.download_all_var, value=True
        )
        self.playlist_radio_all.pack(anchor=tk.W, pady=2)
        
        self.playlist_radio_single = ttk.Radiobutton(
            self.playlist_frame, text="仅下载当前视频", variable=self.download_all_var, value=False
        )
        self.playlist_radio_single.pack(anchor=tk.W, pady=2)
        
        # 默认隐藏播放列表选项
        self.playlist_frame.grid_remove()

        # 9. 下载选项
        ttk.Label(main_frame, text="下载选项:").grid(row=8, column=0, sticky=tk.W, pady=5)
        self.download_video_var = tk.BooleanVar(value=True)
        video_check = ttk.Checkbutton(
            main_frame, text="下载视频", variable=self.download_video_var
        )
        video_check.grid(row=8, column=1, sticky=tk.W, pady=5)

        # 10. 操作按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=9, column=0, columnspan=3, pady=15)
        
        self.download_btn = ttk.Button(
            btn_frame, text="开始下载", command=self.start_download, width=15
        )
        self.download_btn.pack(side=tk.LEFT, padx=10)
        
        self.cancel_btn = ttk.Button(
            btn_frame, text="取消下载", command=self.cancel_download, width=15, state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=10)
        
        self.clear_btn = ttk.Button(
            btn_frame, text="清空输入", command=self.clear_inputs, width=15
        )
        self.clear_btn.pack(side=tk.LEFT, padx=10)

        # 11. 进度显示
        ttk.Label(main_frame, text="下载进度:").grid(row=10, column=0, sticky=tk.W, pady=5)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame, variable=self.progress_var, maximum=100
        )
        self.progress_bar.grid(row=10, column=1, columnspan=2, sticky=tk.W+tk.E, pady=5)

        # 12. 日志显示
        ttk.Label(main_frame, text="输出日志:").grid(row=11, column=0, sticky=tk.NW, pady=5)
        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=11, column=1, columnspan=2, sticky=tk.W+tk.E+tk.N+tk.S, pady=5)
        
        self.log_text = tk.Text(log_frame, height=8, wrap=tk.WORD)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        self.log_text.config(state=tk.DISABLED)

        # 设置列权重（让输入框随窗口拉伸）
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(11, weight=1)

    def browse_directory(self):
        """打开文件浏览器选择下载目录"""
        directory = filedialog.askdirectory(title="选择下载目录")
        if directory:
            self.path_var.set(directory)

    def log(self, message):
        """在日志区域显示信息"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)  # 滚动到最新内容
        self.log_text.config(state=tk.DISABLED)

    def load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                # 恢复代理设置
                if 'proxy' in config:
                    self.proxy_var.set(config['proxy'])
                if 'use_proxy' in config:
                    self.use_proxy_var.set(config['use_proxy'])
                
                # 恢复Cookie设置
                if 'cookie' in config:
                    self.cookie_var.set(config['cookie'])
                if 'use_cookie' in config:
                    self.use_cookie_var.set(config['use_cookie'])
                
                # 恢复下载路径
                if 'download_path' in config:
                    self.path_var.set(config['download_path'])
                
                # 恢复转换选项
                if 'convert_mp4' in config:
                    self.convert_mp4_var.set(config['convert_mp4'])
                
                # 恢复视频音频合成选项
                if 'merge_av' in config:
                    self.merge_av_var.set(config['merge_av'])
                
                # 恢复视频质量
                if 'quality' in config:
                    self.quality_var.set(config['quality'])
                
                # 恢复下载视频选项
                if 'download_video' in config:
                    self.download_video_var.set(config['download_video'])
                
                self.log(f"✅ 配置加载成功: {self.config_file}")
            else:
                self.log(f"ℹ️  配置文件不存在，使用默认设置: {self.config_file}")
        except Exception as e:
            self.log(f"❌ 加载配置文件失败: {str(e)}")
            messagebox.showwarning("警告", f"无法加载配置文件: {str(e)}")
    
    def save_config(self):
        """保存配置到文件"""
        try:
            config = {
                'proxy': self.proxy_var.get(),
                'use_proxy': self.use_proxy_var.get(),
                'cookie': self.cookie_var.get(),
                'use_cookie': self.use_cookie_var.get(),
                'download_path': self.path_var.get(),
                'convert_mp4': self.convert_mp4_var.get(),
                'merge_av': self.merge_av_var.get(),
                'quality': self.quality_var.get(),
                'download_video': self.download_video_var.get()
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            self.log(f"✅ 配置已保存到: {self.config_file}")
        except Exception as e:
            self.log(f"❌ 保存配置文件失败: {str(e)}")
    
    def clear_inputs(self):
        """清空输入框"""
        self.url_var.set("")
        self.cookie_var.set("")
        self.use_cookie_var.set(False)
        self.is_playlist_var.set(False)
        self.playlist_frame.grid_remove()
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.progress_var.set(0)
    
    def on_closing(self):
        """窗口关闭时的处理"""
        # 保存配置
        self.save_config()
        # 关闭窗口
        self.root.destroy()

    def verify_url(self):
        """验证URL是否为播放列表"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入视频URL")
            return
        
        self.log("正在验证URL...")
        
        # 检查URL是否包含播放列表参数
        if "playlist" in url or "list=" in url:
            self.is_playlist_var.set(True)
            self.playlist_frame.grid()
            self.log("检测到播放列表URL")
            return
        
        # 检查是否为单个视频但属于合集
        cmd = ["yt-dlp", "--no-colors", "--flat-playlist", "--print", "playlist", url]
        if self.use_proxy_var.get() and self.proxy_var.get():
            cmd.extend(["--proxy", self.proxy_var.get()])
        
        try:
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
            
            if "playlist" in result.stdout.lower():
                self.is_playlist_var.set(True)
                self.playlist_frame.grid()
                self.log("检测到该视频属于合集")
            else:
                self.is_playlist_var.set(False)
                self.playlist_frame.grid_remove()
                self.log("这是一个单视频URL")
                
        except subprocess.CalledProcessError as e:
            self.log(f"URL验证失败: {e.stderr.strip()}")
            messagebox.showerror("错误", f"URL验证失败: {e.stderr.strip()}")
            self.is_playlist_var.set(False)
            self.playlist_frame.grid_remove()

    def show_cookie_help(self):
        """显示获取Cookie的帮助信息"""
        help_text = """
如何获取YouTube Cookie:

1. 打开Chrome或Firefox浏览器并登录YouTube
2. 安装"EditThisCookie"扩展程序
3. 访问YouTube网站
4. 点击扩展图标
5. 复制完整的SSID字符串
6. 粘贴到本工具的Cookie输入框中

注意:
- Cookie有有效期，过期后需要重新获取
- 不要分享你的Cookie给他人
- 某些情况下可能需要登录账号才能下载
        """
        messagebox.showinfo("获取Cookie帮助", help_text)

    def build_command(self):
        """构建yt-dlp命令"""
        url = self.url_var.get()
        
        # 音频和视频合成模式 - 优化处理逻辑
        if self.merge_av_var.get():
            # 创建视频下载命令
            command = ["yt-dlp"]
            
            # 代理设置
            if self.use_proxy_var.get() and self.proxy_var.get():
                command.extend(["--proxy", self.proxy_var.get()])
            
            # Cookie设置
            if self.use_cookie_var.get() and self.cookie_var.get():
                cookie_file = os.path.join(os.getcwd(), "cookies.txt")
                with open(cookie_file, "w", encoding="utf-8") as f:
                    f.write(self.cookie_var.get())
                command.extend(["--cookies", cookie_file])
            
            # 下载目录
            download_path = self.path_var.get()
            if not os.path.exists(download_path):
                os.makedirs(download_path)
            command.extend(["-P", download_path])
            
            # 视频下载参数 - 使用清晰的输出模板以便后续合并
            command.extend(["-f", "bestvideo[ext=mp4]/bestvideo"])
            command.extend(["--output", "%(title)s.fvideo.mp4"])
            command.extend(["--no-mtime"])
            
            # 播放列表设置
            if self.is_playlist_var.get():
                if self.download_all_var.get():
                    # 下载整个合集
                    command.extend(["--yes-playlist"])
                    command.extend(["-o", "%(playlist_index)s - %(title)s.fvideo.mp4"])
                else:
                    # 仅下载当前视频
                    command.extend(["--no-playlist"])
            
            # 添加URL
            command.append(url)
            
            # 注意：音频下载命令将在run_download中单独处理
            # 这样可以避免命令行参数冲突
            return command
        else:
            # 单独下载模式
            command = ["yt-dlp"]
            
            # 代理设置
            if self.use_proxy_var.get() and self.proxy_var.get():
                command.extend(["--proxy", self.proxy_var.get()])
            
            # Cookie设置
            if self.use_cookie_var.get() and self.cookie_var.get():
                cookie_file = os.path.join(os.getcwd(), "cookies.txt")
                with open(cookie_file, "w", encoding="utf-8") as f:
                    f.write(self.cookie_var.get())
                command.extend(["--cookies", cookie_file])
            
            # 下载目录
            download_path = self.path_var.get()
            if not os.path.exists(download_path):
                os.makedirs(download_path)
            command.extend(["-P", download_path])
            
            # 仅下载音频
            if not self.download_video_var.get():
                command.extend(["-x", "--audio-format", "mp3"])
            else:
                # 视频质量和格式选择
                quality = self.quality_var.get()
                
                # 格式转换选项
                if self.convert_mp4_var.get():
                    command.extend(["--merge-output-format", "mp4"])  # 转换为MP4
                
                # 质量选择
                if quality == "best":
                    command.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"])
                elif quality == "worst":
                    command.extend(["-f", "worstvideo+worstaudio/worst"])
                else:
                    command.extend(["-f", f"bestvideo[height<={quality[:-1]}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={quality[:-1]}]+bestaudio/best[height<={quality[:-1]}]"])
                
                # 单独下载音频文件
                command.extend(["--write-audio"])  # 单独下载音频文件
            
            # 播放列表选项
            if self.is_playlist_var.get():
                if self.download_all_var.get():
                    # 下载整个合集
                    command.extend(["--yes-playlist"])
                    # 格式化文件名，包含序号
                    command.extend(["-o", "%(playlist_index)s - %(title)s.%(ext)s"])
                else:
                    # 仅下载当前视频
                    command.extend(["--no-playlist"])
            
            # 最后添加URL
            command.append(url)
        
        return command

    def start_download(self):
        """开始下载（在新线程中执行）"""
        # 输入验证
        if not self.url_var.get().strip():
            messagebox.showerror("错误", "请输入视频URL")
            return

        # 如果是播放列表但未验证，提示用户
        if ("playlist" in self.url_var.get() or "list=" in self.url_var.get()) and not self.is_playlist_var.get():
            if messagebox.askyesno("确认", "检测到可能是播放列表URL，是否验证？"):
                self.verify_url()
                return

        # 提示用户Cookie的使用风险
        if self.use_cookie_var.get() and not self.cookie_var.get().strip():
            messagebox.showerror("错误", "已启用Cookie但未提供Cookie内容")
            return

        # 更新UI状态
        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.log("开始准备下载...")
        self.progress_var.set(0)

        # 在新线程中执行下载（避免UI卡死）
        Thread(target=self.run_download, daemon=True).start()

    def merge_video_audio(self, video_file, audio_file, output_file):
        """使用ffmpeg合并视频和音频文件"""
        self.log(f"===== 开始合并视频和音频 =====")
        
        # 检查文件是否存在
        if not os.path.exists(video_file):
            self.log(f"错误: 视频文件不存在: {video_file}")
            return False
        if not os.path.exists(audio_file):
            self.log(f"错误: 音频文件不存在: {audio_file}")
            return False
        
        self.log(f"视频文件: {video_file}")
        self.log(f"音频文件: {audio_file}")
        self.log(f"输出文件: {output_file}")
        
        # 使用当前目录中的ffmpeg.exe（如果存在），否则使用系统PATH中的ffmpeg
        ffmpeg_path = os.path.join(os.getcwd(), "ffmpeg.exe")
        if os.path.exists(ffmpeg_path):
            self.log(f"使用当前目录中的ffmpeg: {ffmpeg_path}")
        else:
            ffmpeg_path = "ffmpeg"
            self.log("使用系统PATH中的ffmpeg")
        
        # 构建ffmpeg命令 - 不进行重新编码，只是合并
        ffmpeg_cmd = [
            ffmpeg_path, 
            "-i", video_file, 
            "-i", audio_file, 
            "-c:v", "copy",  # 复制视频流
            "-c:a", "copy",  # 复制音频流
            "-map", "0:v:0",  # 从第一个输入文件获取视频流
            "-map", "1:a:0",  # 从第二个输入文件获取音频流
            "-y",  # 覆盖已存在的文件
            "-loglevel", "info"  # 设置日志级别以获取更多信息
        ]
        
        # 处理长文件名的问题
        if len(output_file) > 200:
            # 如果文件名太长，使用简化的输出文件名
            base_dir = os.path.dirname(output_file)
            output_file = os.path.join(base_dir, "merged_output.mp4")
            self.log(f"文件名过长，使用简化文件名: {output_file}")
        
        ffmpeg_cmd.append(output_file)
        
        self.log(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}")
        
        try:
            # 启动ffmpeg进程 - 使用utf-8编码并设置错误处理
            merge_process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding='utf-8',
                errors='replace',  # 替换无法解码的字符
                bufsize=1
            )
            
            # 实时读取输出
            for line in merge_process.stdout:
                line_stripped = line.strip()
                self.log(f"[ffmpeg] {line_stripped}")
                # 检查是否有错误信息
                if any(keyword in line_stripped.lower() for keyword in ["error", "failed", "warning"]):
                    self.log(f"[ffmpeg警告/错误] {line_stripped}")
                # 检查是否有--enable-librubberband相关信息
                if "--enable-librubberband" in line_stripped:
                    self.log("[ffmpeg] 检测到librubberband选项，这是正常的编译选项信息")
            
            # 等待合并完成
            merge_process.wait()
            
            if merge_process.returncode == 0:
                # 检查输出文件是否成功创建
                if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                    self.log("✅ 音视频合并成功!")
                    self.log(f"✅ 输出文件大小: {os.path.getsize(output_file) / (1024 * 1024):.2f} MB")
                    # 清理临时文件
                    try:
                        if os.path.exists(video_file):
                            os.remove(video_file)
                            self.log(f"✅ 已删除临时视频文件: {video_file}")
                        if os.path.exists(audio_file):
                            os.remove(audio_file)
                            self.log(f"✅ 已删除临时音频文件: {audio_file}")
                    except Exception as e:
                        self.log(f"❌ 清理临时文件时出错: {str(e)}")
                    return True
                else:
                    self.log(f"❌ 合并命令返回成功，但输出文件不存在或为空: {output_file}")
                    return False
            else:
                self.log(f"❌ ffmpeg合并失败，返回代码: {merge_process.returncode}")
                self.log(f"❌ 请检查ffmpeg是否正确安装，以及视频和音频文件是否完整")
                # 提供手动合并的命令示例
                self.log(f"\n📋 手动合并命令参考:")
                self.log(f"{ffmpeg_path} -i \"{video_file}\" -i \"{audio_file}\" -c:v copy -c:a copy \"{output_file}\"")
                return False
        
        except FileNotFoundError:
            self.log("❌ 错误: 未找到ffmpeg!")
            self.log(f"请确保ffmpeg已安装并在系统PATH中，或放在当前目录: {os.getcwd()}")
            return False
        except PermissionError:
            self.log(f"❌ 权限错误: 无法访问或创建文件")
            self.log(f"请检查输出目录权限: {os.path.dirname(output_file)}")
            return False
        except Exception as e:
            self.log(f"❌ 合并过程中发生错误: {str(e)}")
            import traceback
            self.log(f"详细错误信息: {traceback.format_exc()}")
            return False
    
    def run_download(self):
        """执行下载命令"""
        download_path = self.path_var.get()
        video_file = None
        audio_file = None
        video_title = None
        url = self.url_var.get()
        
        try:
            # 视频和音频合成模式需要分两次下载
            if self.merge_av_var.get():
                self.log("===== 开始下载视频文件 =====")
                # 构建视频下载命令
                video_cmd = self.build_command()  # 这个命令已经配置为只下载视频
                self.log(f"执行视频下载命令: {' '.join(video_cmd)}")
                
                # 启动视频下载进程
                self.download_process = subprocess.Popen(
                    video_cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                
                # 实时读取视频下载输出
                for line in self.download_process.stdout:
                    if not self.is_downloading:
                        break
                    
                    line_stripped = line.strip()
                    self.log(f"[视频下载] {line_stripped}")
                    
                    # 尝试提取标题信息
                    if "[info]" in line_stripped and "title" in line_stripped:
                        try:
                            title_match = re.search(r'title\s*=\s*"([^"]+)"', line_stripped)
                            if title_match:
                                video_title = title_match.group(1)
                        except:
                            pass
                    
                    # 更新进度
                    if "%" in line_stripped:
                        try:
                            progress = float(line_stripped.split("%")[0].split()[-1])
                            self.progress_var.set(progress / 2)  # 视频下载占总进度的一半
                        except:
                            pass
                
                # 等待视频下载完成
                if self.is_downloading:
                    self.download_process.wait()
                    
                    # 检查视频下载是否成功
                    if self.download_process.returncode != 0:
                        self.log(f"视频下载失败，返回代码: {self.download_process.returncode}")
                        messagebox.showerror("失败", "视频文件下载失败")
                        return
                else:
                    return  # 下载已取消
                
                # 如果用户没有取消，继续下载音频
                if self.is_downloading:
                    self.log("\n===== 开始下载音频文件 =====")
                    # 构建音频下载命令
                    audio_cmd = ["yt-dlp"]
                    
                    # 代理设置
                    if self.use_proxy_var.get() and self.proxy_var.get():
                        audio_cmd.extend(["--proxy", self.proxy_var.get()])
                    
                    # Cookie设置
                    if self.use_cookie_var.get() and self.cookie_var.get():
                        cookie_file = os.path.join(os.getcwd(), "cookies.txt")
                        audio_cmd.extend(["--cookies", cookie_file])
                    
                    # 下载目录
                    audio_cmd.extend(["-P", download_path])
                    
                    # 音频下载参数
                    audio_cmd.extend(["-f", "bestaudio/best"])
                    audio_cmd.extend(["-x", "--audio-format", "m4a"])
                    audio_cmd.extend(["--output", "%(title)s.faudio.m4a"])
                    audio_cmd.extend(["--no-mtime"])
                    
                    # 播放列表设置
                    if self.is_playlist_var.get():
                        if self.download_all_var.get():
                            # 下载整个合集
                            audio_cmd.extend(["--yes-playlist"])
                            audio_cmd.extend(["-o", "%(playlist_index)s - %(title)s.faudio.m4a"])
                        else:
                            # 仅下载当前视频
                            audio_cmd.extend(["--no-playlist"])
                    
                    # 添加URL
                    audio_cmd.append(url)
                    
                    self.log(f"执行音频下载命令: {' '.join(audio_cmd)}")
                    
                    # 启动音频下载进程
                    self.download_process = subprocess.Popen(
                        audio_cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1
                    )
                    
                    # 实时读取音频下载输出
                    for line in self.download_process.stdout:
                        if not self.is_downloading:
                            break
                        
                        line_stripped = line.strip()
                        self.log(f"[音频下载] {line_stripped}")
                        
                        # 尝试提取标题信息（如果之前没有提取到）
                        if not video_title and "[info]" in line_stripped and "title" in line_stripped:
                            try:
                                title_match = re.search(r'title\s*=\s*"([^"]+)"', line_stripped)
                                if title_match:
                                    video_title = title_match.group(1)
                            except:
                                pass
                        
                        # 更新进度
                        if "%" in line_stripped:
                            try:
                                progress = 50 + float(line_stripped.split("%")[0].split()[-1]) / 2  # 音频下载从50%开始
                                self.progress_var.set(progress)
                            except:
                                pass
                    
                    # 等待音频下载完成
                    if self.is_downloading:
                        self.download_process.wait()
                        
                        # 检查音频下载是否成功
                        if self.download_process.returncode != 0:
                            self.log(f"音频下载失败，返回代码: {self.download_process.returncode}")
                            messagebox.showerror("失败", "音频文件下载失败")
                            return
                    else:
                        return  # 下载已取消
            else:
                # 常规下载模式
                cmd = self.build_command()
                self.log(f"执行命令: {' '.join(cmd)}")
                
                # 启动子进程
                self.download_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                
                # 实时读取输出
                for line in self.download_process.stdout:
                    if not self.is_downloading:
                        break
                    
                    line_stripped = line.strip()
                    self.log(line_stripped)
                    
                    # 更新进度
                    if "%" in line_stripped:
                        try:
                            progress = float(line_stripped.split("%")[0].split()[-1])
                            self.progress_var.set(progress)
                        except:
                            pass
                
                # 等待进程结束
                if self.is_downloading:
                    self.download_process.wait()
                    
                    # 检查下载是否成功
                    if self.download_process.returncode != 0:
                        self.log(f"下载失败，返回代码: {self.download_process.returncode}")
                        messagebox.showerror("失败", "下载过程中出现错误")
                        return
                else:
                    return  # 下载已取消
            
            # 删除临时Cookie文件
            if self.use_cookie_var.get() and self.cookie_var.get():
                cookie_file = os.path.join(os.getcwd(), "cookies.txt")
                if os.path.exists(cookie_file):
                    os.remove(cookie_file)
            
            # 如果是合成模式，执行合并
            if self.merge_av_var.get():
                self.log("\n===== 开始执行音视频合并 =====")
                
                # 确定文件路径
                if video_title:
                    # 使用从输出中提取的标题
                    safe_title = re.sub(r'[\\/:*?"<>|]', '_', video_title)  # 移除文件名非法字符
                    if self.is_playlist_var.get() and self.download_all_var.get():
                        # 对于播放列表，需要查找带序号的文件
                        for filename in os.listdir(download_path):
                            if ".fvideo.mp4" in filename:
                                video_file = os.path.join(download_path, filename)
                                base_name = filename.replace(".fvideo.mp4", "")
                                audio_file = os.path.join(download_path, f"{base_name}.faudio.m4a")
                                output_file = os.path.join(download_path, f"{base_name}.mp4")
                                break
                    else:
                        # 单个视频
                        video_file = os.path.join(download_path, f"{safe_title}.fvideo.mp4")
                        audio_file = os.path.join(download_path, f"{safe_title}.faudio.m4a")
                        output_file = os.path.join(download_path, f"{safe_title}.mp4")
                else:
                    # 如果无法提取标题，尝试查找下载目录中的临时文件
                    self.log("无法从输出中提取标题，尝试查找临时文件...")
                    for filename in os.listdir(download_path):
                        if filename.endswith(".fvideo.mp4"):
                            video_file = os.path.join(download_path, filename)
                            base_name = filename.replace(".fvideo.mp4", "")
                            audio_file = os.path.join(download_path, f"{base_name}.faudio.m4a")
                            output_file = os.path.join(download_path, f"{base_name}.mp4")
                            break
                
                # 检查临时文件是否存在并执行合并
                if video_file and audio_file and os.path.exists(video_file) and os.path.exists(audio_file):
                    self.log("开始执行音视频合并后处理...")
                    merge_success = self.merge_video_audio(video_file, audio_file, output_file)
                    if merge_success:
                        self.log("下载和合并全部完成!")
                        self.progress_var.set(100)
                        messagebox.showinfo("成功", f"视频下载并合并完成!\n输出文件: {output_file}")
                    else:
                        self.log("合并失败，但视频和音频文件已下载")
                        messagebox.showwarning("部分成功", "视频和音频文件下载完成，但合并失败。请手动处理临时文件。")
                else:
                    self.log("未找到临时视频或音频文件，跳过合并")
                    messagebox.showwarning("部分成功", "下载完成，但未能找到临时文件进行合并")
            else:
                # 不需要合成，直接显示成功
                self.log("下载完成!")
                self.progress_var.set(100)
                messagebox.showinfo("成功", "视频下载完成!")

        except Exception as e:
            self.log(f"错误: {str(e)}")
            messagebox.showerror("错误", f"发生异常: {str(e)}")

        finally:
            # 恢复UI状态
            self.is_downloading = False
            self.download_btn.config(state=tk.NORMAL)
            self.cancel_btn.config(state=tk.DISABLED)
            self.download_process = None

    def cancel_download(self):
        """取消下载"""
        if messagebox.askyesno("确认", "确定要取消下载吗?"):
            self.is_downloading = False
            if self.download_process:
                self.log("正在取消下载...")
                # 终止进程（Windows使用terminate，Linux/Mac使用kill）
                if sys.platform.startswith("win32"):
                    self.download_process.terminate()
                else:
                    self.download_process.kill()

if __name__ == "__main__":
    # 检查yt-dlp是否安装
    try:
        subprocess.run(
            ["yt-dlp", "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
    except FileNotFoundError:
        messagebox.showerror(
            "错误", 
            "未找到yt-dlp，请先安装：\n"
            "1. 打开命令提示符\n"
            "2. 运行：pip install yt-dlp"
        )
        sys.exit(1)

    # 启动应用
    root = tk.Tk()
    app = YtDlpDownloader(root)
    root.mainloop()