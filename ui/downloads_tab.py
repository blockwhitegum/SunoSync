"""
下载暂存区视图 — 显示 `downloads_path` 中待整理的新下载曲目，
支持试听、移入精选曲库、忘记丢失项、清理重复项以及删除忽略。
"""

import os
import shutil

import customtkinter as ctk
from tkinter import messagebox

from core.manifest import LOCATION_DOWNLOADS, LOCATION_LIBRARY
from core.theme import (
    BG_CARD, BG_CARD_ALT, BG_INPUT, BG_HOVER, ACCENT, ACCENT_HOVER,
    GREEN, GREEN_HOVER, RED, RED_HOVER, RED_SOFT, PILL_BG,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)

PAGE_SIZE = 50


class DownloadsTab(ctk.CTkFrame):
    def __init__(self, parent, config_manager, manifest, player_widget=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.config_manager = config_manager
        self.manifest = manifest
        self.player_widget = player_widget
        self.current_page = 0
        self._search_query = ""

        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(
            self, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER
        )
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header, text="📥  下载暂存区", font=(FONT_FAMILY, 18, "bold"), text_color=FG_PRIMARY
        ).grid(row=0, column=0, sticky="w", padx=16, pady=12)

        self._search_var = ctk.StringVar()
        self._search_var.trace_add("write", self._on_search)
        self._search_entry = ctk.CTkEntry(
            header,
            textvariable=self._search_var,
            placeholder_text="搜索歌曲标题或作者...",
            width=220,
            height=32,
            corner_radius=8,
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=FG_PRIMARY,
            placeholder_text_color=FG_MUTED,
            font=(FONT_FAMILY, 12),
        )
        self._search_entry.grid(row=0, column=1, sticky="w", padx=(8, 8), pady=12)

        self.count_label = ctk.CTkLabel(
            header, text="", font=(FONT_FAMILY, 12), text_color=FG_SECONDARY
        )
        self.count_label.grid(row=0, column=1, sticky="e", padx=(0, 10), pady=12)

        ctk.CTkButton(
            header,
            text="全部移入曲库",
            width=112,
            height=32,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 12, "bold"),
            command=self._add_all_to_library,
        ).grid(row=0, column=2, sticky="e", padx=(4, 4), pady=12)

        ctk.CTkButton(
            header,
            text="清理缺失项",
            width=92,
            height=32,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self._forget_all_missing,
        ).grid(row=0, column=3, sticky="e", padx=(4, 4), pady=12)

        ctk.CTkButton(
            header,
            text="清理重复项",
            width=92,
            height=32,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 12),
            command=self._forget_duplicates,
        ).grid(row=0, column=4, sticky="e", padx=(4, 4), pady=12)

        ctk.CTkButton(
            header,
            text="↻",
            width=36,
            height=32,
            corner_radius=8,
            fg_color=PILL_BG,
            hover_color=BG_HOVER,
            text_color=FG_PRIMARY,
            font=(FONT_FAMILY, 14),
            command=self.refresh,
        ).grid(row=0, column=5, sticky="e", padx=(4, 14), pady=12)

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

        self.list_frame = ctk.CTkScrollableFrame(
            self, fg_color=BG_CARD, corner_radius=12, border_width=1, border_color=BORDER
        )
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=(4, 12))
        self.list_frame.grid_columnconfigure(0, weight=1)

    def refresh(self):
        for child in list(self.list_frame.winfo_children()):
            child.destroy()

        if self.manifest is None:
            self._show_empty("清单 (Manifest) 尚未初始化。")
            self._update_pager(0)
            return

        entries = self.manifest.by_location(LOCATION_DOWNLOADS)
        total_all = len(entries)

        if self._search_query:
            q = self._search_query
            entries = [
                e for e in entries
                if q in (e.get("title", "") or "").lower()
                or q in (e.get("artist", "") or "").lower()
            ]
        total = len(entries)
        if self._search_query and total != total_all:
            self.count_label.configure(text=f"匹配 {total} / 共 {total_all} 首")
        else:
            self.count_label.configure(text=f"共 {total} 首")

        if not entries:
            if self._search_query:
                self._show_empty(f"未找到与「{self._search_query}」匹配的歌曲。")
            else:
                self._show_empty("暂无新下载的待整理歌曲。\n已归档至曲库或已忽略的歌曲会在对应标签页中显示。")
            self._update_pager(0)
            return

        entries.sort(key=lambda e: e.get("downloaded_at", ""), reverse=True)
        max_page = max(0, (total - 1) // PAGE_SIZE)
        self.current_page = max(0, min(self.current_page, max_page))
        start = self.current_page * PAGE_SIZE
        page_entries = entries[start:start + PAGE_SIZE]

        for i, entry in enumerate(page_entries):
            self._build_row(self.list_frame, entry, i)

        self._update_pager(total)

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

    def _on_search(self, *_args):
        self._search_query = self._search_var.get().strip().lower()
        self.current_page = 0
        self.refresh()

    def _show_empty(self, msg):
        ctk.CTkLabel(
            self.list_frame, text=msg,
            font=(FONT_FAMILY, 13), text_color=FG_MUTED,
            wraplength=600, justify="center",
        ).grid(row=0, column=0, sticky="ew", pady=48, padx=20)

    def _build_row(self, parent, entry, index):
        uuid = entry.get("uuid")
        filepath = entry.get("filepath", "")
        on_disk = bool(filepath) and os.path.exists(filepath)

        row = ctk.CTkFrame(
            parent, fg_color=BG_CARD_ALT, corner_radius=10, border_width=1, border_color=BORDER
        )
        row.grid(row=index, column=0, sticky="ew", padx=6, pady=4)
        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            row, text="●",
            text_color=GREEN if on_disk else RED,
            font=(FONT_FAMILY, 12),
        ).grid(row=0, column=0, padx=(12, 6), pady=10)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.grid(row=0, column=1, sticky="ew", padx=4, pady=8)

        title = entry.get("title") or os.path.basename(filepath) or uuid or "（未命名）"
        artist = entry.get("artist") or "未知作者"
        ctk.CTkLabel(
            info, text=title, anchor="w", font=(FONT_FAMILY, 13, "bold"), text_color=FG_PRIMARY
        ).pack(anchor="w", fill="x")
        sub = f"{artist}  •  {os.path.basename(filepath) if filepath else '（无文件）'}"
        if not on_disk:
            sub += "  •  ⚠ 本地文件缺失"
        ctk.CTkLabel(
            info, text=sub, anchor="w", font=(FONT_FAMILY, 11), text_color=FG_SECONDARY
        ).pack(anchor="w", fill="x", pady=(2, 0))

        btns = ctk.CTkFrame(row, fg_color="transparent")
        btns.grid(row=0, column=2, sticky="e", padx=(6, 12), pady=8)

        if on_disk and self.player_widget is not None:
            ctk.CTkButton(
                btns, text="▶", width=34, height=30, corner_radius=8,
                fg_color=PILL_BG, hover_color=BG_HOVER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 12),
                command=lambda fp=filepath, e=entry: self._play(fp, e),
            ).pack(side="left", padx=3)

        if on_disk:
            ctk.CTkButton(
                btns, text="↑ 移入曲库", width=88, height=30, corner_radius=8,
                fg_color=GREEN, hover_color=GREEN_HOVER, text_color="#FFFFFF", font=(FONT_FAMILY, 11, "bold"),
                command=lambda u=uuid: self._add_to_library(u),
            ).pack(side="left", padx=3)
        else:
            ctk.CTkButton(
                btns, text="忘记记录", width=76, height=30, corner_radius=8,
                fg_color=PILL_BG, hover_color=BG_HOVER, text_color=FG_PRIMARY, font=(FONT_FAMILY, 11),
                command=lambda u=uuid: self._forget(u),
            ).pack(side="left", padx=3)

        ctk.CTkButton(
            btns, text="🗑", width=34, height=30, corner_radius=8,
            fg_color=RED_SOFT, hover_color=RED_HOVER, text_color="#FFFFFF", font=(FONT_FAMILY, 12),
            command=lambda u=uuid, fp=filepath: self._trash(u, fp),
        ).pack(side="left", padx=3)

    def _play(self, filepath, entry):
        if self.player_widget is None or not os.path.exists(filepath):
            return
        try:
            song_data = {
                "filepath": filepath,
                "title": entry.get("title", ""),
                "artist": entry.get("artist", ""),
                "id": entry.get("uuid", ""),
            }
            self.player_widget.playlist = [song_data]
            self.player_widget.play_song_at_index(0)
        except Exception as e:
            messagebox.showerror("播放错误", str(e))

    def _library_dir(self):
        return (
            self.config_manager.get("library_path")
            or self.config_manager.get("path")
            or ""
        )

    def _add_to_library(self, uuid):
        entry = self.manifest.get(uuid)
        if entry is None:
            messagebox.showerror("移动失败", f"未在清单中找到 UUID {uuid}。")
            return
        src = entry.get("filepath", "")
        if not src or not os.path.exists(src):
            messagebox.showerror("移动失败", f"源文件不存在：\n{src}")
            return

        library_dir = self._library_dir()
        if not library_dir:
            messagebox.showerror("未设置曲库目录", "请先在「偏好设置」中指定精选曲库文件夹。")
            return
        try:
            os.makedirs(library_dir, exist_ok=True)
        except OSError as e:
            messagebox.showerror("移动失败", f"无法创建曲库目录：\n{e}")
            return

        dst = os.path.join(library_dir, os.path.basename(src))
        if os.path.exists(dst) and os.path.normcase(dst) != os.path.normcase(src):
            base, ext = os.path.splitext(dst)
            i = 2
            while os.path.exists(f"{base} ({i}){ext}"):
                i += 1
            dst = f"{base} ({i}){ext}"

        try:
            shutil.move(src, dst)
        except OSError as e:
            messagebox.showerror("移动失败", f"无法移动文件：\n{e}")
            return

        self.manifest.move(uuid, dst, LOCATION_LIBRARY)
        self.refresh()

    def _add_all_to_library(self):
        entries = self.manifest.by_location(LOCATION_DOWNLOADS)
        movable = [e for e in entries if e.get("filepath") and os.path.exists(e["filepath"])]
        if not movable:
            messagebox.showinfo("提示", "当前没有可移入曲库的本地下载文件。")
            return
        if not messagebox.askyesno(
            "全部移入曲库",
            f"确定将下载暂存区中的 {len(movable)} 首歌曲全部移入精选曲库文件夹吗？",
        ):
            return
        for entry in movable:
            self._add_to_library(entry["uuid"])
        self.refresh()

    def _forget(self, uuid):
        if self.manifest is None or not uuid:
            return
        self.manifest.forget(uuid)
        self.refresh()

    def _forget_all_missing(self):
        if self.manifest is None:
            return
        candidates = [
            e for e in self.manifest.by_location(LOCATION_DOWNLOADS)
            if not (e.get("filepath") and os.path.exists(e["filepath"]))
        ]
        if not candidates:
            messagebox.showinfo("清理缺失项", "没有发现本地文件缺失的记录。")
            return
        if not messagebox.askyesno(
            "清理缺失项",
            f"确定移除 {len(candidates)} 条本地文件已不存在的记录吗？\n\n"
            "移除后这些歌曲将在下次同步时允许重新下载。若想永久屏蔽请使用删除图标。",
        ):
            return
        removed = self.manifest.prune_missing_at(LOCATION_DOWNLOADS)
        self.refresh()
        messagebox.showinfo("清理完成", f"已清理 {len(removed)} 条缺失记录，下次同步可重新下载。")

    def _forget_duplicates(self):
        if self.manifest is None:
            return
        dupes = self.manifest.find_duplicate_filepaths(LOCATION_DOWNLOADS)
        if not dupes:
            messagebox.showinfo("清理重复项", "未发现重复的文件路径。")
            return

        all_uuids = [u for uuids in dupes.values() for u in uuids]
        existing_files = [fp for fp in dupes.keys() if os.path.exists(fp)]

        msg = (
            f"发现 {len(dupes)} 个文件路径被 {len(all_uuids)} 条记录重复占用。\n\n"
            f"是否清除全部 {len(all_uuids)} 条记录以便下次干净地重新下载？"
        )
        if existing_files:
            msg += f"\n\n同时会删除磁盘上对应的 {len(existing_files)} 个冲突文件。"
        if not messagebox.askyesno("清理重复项", msg):
            return

        deleted_files = 0
        for fp in existing_files:
            try:
                os.remove(fp)
                deleted_files += 1
            except OSError as e:
                print(f"Could not delete duplicate file {fp}: {e}")
        removed = self.manifest.forget_uuids(all_uuids)
        self.refresh()
        messagebox.showinfo("清理完成", f"已移除 {removed} 条重复记录并删除 {deleted_files} 个冲突文件。")

    def _trash(self, uuid, filepath):
        if not messagebox.askyesno(
            "确认删除并忽略",
            "确定永久忽略此歌曲并删除本地文件吗？\n（之后同步时不会再重复下载，可在「已忽略」页面恢复）",
        ):
            return
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except OSError as e:
                messagebox.showwarning("删除失败", f"无法删除本地文件：\n{e}")
        self.manifest.trash(uuid)
        self.refresh()
