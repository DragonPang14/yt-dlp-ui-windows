import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import sys
from threading import Thread
import tempfile

class YtDlpShortsDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Shorts 下载工具（Cookie 认证版）")
        self.root.geometry("680x620")  # 扩大窗口宽度，适配路径显示
        self.root.resizable(False, False)

        # 下载控制
        self.download_process = None
        self.is_downloading = False
        self.temp_cookie_file = None
        self.custom_cookie_path = None  # 手动上传的Cookie路径
        self.is_playlist_var = tk.BooleanVar(value=False)  # 合集检测标记

        # 创建UI
        self.create_widgets()

    def create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. 视频URL输入 + 验证按钮
        ttk.Label(main_frame, text="视频/合集URL：", font=("SimHei", 11)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.url_var = tk.StringVar(value="https://www.youtube.com/shorts/76xQ-RA4njs")
        url_entry = ttk.Entry(main_frame, textvariable=self.url_var, width=50, font=("Arial", 10))
        url_entry.grid(row=0, column=1, columnspan=2, sticky=tk.W+tk.E, pady=8)
        # 验证URL按钮（用于检测合集）
        self.verify_btn = ttk.Button(main_frame, text="验证URL", command=self.verify_url, width=12)
        self.verify_btn.grid(row=0, column=3, sticky=tk.W, padx=10)

        # 2. 代理设置
        ttk.Label(main_frame, text="代理地址：", font=("SimHei", 11)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.proxy_var = tk.StringVar(value="socks5://127.0.0.1:7890")
        proxy_entry = ttk.Entry(main_frame, textvariable=self.proxy_var, width=30, font=("Arial", 10))
        proxy_entry.grid(row=1, column=1, sticky=tk.W, pady=8)
        self.use_proxy_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="启用代理", variable=self.use_proxy_var).grid(row=1, column=2, sticky=tk.W, padx=10)

        # 3. Cookie 认证方式 + 路径显示
        ttk.Label(main_frame, text="Cookie 认证：", font=("SimHei", 11)).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.cookie_mode_var = tk.StringVar(value="browser")  # browser:自动读取, file:手动上传
        # 自动读取Chrome Cookie
        ttk.Radiobutton(
            main_frame, text="自动读取Chrome Cookie", variable=self.cookie_mode_var, value="browser"
        ).grid(row=2, column=1, sticky=tk.W, pady=4)
        # 手动上传Cookie文件 + 路径显示
        ttk.Radiobutton(
            main_frame, text="手动上传Cookie文件", variable=self.cookie_mode_var, value="file"
        ).grid(row=3, column=1, sticky=tk.W, pady=4)
        # 上传按钮
        self.upload_cookie_btn = ttk.Button(main_frame, text="选择文件", command=self.upload_cookie_file, state=tk.DISABLED)
        self.upload_cookie_btn.grid(row=3, column=2, sticky=tk.W, padx=10)
        # Cookie文件路径显示框（只读）
        self.cookie_path_var = tk.StringVar(value="未选择文件")
        self.cookie_path_label = ttk.Label(
            main_frame, textvariable=self.cookie_path_var, font=("Arial", 9), foreground="#666", wraplength=300
        )
        self.cookie_path_label.grid(row=4, column=1, columnspan=2, sticky=tk.W, padx=10, pady=2)
        # 绑定单选框事件
        self.cookie_mode_var.trace("w", self.toggle_cookie_mode)

        # 4. 合集/播放列表选项（还原）
        self.playlist_frame = ttk.LabelFrame(main_frame, text="合集下载选项", padding="10")
        self.playlist_frame.grid(row=5, column=0, columnspan=3, sticky=tk.W+tk.E, pady=8)
        self.download_all_var = tk.BooleanVar(value=True)
        self.playlist_radio_all = ttk.Radiobutton(
            self.playlist_frame, text="下载整个合集", variable=self.download_all_var, value=True
        )
        self.playlist_radio_all.pack(anchor=tk.W, pady=2, padx=10)
        self.playlist_radio_single = ttk.Radiobutton(
            self.playlist_frame, text="仅下载当前视频", variable=self.download_all_var, value=False
        )
        self.playlist_radio_single.pack(anchor=tk.W, pady=2, padx=10)
        # 默认隐藏合集选项
        self.playlist_frame.grid_remove()

        # 5. 下载目录
        ttk.Label(main_frame, text="下载目录：", font=("SimHei", 11)).grid(row=6, column=0, sticky=tk.W, pady=8)
        self.path_var = tk.StringVar(value=r"D:/小红书素材/aespa")
        path_entry = ttk.Entry(main_frame, textvariable=self.path_var, width=30, font=("Arial", 10))
        path_entry.grid(row=6, column=1, sticky=tk.W, pady=8)
        ttk.Button(main_frame, text="浏览", command=self.browse_directory).grid(row=6, column=2, sticky=tk.W, padx=10)

        # 6. 操作按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=7, column=0, columnspan=4, pady=15)
        self.download_btn = ttk.Button(btn_frame, text="开始下载", command=self.start_download, width=15)
        self.download_btn.pack(side=tk.LEFT, padx=15)
        self.cancel_btn = ttk.Button(btn_frame, text="取消下载", command=self.cancel_download, width=15, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=15)
        ttk.Button(btn_frame, text="帮助", command=self.show_help, width=15).pack(side=tk.LEFT, padx=15)
        ttk.Button(btn_frame, text="清空输入", command=self.clear_inputs, width=15).pack(side=tk.LEFT, padx=15)

        # 7. 进度条
        ttk.Label(main_frame, text="下载进度：", font=("SimHei", 11)).grid(row=8, column=0, sticky=tk.W, pady=8)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100, length=550)
        self.progress_bar.grid(row=8, column=1, columnspan=3, sticky=tk.W+tk.E, pady=8)

        # 8. 日志显示
        ttk.Label(main_frame, text="运行日志：", font=("SimHei", 11)).grid(row=9, column=0, sticky=tk.W, pady=8)
        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=9, column=1, columnspan=3, sticky=tk.W+tk.E, pady=8)
        self.log_text = tk.Text(log_frame, height=6, width=65, font=("Arial", 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH)
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set, state=tk.DISABLED)

    def toggle_cookie_mode(self, *args):
        """切换Cookie认证模式"""
        if self.cookie_mode_var.get() == "file":
            self.upload_cookie_btn.config(state=tk.NORMAL)
            # 显示已选择的路径（若有）
            if self.custom_cookie_path:
                self.cookie_path_var.set(f"已选择：{os.path.basename(self.custom_cookie_path)}")
            else:
                self.cookie_path_var.set("未选择文件")
        else:
            self.upload_cookie_btn.config(state=tk.DISABLED)
            self.cookie_path_var.set("自动读取Chrome Cookie（需关闭Chrome）")
            self.custom_cookie_path = None

    def upload_cookie_file(self):
        """上传Netscape格式Cookie文件（.txt）+ 显示路径"""
        file_path = filedialog.askopenfilename(
            title="选择Netscape格式Cookie文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if file_path:
            self.custom_cookie_path = file_path
            # 显示文件名（避免路径过长），鼠标悬停可看完整路径
            file_name = os.path.basename(file_path)
            self.cookie_path_var.set(f"已选择：{file_name}")
            self.cookie_path_label.config(tooltip=file_path)  # 悬停提示完整路径
            self.log(f"已选择Cookie文件：{file_path}")
            messagebox.showinfo("成功", f"Cookie文件上传完成：\n{file_path}")

    def browse_directory(self):
        """选择下载目录"""
        directory = filedialog.askdirectory(title="选择下载目录")
        if directory:
            self.path_var.set(directory)

    def log(self, message):
        """写入日志"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def clear_inputs(self):
        """清空输入和状态"""
        self.url_var.set("")
        self.cookie_mode_var.set("browser")
        self.custom_cookie_path = None
        self.cookie_path_var.set("自动读取Chrome Cookie（需关闭Chrome）")
        self.is_playlist_var.set(False)
        self.playlist_frame.grid_remove()
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.progress_var.set(0)

    def show_help(self):
        """显示帮助信息"""
        help_text = """
官方要求：必须通过Cookie认证以确认不是机器人

✅ 两种Cookie使用方式（二选一）：

1. 自动读取Chrome Cookie（推荐新手）
   步骤：
   ① 打开Chrome，登录YouTube账号（确保能观看目标视频）
   ② 完全关闭Chrome（包括后台进程！否则文件锁定）
   ③ 选择「自动读取Chrome Cookie」模式
   ④ 点击开始下载

2. 手动上传Cookie文件（官方推荐，稳定）
   步骤：
   ① 安装Chrome扩展：Get cookies.txt LOCALLY
   ② 登录YouTube后，点击扩展→Export as Netscape format
   ③ 保存为txt文件，在工具中选择该文件
   ④ 点击开始下载

✅ 合集下载说明：
1. 输入URL后，点击「验证URL」自动检测是否为合集
2. 检测到合集后，可选择「下载整个合集」或「仅下载当前视频」
3. 单个视频URL不会显示合集选项

❌ 常见问题：
- 提示登录：Cookie过期/格式错误，重新导出
- 读取失败：关闭Chrome所有进程，以管理员身份运行工具
- 格式错误：必须是Netscape格式（不是JSON/单个字符串）
- 代理问题：确保代理能正常访问YouTube
        """
        messagebox.showinfo("使用帮助（按官方提示）", help_text)

    def verify_url(self):
        """验证URL是否为合集/播放列表（还原核心逻辑）"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入视频/合集URL")
            return
        
        self.log("正在验证URL...")
        
        # 检查URL是否包含合集参数
        if "playlist" in url or "list=" in url:
            self.is_playlist_var.set(True)
            self.playlist_frame.grid()
            self.log("检测到播放列表/合集URL")
            return
        
        # 进一步验证是否为单个视频但属于合集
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
                self.log("这是单个视频URL")
                
        except subprocess.CalledProcessError as e:
            self.log(f"URL验证失败: {e.stderr.strip()}")
            messagebox.showerror("错误", f"URL验证失败: {e.stderr.strip()}")
            self.is_playlist_var.set(False)
            self.playlist_frame.grid_remove()

    def get_cookie_args(self):
        """构建Cookie参数"""
        args = []
        if self.cookie_mode_var.get() == "browser":
            # 自动读取Chrome Cookie
            self.log("正在读取Chrome Cookie...")
            chrome_cookie_path = os.path.join(
                os.getenv("APPDATA"), "..", "Local", "Google", "Chrome", "User Data", "Default", "Cookies"
            )
            chrome_cookie_path = os.path.abspath(chrome_cookie_path)
            
            # 检查Chrome是否关闭
            if self.is_chrome_running():
                raise RuntimeError("请先完全关闭Chrome浏览器（包括后台进程）！")
            
            # 复制到临时文件避免锁定
            self.temp_cookie_file = tempfile.NamedTemporaryFile(delete=False).name
            try:
                import shutil
                shutil.copy2(chrome_cookie_path, self.temp_cookie_file)
                args.extend(["--cookies", self.temp_cookie_file])
                self.log("Chrome Cookie读取成功")
            except Exception as e:
                raise RuntimeError(f"Chrome Cookie读取失败：{str(e)}\n建议使用手动上传模式")
        else:
            # 手动上传Cookie文件
            if not self.custom_cookie_path:
                raise ValueError("请先选择Netscape格式的Cookie文件")
            if not os.path.exists(self.custom_cookie_path):
                raise FileNotFoundError(f"Cookie文件不存在：{self.custom_cookie_path}")
            # 验证格式
            with open(self.custom_cookie_path, "r", encoding="utf-8") as f:
                content = f.read()
                if not ("Netscape HTTP Cookie File" in content or "\t" in content):
                    raise ValueError("Cookie文件格式错误！必须是Netscape格式（.txt）")
            args.extend(["--cookies", self.custom_cookie_path])
            self.log(f"使用手动上传的Cookie文件：{self.custom_cookie_path}")
        return args

    def is_chrome_running(self):
        """检查Chrome是否正在运行"""
        if sys.platform.startswith("win32"):
            cmd = 'tasklist | findstr "chrome.exe"'
        else:
            cmd = 'pgrep chrome'
        result = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.returncode == 0

    def build_command(self):
        """构建yt-dlp命令（包含合集下载逻辑）"""
        cmd = ["yt-dlp"]
        
        # 代理参数
        if self.use_proxy_var.get() and self.proxy_var.get():
            cmd.extend(["--proxy", self.proxy_var.get()])
        
        # Cookie参数
        cmd.extend(self.get_cookie_args())
        
        # 下载目录
        download_path = self.path_var.get()
        if not os.path.exists(download_path):
            os.makedirs(download_path)
        cmd.extend(["-P", download_path])
        
        # 格式合并（Shorts兼容）
        cmd.extend(["--merge-output-format", "mp4"])
        
        # 视频格式（Shorts专用）
        cmd.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"])
        
        # 合集/播放列表选项（还原核心）
        if self.is_playlist_var.get():
            if self.download_all_var.get():
                # 下载整个合集
                cmd.extend(["--yes-playlist"])
                cmd.extend(["-o", "%(playlist_index)s - %(title)s.%(ext)s"])  # 按序号命名
            else:
                # 仅下载当前视频
                cmd.extend(["--no-playlist"])
        
        # 视频URL
        cmd.append(self.url_var.get().strip())
        
        return cmd

    def start_download(self):
        """开始下载"""
        # 输入验证
        if not self.url_var.get().strip():
            messagebox.showerror("错误", "请输入视频/合集URL")
            return
        
        # 目录验证
        if not os.path.exists(self.path_var.get()):
            try:
                os.makedirs(self.path_var.get())
            except:
                messagebox.showerror("错误", "下载目录创建失败，请检查路径权限")
                return
        
        # 合集验证：若URL含合集参数但未验证，提示验证
        if ("playlist" in self.url_var.get() or "list=" in self.url_var.get()) and not self.is_playlist_var.get():
            if messagebox.askyesno("确认", "检测到可能是合集URL，是否先验证？"):
                self.verify_url()
                return
        
        # 状态更新
        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.verify_btn.config(state=tk.DISABLED)  # 下载时禁用验证
        self.progress_var.set(0)
        self.log("开始准备下载...")

        # 新线程执行
        Thread(target=self.run_download, daemon=True).start()

    def run_download(self):
        """执行下载命令"""
        try:
            cmd = self.build_command()
            self.log(f"执行命令：{' '.join(cmd)}")

            # 启动进程
            self.download_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            # 实时日志和进度
            for line in self.download_process.stdout:
                if not self.is_downloading:
                    break
                self.log(line.strip())
                # 解析进度
                if "%" in line and "of" in line:
                    try:
                        progress = float(line.split("%")[0].split()[-1])
                        self.progress_var.set(progress)
                    except:
                        pass

            # 等待进程结束
            self.download_process.wait()

            if self.is_downloading:
                if self.download_process.returncode == 0:
                    self.log("✅ 下载完成！")
                    self.progress_var.set(100)
                    messagebox.showinfo("成功", "视频/合集下载完成！")
                else:
                    self.log(f"❌ 下载失败，返回码：{self.download_process.returncode}")
                    error_msg = "下载失败！按以下步骤排查：\n"
                    error_msg += "1. 确认Cookie是Netscape格式且未过期\n"
                    error_msg += "2. 自动模式：关闭Chrome所有进程+管理员运行工具\n"
                    error_msg += "3. 手动模式：重新导出YouTube的Netscape格式Cookie\n"
                    error_msg += "4. 检查代理是否能正常访问YouTube"
                    messagebox.showerror("失败", error_msg)

        except Exception as e:
            self.log(f"❌ 错误：{str(e)}")
            messagebox.showerror("错误", str(e))
        finally:
            # 清理临时文件
            if self.temp_cookie_file and os.path.exists(self.temp_cookie_file):
                try:
                    os.remove(self.temp_cookie_file)
                except:
                    self.log(f"警告：无法删除临时Cookie文件")
            self.temp_cookie_file = None

            # 恢复状态
            self.is_downloading = False
            self.download_btn.config(state=tk.NORMAL)
            self.cancel_btn.config(state=tk.DISABLED)
            self.verify_btn.config(state=tk.NORMAL)
            self.download_process = None

    def cancel_download(self):
        """取消下载"""
        if messagebox.askyesno("确认", "确定要取消下载吗？"):
            self.is_downloading = False
            if self.download_process:
                self.log("正在取消下载...")
                self.download_process.terminate()

if __name__ == "__main__":
    # 检查yt-dlp是否安装
    try:
        subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
    except FileNotFoundError:
        messagebox.showerror("错误", "未找到yt-dlp！请先运行：pip install yt-dlp")
        sys.exit(1)

    # 启动应用
    root = tk.Tk()
    app = YtDlpShortsDownloader(root)
    root.mainloop()