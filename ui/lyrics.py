import os
import customtkinter as ctk
from core.theme import (
    BG_SIDEBAR, BG_CARD, BG_INPUT, FG_PRIMARY, FG_SECONDARY, FG_MUTED,
    RED, BORDER, FONT_FAMILY,
)


class LyricsPanel(ctk.CTkFrame):
    """右侧歌词面板。"""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            width=320,
            corner_radius=0,
            fg_color=BG_SIDEBAR,
            border_width=1,
            border_color=BORDER,
            **kwargs,
        )

        self.is_visible = False
        self.current_lyrics = ""

        # 顶部栏
        header = ctk.CTkFrame(self, fg_color="transparent", height=52)
        header.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            header,
            text="🎤  歌词",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=FG_PRIMARY,
        ).pack(side="left")

        close_btn = ctk.CTkButton(
            header,
            text="✕",
            width=30,
            height=30,
            corner_radius=8,
            fg_color="transparent",
            text_color=FG_SECONDARY,
            hover_color=RED,
            command=self.hide,
            font=(FONT_FAMILY, 14),
        )
        close_btn.pack(side="right")

        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=(0, 10))

        # 歌词滚动显示区
        self.lyrics_text = ctk.CTkTextbox(
            self,
            wrap="word",
            font=(FONT_FAMILY, 13),
            fg_color=BG_CARD,
            text_color=FG_PRIMARY,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
            activate_scrollbars=True,
        )
        self.lyrics_text.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.lyrics_text.configure(state="disabled")

        self.show_placeholder()

    def show_placeholder(self):
        self.lyrics_text.configure(state="normal")
        self.lyrics_text.delete("1.0", "end")
        self.lyrics_text.insert(
            "1.0",
            "\n\n\n\n暂无歌词\n\n播放包含歌词的歌曲即可在此查看",
        )
        self.lyrics_text.tag_add("center", "1.0", "end")
        self.lyrics_text.tag_config("center", justify="center", foreground=FG_MUTED)
        self.lyrics_text.configure(state="disabled")

    def show_lyrics(self, lyrics_text):
        self.current_lyrics = lyrics_text

        self.lyrics_text.configure(state="normal")
        self.lyrics_text.delete("1.0", "end")

        if lyrics_text and lyrics_text.strip():
            lyrics_text = lyrics_text.replace("\\n", "\n")
            self.lyrics_text.insert("1.0", lyrics_text)
            self.lyrics_text.tag_add("lyrics", "1.0", "end")
            self.lyrics_text.tag_config("lyrics", justify="left", foreground=FG_PRIMARY)
        else:
            self.show_placeholder()
            return

        self.lyrics_text.configure(state="disabled")
        self.lyrics_text.see("1.0")

    def update_from_song(self, song_data):
        if not song_data:
            self.show_placeholder()
            return

        lyrics = song_data.get("lyrics", "")
        if not lyrics or not lyrics.strip():
            filepath = song_data.get("filepath", "")
            if filepath:
                txt_path = os.path.splitext(filepath)[0] + ".txt"
                if os.path.exists(txt_path):
                    try:
                        with open(txt_path, "r", encoding="utf-8") as f:
                            lyrics = f.read()
                    except Exception:
                        pass

        self.show_lyrics(lyrics)

    def toggle(self):
        if self.is_visible:
            self.hide()
        else:
            self.show()

    def show(self):
        if not self.is_visible:
            self.grid()
            self.is_visible = True

    def hide(self):
        if self.is_visible:
            self.grid_remove()
            self.is_visible = False
