"""
已忽略列表视图 — 显示 manifest 中所有被忽略/回收站标记的 UUID，
支持恢复以便重新下载。
"""

import customtkinter as ctk
from core.theme import (
    BG_CARD, BG_CARD_ALT, BG_HOVER, GREEN, GREEN_HOVER, PILL_BG,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY, MONO_FONT,
)

PAGE_SIZE = 50


class IgnoredTab(ctk.CTkFrame):
    def __init__(self, parent, manifest, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.manifest = manifest
        self.current_page = 0
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=0)

        # 顶部工具栏
        header = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header,
            text="⊘  已忽略曲目",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=FG_PRIMARY,
        ).grid(row=0, column=0, sticky="w", padx=18, pady=12)

        self.count_label = ctk.CTkLabel(
            header, text="", font=(FONT_FAMILY, 12), text_color=FG_SECONDARY,
        )
        self.count_label.grid(row=0, column=1, sticky="w", padx=8, pady=12)

        ctk.CTkButton(
            header,
            text="↻ 刷新",
            width=76,
            height=32,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self.refresh,
        ).grid(row=0, column=2, sticky="e", padx=(5, 16), pady=12)

        # 分页栏
        self.page_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.page_bar.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        self.prev_btn = ctk.CTkButton(
            self.page_bar, text="◀", width=34, height=26, corner_radius=6,
            fg_color=PILL_BG, hover_color=BG_HOVER,
            command=self._prev_page, state="disabled",
        )
        self.prev_btn.pack(side="left", padx=(0, 4))
        self.page_label = ctk.CTkLabel(
            self.page_bar, text="", font=(FONT_FAMILY, 11), text_color=FG_SECONDARY
        )
        self.page_label.pack(side="left", padx=6)
        self.next_btn = ctk.CTkButton(
            self.page_bar, text="▶", width=34, height=26, corner_radius=6,
            fg_color=PILL_BG, hover_color=BG_HOVER,
            command=self._next_page, state="disabled",
        )
        self.next_btn.pack(side="left", padx=4)

        # 列表区域
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=(4, 8))
        self.list_frame.grid_columnconfigure(0, weight=1)

        self.help_label = ctk.CTkLabel(
            self,
            text="提示：在预加载列表中点击 🚫 即可忽略歌曲，避免重复下载。点击右侧「恢复」可重新允许同步。",
            text_color=FG_MUTED,
            font=(FONT_FAMILY, 11),
            wraplength=860,
            justify="left",
        )
        self.help_label.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 10))

    def refresh(self):
        for child in list(self.list_frame.winfo_children()):
            child.destroy()

        if self.manifest is None:
            self._empty("清单 (Manifest) 尚未初始化。")
            self._update_pager(0)
            return

        entries = self.manifest.trashed_entries()
        n = len(entries)
        self.count_label.configure(text=f"共 {n} 首")

        if not entries:
            self._empty("当前没有已忽略的曲目。\n在下载预加载列表点击 🚫 图标可将不需要的歌曲移至此处。")
            self._update_pager(0)
            return

        entries.sort(key=lambda e: e.get("trashed_at", ""), reverse=True)
        max_page = max(0, (n - 1) // PAGE_SIZE)
        self.current_page = max(0, min(self.current_page, max_page))
        start = self.current_page * PAGE_SIZE
        page_entries = entries[start:start + PAGE_SIZE]

        for i, entry in enumerate(page_entries):
            self._row(self.list_frame, entry, i)

        self._update_pager(n)

    def _update_pager(self, total):
        max_page = max(0, (total - 1) // PAGE_SIZE) if total else 0
        if total <= PAGE_SIZE:
            self.page_bar.grid_remove()
            return
        self.page_bar.grid()
        self.page_label.configure(text=f"第 {self.current_page + 1} / {max_page + 1} 页（共 {total} 首）")
        self.prev_btn.configure(state="normal" if self.current_page > 0 else "disabled")
        self.next_btn.configure(state="normal" if self.current_page < max_page else "disabled")

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.refresh()

    def _next_page(self):
        self.current_page += 1
        self.refresh()

    def _empty(self, msg):
        ctk.CTkLabel(
            self.list_frame,
            text=msg,
            font=(FONT_FAMILY, 13),
            text_color=FG_MUTED,
            wraplength=600,
            justify="center",
        ).grid(row=0, column=0, sticky="ew", pady=48, padx=20)

    def _row(self, parent, entry, index):
        uuid = entry.get("uuid", "")
        title = entry.get("title") or ""
        artist = entry.get("artist") or ""

        row = ctk.CTkFrame(
            parent,
            fg_color=BG_CARD_ALT,
            corner_radius=10,
            border_width=1,
            border_color=BORDER,
        )
        row.grid(row=index, column=0, sticky="ew", padx=6, pady=4)
        row.grid_columnconfigure(0, weight=1)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=0, sticky="ew", padx=14, pady=8)

        display_title = title or uuid or "（未命名）"
        ctk.CTkLabel(
            info,
            text=display_title,
            anchor="w",
            font=(FONT_FAMILY, 13, "bold"),
            text_color=FG_PRIMARY,
        ).pack(anchor="w", fill="x")

        sub_parts = []
        if artist:
            sub_parts.append(artist)
        if title and uuid:
            sub_parts.append(uuid)
        sub_text = "  •  ".join(sub_parts) if sub_parts else "无元数据"
        ctk.CTkLabel(
            info,
            text=sub_text,
            anchor="w",
            font=(MONO_FONT, 10),
            text_color=FG_MUTED,
        ).pack(anchor="w", fill="x", pady=(2, 0))

        ctk.CTkButton(
            row,
            text="恢复下载",
            width=86,
            height=30,
            corner_radius=8,
            fg_color=GREEN,
            hover_color=GREEN_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 11, "bold"),
            command=lambda u=uuid: self._restore(u),
        ).grid(row=0, column=1, sticky="e", padx=(6, 12), pady=8)

    def _restore(self, uuid):
        if self.manifest is None:
            return
        self.manifest.untrash(uuid)
        self.refresh()
