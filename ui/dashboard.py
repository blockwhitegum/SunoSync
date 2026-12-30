from collections import Counter
import customtkinter as ctk
from core.theme import (
    BG_CARD, BG_CARD_ALT, BG_HOVER, ACCENT, ACCENT_SOFT, ACCENT_TEXT,
    PINK, GREEN, YELLOW, FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)


class StatCard(ctk.CTkFrame):
    """现代统计数据卡片。"""

    def __init__(self, parent, title, value_str, icon, accent_color=ACCENT, **kwargs):
        super().__init__(
            parent,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
            **kwargs,
        )

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=18)

        # 左侧圆形图标徽章
        icon_box = ctk.CTkFrame(
            inner,
            width=48,
            height=48,
            corner_radius=12,
            fg_color=BG_CARD_ALT,
            border_width=1,
            border_color=BORDER,
        )
        icon_box.pack(side="left", padx=(0, 16))
        icon_box.pack_propagate(False)

        self.icon_lbl = ctk.CTkLabel(
            icon_box,
            text=icon,
            font=(FONT_FAMILY, 20),
            text_color=accent_color,
        )
        self.icon_lbl.place(relx=0.5, rely=0.5, anchor="center")

        # 右侧数值与标题
        text_frame = ctk.CTkFrame(inner, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)

        self.title_lbl = ctk.CTkLabel(
            text_frame,
            text=title,
            font=(FONT_FAMILY, 12),
            text_color=FG_SECONDARY,
            anchor="w",
        )
        self.title_lbl.pack(anchor="w")

        self.value_lbl = ctk.CTkLabel(
            text_frame,
            text=value_str,
            font=(FONT_FAMILY, 24, "bold"),
            text_color=FG_PRIMARY,
            anchor="w",
        )
        self.value_lbl.pack(anchor="w", pady=(2, 0))

    def update_value(self, value):
        self.value_lbl.configure(text=str(value))


class DashboardTab(ctk.CTkFrame):
    """制作人仪表盘 / 首页视图。"""

    def __init__(self, parent, library_tab, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.library_tab = library_tab
        self.stat_cards = {}

        # --- 1. 顶部欢迎区 ---
        header_box = ctk.CTkFrame(self, fg_color="transparent")
        header_box.pack(fill="x", padx=24, pady=(18, 12))

        ctk.CTkLabel(
            header_box,
            text="制作人仪表盘",
            font=(FONT_FAMILY, 26, "bold"),
            text_color=FG_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header_box,
            text="实时掌握你的 Suno AI 曲库规模、空间占用与最近同步动态",
            font=(FONT_FAMILY, 12),
            text_color=FG_SECONDARY,
        ).pack(anchor="w", pady=(4, 0))

        # --- 2. 四宫格统计卡片 ---
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="x", padx=16, pady=(4, 12))
        self.grid_frame.grid_columnconfigure((0, 1), weight=1)

        self.card_tracks = StatCard(self.grid_frame, "曲库总曲目", "0 首", "🎵", ACCENT)
        self.card_tracks.grid(row=0, column=0, sticky="ew", padx=8, pady=8)

        self.card_duration = StatCard(self.grid_frame, "累计时长", "0小时 0分钟", "⏱", GREEN)
        self.card_duration.grid(row=0, column=1, sticky="ew", padx=8, pady=8)

        self.card_storage = StatCard(self.grid_frame, "已用存储空间", "0.0 MB", "💾", PINK)
        self.card_storage.grid(row=1, column=0, sticky="ew", padx=8, pady=8)

        self.card_genre = StatCard(self.grid_frame, "最常创作风格", "暂无", "✦", YELLOW)
        self.card_genre.grid(row=1, column=1, sticky="ew", padx=8, pady=8)

        # --- 3. 最近下载区域 ---
        recent_header = ctk.CTkFrame(self, fg_color="transparent")
        recent_header.pack(fill="x", padx=24, pady=(14, 8))

        ctk.CTkLabel(
            recent_header,
            text="最近入库歌曲",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=FG_PRIMARY,
        ).pack(side="left")

        ctk.CTkLabel(
            recent_header,
            text="展示最新 6 首本地曲目",
            font=(FONT_FAMILY, 11),
            text_color=FG_MUTED,
        ).pack(side="left", padx=(10, 0), pady=(3, 0))

        self.recent_frame = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        self.recent_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        self.refresh()

    def get_stats(self):
        songs = self.library_tab.all_songs
        count = len(songs)

        total_seconds = sum(s.get("duration", 0) for s in songs)
        hours, remainder = divmod(total_seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        duration_str = f"{int(hours)}小时 {int(minutes)}分"

        total_bytes = sum(s.get("filesize", 0) for s in songs)
        gb = total_bytes / (1024 * 1024 * 1024)
        if gb < 1:
            mb = total_bytes / (1024 * 1024)
            storage_str = f"{mb:.1f} MB"
        else:
            storage_str = f"{gb:.2f} GB"

        genres = [
            s.get("genre", "--")
            for s in songs
            if s.get("genre") and s.get("genre") != "--"
        ]
        if genres:
            most_common = Counter(genres).most_common(1)
            top_genre = most_common[0][0] if most_common else "暂无"
        else:
            top_genre = "暂无"

        return count, duration_str, storage_str, top_genre

    def refresh(self):
        count, dur, store, genre = self.get_stats()

        self.card_tracks.update_value(f"{count} 首")
        self.card_duration.update_value(dur)
        self.card_storage.update_value(store)
        self.card_genre.update_value(genre[:14] + "..." if len(genre) > 14 else genre)

        for widget in self.recent_frame.winfo_children():
            widget.destroy()

        try:
            sorted_songs = sorted(
                self.library_tab.all_songs,
                key=lambda x: x.get("date", "0000"),
                reverse=True,
            )
            recents = sorted_songs[:6]

            if not recents:
                empty_box = ctk.CTkFrame(self.recent_frame, fg_color="transparent")
                empty_box.place(relx=0.5, rely=0.5, anchor="center")
                ctk.CTkLabel(
                    empty_box,
                    text="🎵",
                    font=(FONT_FAMILY, 36),
                    text_color=FG_MUTED,
                ).pack(pady=(0, 8))
                ctk.CTkLabel(
                    empty_box,
                    text="曲库还是空的",
                    font=(FONT_FAMILY, 14, "bold"),
                    text_color=FG_SECONDARY,
                ).pack()
                ctk.CTkLabel(
                    empty_box,
                    text="前往左侧「批量下载」同步你的 Suno 作品，或在「偏好设置」中指定本地音乐文件夹",
                    font=(FONT_FAMILY, 11),
                    text_color=FG_MUTED,
                ).pack(pady=(4, 0))
                return

            list_pad = ctk.CTkFrame(self.recent_frame, fg_color="transparent")
            list_pad.pack(fill="both", expand=True, padx=14, pady=12)

            for i, song in enumerate(recents):
                row = ctk.CTkFrame(
                    list_pad,
                    fg_color="transparent",
                    corner_radius=8,
                    height=42,
                )
                row.pack(fill="x", pady=2)

                idx_badge = ctk.CTkLabel(
                    row,
                    text=f"{i + 1:02d}",
                    width=32,
                    font=(FONT_FAMILY, 11, "bold"),
                    text_color=ACCENT_TEXT,
                )
                idx_badge.pack(side="left", padx=(6, 10))

                title = song.get("title", "未命名歌曲")
                if len(title) > 36:
                    title = title[:33] + "..."
                ctk.CTkLabel(
                    row,
                    text=title,
                    font=(FONT_FAMILY, 13, "bold"),
                    text_color=FG_PRIMARY,
                    width=300,
                    anchor="w",
                ).pack(side="left", fill="x", expand=True)

                artist = song.get("artist", "未知作者")
                if len(artist) > 18:
                    artist = artist[:15] + "..."
                ctk.CTkLabel(
                    row,
                    text=artist,
                    width=140,
                    anchor="w",
                    text_color=FG_SECONDARY,
                    font=(FONT_FAMILY, 12),
                ).pack(side="left", padx=8)

                date = song.get("date", "--")
                ctk.CTkLabel(
                    row,
                    text=date,
                    width=100,
                    anchor="e",
                    text_color=FG_MUTED,
                    font=(FONT_FAMILY, 11),
                ).pack(side="right", padx=(0, 8))

                if i < len(recents) - 1:
                    ctk.CTkFrame(list_pad, height=1, fg_color=BORDER).pack(
                        fill="x", padx=8, pady=2
                    )
        except Exception as e:
            print(f"Error updating recent list: {e}")
