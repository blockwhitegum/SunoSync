import os
import shutil
import datetime
import customtkinter as ctk
from ui.widgets import CollapsibleCard
from ui.layouts import create_settings_card
from core.theme import (
    BG_CARD, BG_INPUT, BG_HOVER, ACCENT, ACCENT_HOVER, PILL_BG,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)


class SettingsTab(ctk.CTkFrame):
    """全局偏好设置视图。"""

    def __init__(self, parent, config_manager, manifest=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.config_manager = config_manager
        self.manifest = manifest
        self.card_bg = BG_CARD

        self._setup_layout()
        self.load_settings()

    def _setup_layout(self):
        # 顶部标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(16, 8))

        ctk.CTkLabel(
            header,
            text="偏好设置",
            font=(FONT_FAMILY, 24, "bold"),
            text_color=FG_PRIMARY,
        ).pack(side="left")

        self.save_btn = ctk.CTkButton(
            header,
            text="💾 保存设置",
            command=self.save_settings,
            width=128,
            height=36,
            corner_radius=10,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 13, "bold"),
        )
        self.save_btn.pack(side="right")

        # 滚动容器
        self.container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=12, pady=(4, 12))

        self.init_variables()

        base_path = os.getcwd()
        self.settings_card = create_settings_card(self.container, self, base_path)

        # --- 应用常规设置 ---
        self.app_card = CollapsibleCard(
            self.container, title="常规设置", bg_color=BG_CARD, corner_radius=12, padding=14, collapsed=False
        )
        self.app_card.pack(fill="x", pady=(0, 12))

        self.disable_sounds_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            self.app_card.body,
            text="关闭下载完成提示音",
            variable=self.disable_sounds_var,
            font=(FONT_FAMILY, 12),
            text_color=FG_PRIMARY,
            progress_color=ACCENT,
        ).pack(anchor="w", padx=8, pady=8)

        # --- 扫描参数设置 ---
        self.scan_card = CollapsibleCard(
            self.container, title="扫描与抓取参数", bg_color=BG_CARD, corner_radius=12, padding=14, collapsed=False
        )
        self.scan_card.pack(fill="x", pady=(0, 12))

        scan_inner = ctk.CTkFrame(self.scan_card.body, fg_color="transparent")
        scan_inner.pack(fill="x", padx=8, pady=4)

        def add_scan_row(row, label, var, hint):
            ctk.CTkLabel(
                scan_inner, text=label, width=110, anchor="w", font=(FONT_FAMILY, 12), text_color=FG_PRIMARY
            ).grid(row=row, column=0, pady=6, sticky="w")
            ctk.CTkEntry(
                scan_inner, textvariable=var, width=84, height=32, corner_radius=8,
                fg_color=BG_INPUT, border_color=BORDER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
            ).grid(row=row, column=1, pady=6, sticky="w", padx=12)
            ctk.CTkLabel(
                scan_inner, text=hint, text_color=FG_MUTED, font=(FONT_FAMILY, 11)
            ).grid(row=row, column=2, pady=6, sticky="w")

        add_scan_row(0, "请求间隔 (秒)：", self.scan_speed_var, "每次 API 请求之间的延迟（默认 0.5 秒）")
        add_scan_row(1, "起始页码：", self.scan_start_var, "从第几页开始扫描你的 Suno 曲库")
        add_scan_row(2, "最大页数：", self.scan_max_var, "限制最多扫描的页数（0 表示不限制）")

        # --- 维护与调试 ---
        self.maint_card = CollapsibleCard(
            self.container, title="维护与调试工具", bg_color=BG_CARD, corner_radius=12, padding=14, collapsed=False
        )
        self.maint_card.pack(fill="x", pady=(0, 12))

        self.force_rescan_var = ctk.BooleanVar(value=False)
        rescan_frame = ctk.CTkFrame(self.maint_card.body, fg_color="transparent")
        rescan_frame.pack(fill="x", padx=6, pady=6)

        ctk.CTkCheckBox(
            rescan_frame,
            text="强制重新扫描（忽略本地缓存）",
            variable=self.force_rescan_var,
            font=(FONT_FAMILY, 12),
            text_color=FG_PRIMARY,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
        ).pack(anchor="w")
        ctk.CTkLabel(
            rescan_frame,
            text="即使本地已存在文件，也强制重新向服务器检查。适用于下载中断或文件损坏时恢复。",
            text_color=FG_MUTED,
            font=(FONT_FAMILY, 11),
            justify="left",
        ).pack(anchor="w", padx=28, pady=(2, 0))

        # 操作按钮行
        btn_row = ctk.CTkFrame(self.maint_card.body, fg_color="transparent")
        btn_row.pack(fill="x", padx=6, pady=(12, 6))

        ctk.CTkButton(
            btn_row,
            text="🧹 清空会话缓存",
            width=140,
            height=34,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self.clear_cache,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="🐞 查看调试日志",
            width=140,
            height=34,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self.open_debug,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="📤 导出日志文件",
            width=140,
            height=34,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self.export_log,
        ).pack(side="left")

    def init_variables(self):
        self.path_var = ctk.StringVar()
        self.path_display_var = ctk.StringVar()
        self.library_path_var = ctk.StringVar()
        self.library_path_display_var = ctk.StringVar()

        self.embed_thumb_var = ctk.BooleanVar(value=True)
        self.download_wav_var = ctk.BooleanVar(value=False)
        self.organize_var = ctk.BooleanVar(value=False)
        self.save_lyrics_var = ctk.BooleanVar(value=True)
        self.track_folder_var = ctk.BooleanVar(value=False)
        self.playlist_folder_var = ctk.BooleanVar(value=False)
        self.smart_resume_var = ctk.BooleanVar(value=False)

        self.scan_speed_var = ctk.DoubleVar(value=0.5)
        self.scan_start_var = ctk.IntVar(value=1)
        self.scan_max_var = ctk.IntVar(value=0)

    def browse_folder(self):
        from tkinter import filedialog
        path = filedialog.askdirectory(initialdir=self.path_var.get(), title="选择下载暂存文件夹")
        if path:
            self.path_var.set(path)
            self.path_display_var.set(path)

    def browse_library_folder(self):
        from tkinter import filedialog
        path = filedialog.askdirectory(initialdir=self.library_path_var.get(), title="选择精选曲库文件夹")
        if path:
            self.library_path_var.set(path)
            self.library_path_display_var.set(path)

    def clear_cache(self):
        try:
            app = self.winfo_toplevel()
            if hasattr(app, "views") and "downloader" in app.views:
                app.views["downloader"].clear_uuid_cache()
        except Exception as e:
            print(f"Error accessing downloader: {e}")

    def open_debug(self):
        try:
            app = self.winfo_toplevel()
            if hasattr(app, "views") and "downloader" in app.views:
                app.views["downloader"].open_debug_window()
        except Exception as e:
            print(f"Error accessing debug: {e}")

    def export_log(self):
        from tkinter import filedialog, messagebox
        log_file = "debug.log"
        if not os.path.exists(log_file):
            messagebox.showerror("错误", "未找到调试日志文件 (debug.log)。")
            return

        ts = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        default_name = f"SunoSync_Log_{ts}.txt"
        target = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            initialfile=default_name,
            title="导出调试日志",
        )
        if target:
            try:
                shutil.copy(log_file, target)
                messagebox.showinfo("导出成功", f"日志已导出至：\n{target}")
            except Exception as e:
                messagebox.showerror("导出失败", f"导出日志出错：{e}")

    def load_settings(self):
        c = self.config_manager
        downloads = c.get("downloads_path") or c.get("path", "")
        library = c.get("library_path") or c.get("path", "")
        self.path_var.set(downloads)
        self.path_display_var.set(downloads)
        self.library_path_var.set(library)
        self.library_path_display_var.set(library)

        self.embed_thumb_var.set(c.get("embed_metadata", True))
        self.download_wav_var.set(c.get("prefer_wav", False))
        self.organize_var.set(c.get("organize", False))
        self.save_lyrics_var.set(c.get("save_lyrics", True))
        self.track_folder_var.set(c.get("track_folder", False))
        self.playlist_folder_var.set(c.get("playlist_folder", False))
        self.smart_resume_var.set(c.get("smart_resume", False))
        self.disable_sounds_var.set(c.get("disable_sounds", False))
        self.force_rescan_var.set(c.get("force_rescan", False))

        self.scan_speed_var.set(c.get("download_delay", 0.5))
        self.scan_start_var.set(c.get("start_page", 1))
        self.scan_max_var.set(c.get("max_pages", 0))

    def save_settings(self):
        c = self.config_manager
        c.set("downloads_path", self.path_var.get())
        c.set("library_path", self.library_path_var.get())
        c.set("embed_metadata", self.embed_thumb_var.get())
        c.set("prefer_wav", self.download_wav_var.get())
        c.set("organize", self.organize_var.get())
        c.set("save_lyrics", self.save_lyrics_var.get())
        c.set("track_folder", self.track_folder_var.get())
        c.set("playlist_folder", self.playlist_folder_var.get())
        c.set("smart_resume", self.smart_resume_var.get())
        c.set("disable_sounds", self.disable_sounds_var.get())
        c.set("force_rescan", self.force_rescan_var.get())

        c.set("download_delay", self.scan_speed_var.get())
        c.set("start_page", self.scan_start_var.get())
        c.set("max_pages", self.scan_max_var.get())
        c.save_config()

        from tkinter import messagebox
        messagebox.showinfo("已保存", "偏好设置已成功保存。")
