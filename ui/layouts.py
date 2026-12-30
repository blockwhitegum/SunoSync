"""SunoSync 通用布局卡片与连接弹窗。"""
import os
import webbrowser
import pyperclip
import customtkinter as ctk
from ui.widgets import CollapsibleCard
from core.theme import (
    BG_DARK, BG_CARD, BG_INPUT, BG_HOVER, ACCENT, ACCENT_HOVER,
    GREEN, RED, PILL_BG, FG_PRIMARY, FG_SECONDARY, FG_MUTED,
    BORDER, FONT_FAMILY, MONO_FONT,
)


def create_auth_card(parent, app):
    bg = getattr(app, "card_bg", BG_CARD)
    card = CollapsibleCard(
        parent, title="账号认证", bg_color=bg, corner_radius=12, padding=14, collapsed=False
    )
    card.pack(fill="x", pady=(0, 12))
    body = card.body

    ctk.CTkLabel(
        body, text="Bearer Token", font=(FONT_FAMILY, 12, "bold"), text_color=FG_SECONDARY
    ).pack(anchor="w", padx=6, pady=(4, 0))

    row = ctk.CTkFrame(body, fg_color="transparent")
    row.pack(fill="x", padx=6, pady=6)

    app.token_var = ctk.StringVar()
    app.token_entry = ctk.CTkEntry(
        row, textvariable=app.token_var, show="●", width=300, height=34,
        fg_color=BG_INPUT, border_color=BORDER, text_color=FG_PRIMARY, corner_radius=8,
    )
    app.token_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

    ctk.CTkButton(
        row, text="获取 Token", command=app.get_token_logic, width=108, height=34,
        fg_color=ACCENT, hover_color=ACCENT_HOVER, font=(FONT_FAMILY, 12, "bold"), corner_radius=8,
    ).pack(side="right")

    return card


def create_settings_card(parent, app, base_path):
    bg = getattr(app, "card_bg", BG_CARD)
    card = CollapsibleCard(
        parent, title="下载与存储路径设置", bg_color=bg, corner_radius=12, padding=14, collapsed=False
    )
    card.pack(fill="x", pady=(0, 12))
    body = card.body

    # --- 下载暂存目录 ---
    ctk.CTkLabel(
        body, text="下载暂存文件夹", font=(FONT_FAMILY, 12, "bold"), text_color=FG_PRIMARY
    ).pack(anchor="w", padx=6, pady=(4, 0))
    ctk.CTkLabel(
        body, text="新下载的歌曲会先存放在此目录，试听后再决定是否移入精选曲库。",
        font=(FONT_FAMILY, 11), text_color=FG_MUTED,
    ).pack(anchor="w", padx=6)

    path_row = ctk.CTkFrame(body, fg_color="transparent")
    path_row.pack(fill="x", padx=6, pady=6)

    app.path_var = ctk.StringVar(value=os.path.join(base_path, "Suno_Downloads"))
    app.path_display_var = ctk.StringVar()

    ctk.CTkEntry(
        path_row, textvariable=app.path_display_var, state="readonly", height=34, corner_radius=8,
        fg_color=BG_INPUT, border_color=BORDER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
    ).pack(side="left", fill="x", expand=True, padx=(0, 10))

    ctk.CTkButton(
        path_row, text="浏览...", command=app.browse_folder, width=84, height=34, corner_radius=8,
        fg_color=PILL_BG, hover_color=BG_HOVER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
    ).pack(side="right")

    # --- 精选曲库目录 ---
    ctk.CTkLabel(
        body, text="精选曲库文件夹", font=(FONT_FAMILY, 12, "bold"), text_color=FG_PRIMARY
    ).pack(anchor="w", padx=6, pady=(12, 0))
    ctk.CTkLabel(
        body, text="存放整理后的精选歌曲（在「下载暂存」页面点「移入曲库」即可归档到此）。",
        font=(FONT_FAMILY, 11), text_color=FG_MUTED,
    ).pack(anchor="w", padx=6)

    library_row = ctk.CTkFrame(body, fg_color="transparent")
    library_row.pack(fill="x", padx=6, pady=6)

    app.library_path_var = ctk.StringVar(value=os.path.join(base_path, "Suno_Library"))
    app.library_path_display_var = ctk.StringVar()

    ctk.CTkEntry(
        library_row, textvariable=app.library_path_display_var, state="readonly", height=34, corner_radius=8,
        fg_color=BG_INPUT, border_color=BORDER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
    ).pack(side="left", fill="x", expand=True, padx=(0, 10))

    ctk.CTkButton(
        library_row, text="浏览...", command=app.browse_library_folder, width=84, height=34, corner_radius=8,
        fg_color=PILL_BG, hover_color=BG_HOVER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
    ).pack(side="right")

    # --- 开关网格 ---
    toggles_frame = ctk.CTkFrame(body, fg_color="transparent")
    toggles_frame.pack(fill="x", padx=6, pady=(12, 4))
    toggles_frame.columnconfigure(0, weight=1)
    toggles_frame.columnconfigure(1, weight=1)

    def add_toggle(row, col, text, var):
        s = ctk.CTkSwitch(
            toggles_frame,
            text=text,
            variable=var,
            font=(FONT_FAMILY, 12),
            text_color=FG_PRIMARY,
            progress_color=ACCENT,
        )
        s.grid(row=row, column=col, sticky="w", padx=8, pady=8)

    app.embed_thumb_var = ctk.BooleanVar(value=True)
    add_toggle(0, 0, "自动内嵌封面与元数据 (ID3)", app.embed_thumb_var)

    app.download_wav_var = ctk.BooleanVar(value=False)
    add_toggle(0, 1, "优先下载无损 WAV（需 Suno 会员）", app.download_wav_var)

    app.organize_var = ctk.BooleanVar(value=False)
    add_toggle(1, 0, "按月份自动建子文件夹", app.organize_var)

    app.save_lyrics_var = ctk.BooleanVar(value=True)
    add_toggle(1, 1, "同步保存纯文本歌词 (.txt)", app.save_lyrics_var)

    app.track_folder_var = ctk.BooleanVar(value=False)
    add_toggle(2, 0, "分轨 (Stem) 独立建目录", app.track_folder_var)

    app.playlist_folder_var = ctk.BooleanVar(value=False)
    add_toggle(2, 1, "按歌单 / 工作区建文件夹", app.playlist_folder_var)

    app.disable_sounds_var = ctk.BooleanVar(value=False)
    add_toggle(3, 0, "静音通知提示音", app.disable_sounds_var)

    app.smart_resume_var = ctk.BooleanVar(value=False)
    add_toggle(3, 1, "智能断点续传（遇到已存在即停）", app.smart_resume_var)

    return card


def create_token_dialog(app):
    """连接 Suno 账号获取 Token 弹窗。"""
    try:
        app.log("正在用默认浏览器打开 Suno...", "info")
        webbrowser.open("https://suno.com")
    except Exception:
        pass

    try:
        dialog = ctk.CTkToplevel(app)
        dialog.title("连接 Suno 账号")
        dialog.geometry("640x640")
        dialog.configure(fg_color=BG_DARK)
        dialog.attributes("-topmost", True)
        dialog.lift()
        dialog.focus_force()
    except Exception:
        return

    ctk.CTkLabel(
        dialog, text="连接你的 Suno 账号", font=(FONT_FAMILY, 20, "bold"), text_color=FG_PRIMARY
    ).pack(pady=(20, 12))

    # --- 方式 1：浏览器扩展 ---
    ext_frame = ctk.CTkFrame(
        dialog, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER
    )
    ext_frame.pack(fill="x", padx=22, pady=(0, 10))

    ctk.CTkLabel(
        ext_frame,
        text="⚡ 方式一：安装配套浏览器扩展（推荐，自动刷新）",
        font=(FONT_FAMILY, 13, "bold"),
        text_color=GREEN,
    ).pack(anchor="w", padx=16, pady=(12, 6))

    ext_steps = (
        "1. 在 Chrome / Edge 地址栏打开 chrome://extensions\n"
        "2. 开启右上角的「开发者模式」开关\n"
        "3. 点击「加载已解压的扩展程序」→ 选择本软件目录下的 chrome_extension 文件夹\n"
        "4. 在浏览器登录 suno.com，扩展会自动同步 Token（无需手动复制）！"
    )
    ctk.CTkLabel(
        ext_frame, text=ext_steps, justify="left", font=(FONT_FAMILY, 12), text_color=FG_SECONDARY
    ).pack(anchor="w", padx=16, pady=(0, 14))

    ctk.CTkLabel(
        dialog, text="— 或者手动获取 —", font=(FONT_FAMILY, 11), text_color=FG_MUTED
    ).pack(pady=4)

    # --- 方式 2：控制台手动获取 ---
    manual_frame = ctk.CTkFrame(
        dialog, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER
    )
    manual_frame.pack(fill="x", padx=22, pady=(0, 10))

    ctk.CTkLabel(
        manual_frame,
        text="📋 方式二：通过浏览器控制台获取",
        font=(FONT_FAMILY, 13, "bold"),
        text_color=ACCENT,
    ).pack(anchor="w", padx=16, pady=(12, 6))

    steps = (
        "1. 在刚才打开的浏览器页面中登录 Suno。\n"
        "2. 按 F12 打开开发者工具，切换到「Console / 控制台」标签页。\n"
        "3. 粘贴下方代码并回车（代码已自动复制到剪贴板）："
    )
    ctk.CTkLabel(
        manual_frame, text=steps, justify="left", font=(FONT_FAMILY, 12), text_color=FG_SECONDARY
    ).pack(anchor="w", padx=16, pady=(0, 6))

    code = "window.Clerk.session.getToken().then(t => prompt('复制此 Token:', t))"

    code_frame = ctk.CTkFrame(
        manual_frame, fg_color=BG_INPUT, corner_radius=8, border_width=1, border_color=BORDER
    )
    code_frame.pack(fill="x", padx=16, pady=6)

    code_entry = ctk.CTkEntry(
        code_frame, font=(MONO_FONT, 11), fg_color="transparent", border_width=0, text_color=FG_PRIMARY
    )
    code_entry.insert(0, code)
    code_entry.configure(state="readonly")
    code_entry.pack(side="left", fill="x", expand=True, padx=10, pady=8)

    def copy_code():
        pyperclip.copy(code)

    ctk.CTkButton(
        code_frame, text="复制", command=copy_code, width=56, height=26, corner_radius=6,
        fg_color=PILL_BG, hover_color=BG_HOVER, font=(FONT_FAMILY, 11),
    ).pack(side="right", padx=8)
    copy_code()

    ctk.CTkLabel(
        manual_frame, text="4. 将弹窗里的 Token 复制并粘贴到下方输入框：",
        justify="left", font=(FONT_FAMILY, 12), text_color=FG_SECONDARY,
    ).pack(anchor="w", padx=16, pady=(8, 4))

    token_input = ctk.CTkEntry(
        manual_frame, height=36, corner_radius=8, fg_color=BG_INPUT,
        border_color=BORDER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
        placeholder_text="在此粘贴 Token...", placeholder_text_color=FG_MUTED,
    )
    token_input.pack(fill="x", padx=16, pady=(0, 14))
    token_input.focus_set()

    def submit():
        t = token_input.get().strip()
        if t:
            app.token_var.set(t)
            app.log("Token 设置成功！", "success")
            app.save_config()
            dialog.destroy()

    ctk.CTkButton(
        dialog, text="确认保存 Token", command=submit, height=40, width=180, corner_radius=10,
        fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="#FFFFFF",
        font=(FONT_FAMILY, 13, "bold"),
    ).pack(pady=14)
