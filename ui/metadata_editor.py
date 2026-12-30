import os
import customtkinter as ctk
from tkinter import messagebox
from core.theme import (
    BG_DARK, BG_CARD, BG_INPUT, BG_HOVER, ACCENT, ACCENT_HOVER,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)


class MetadataEditorDialog(ctk.CTkToplevel):
    """歌曲元数据编辑弹窗。"""

    def __init__(self, parent, song_data, on_save_callback=None):
        super().__init__(parent)

        self.song_data = song_data
        self.on_save_callback = on_save_callback

        self.title("编辑歌曲元数据")
        self.geometry("540x640")
        self.resizable(False, False)
        self.configure(fg_color=BG_DARK)

        self.transient(parent)
        self.grab_set()

        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 270
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 320
        self.geometry(f"+{x}+{y}")

        self._create_widgets()

    def _create_widgets(self):
        header = ctk.CTkLabel(
            self,
            text="编辑歌曲信息与元数据",
            font=(FONT_FAMILY, 18, "bold"),
            text_color=FG_PRIMARY,
        )
        header.pack(pady=(20, 8), padx=24, anchor="w")

        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=8)

        self.entries = {}
        editable_fields = [
            ("title", "歌曲标题"),
            ("artist", "作者 / 艺术家"),
            ("genre", "风格 / 流派"),
            ("bpm", "节奏 (BPM)"),
            ("prompt", "创作提示词 (Prompt)"),
            ("lyrics", "歌词内容"),
        ]

        for field_key, field_label in editable_fields:
            ctk.CTkLabel(
                scroll_frame,
                text=field_label,
                anchor="w",
                font=(FONT_FAMILY, 12, "bold"),
                text_color=FG_SECONDARY,
            ).pack(anchor="w", padx=12, pady=(12, 4))

            if field_key in ("lyrics", "prompt"):
                entry = ctk.CTkTextbox(
                    scroll_frame,
                    height=100,
                    font=(FONT_FAMILY, 12),
                    fg_color=BG_INPUT,
                    border_width=1,
                    border_color=BORDER,
                    text_color=FG_PRIMARY,
                    corner_radius=8,
                )
                entry.pack(fill="x", padx=12, pady=(0, 4))
                current_value = self.song_data.get(field_key, "")
                if current_value:
                    entry.insert("1.0", current_value)
            else:
                entry = ctk.CTkEntry(
                    scroll_frame,
                    height=34,
                    font=(FONT_FAMILY, 12),
                    fg_color=BG_INPUT,
                    border_color=BORDER,
                    text_color=FG_PRIMARY,
                    corner_radius=8,
                )
                entry.pack(fill="x", padx=12, pady=(0, 4))
                current_value = self.song_data.get(field_key, "")
                if current_value and current_value != "--":
                    entry.insert(0, str(current_value))

            self.entries[field_key] = entry

        # 只读文件信息
        info_frame = ctk.CTkFrame(
            scroll_frame, fg_color=BG_INPUT, corner_radius=8, border_width=1, border_color=BORDER
        )
        info_frame.pack(fill="x", padx=12, pady=14)

        filepath = self.song_data.get("filepath", "未知")
        filename = os.path.basename(filepath) if filepath else "未知"
        ctk.CTkLabel(
            info_frame,
            text=f"本地文件：{filename}",
            font=(FONT_FAMILY, 11),
            text_color=FG_MUTED,
            anchor="w",
        ).pack(padx=12, pady=8, anchor="w")

        # 底部操作按钮
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(8, 18))

        ctk.CTkButton(
            button_frame,
            text="取消",
            command=self.destroy,
            fg_color="transparent",
            hover_color=BG_HOVER,
            border_width=1,
            border_color=BORDER,
            text_color=FG_SECONDARY,
            font=(FONT_FAMILY, 12),
            height=36,
            width=100,
            corner_radius=8,
        ).pack(side="left")

        ctk.CTkButton(
            button_frame,
            text="保存修改",
            command=self.save_changes,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 12, "bold"),
            height=36,
            width=140,
            corner_radius=8,
        ).pack(side="right")

    def save_changes(self):
        try:
            updated_data = {}
            for field_key, entry_widget in self.entries.items():
                if isinstance(entry_widget, ctk.CTkTextbox):
                    value = entry_widget.get("1.0", "end-1c").strip()
                else:
                    value = entry_widget.get().strip()
                updated_data[field_key] = value

            filepath = self.song_data.get("filepath")
            if filepath and os.path.exists(filepath):
                from core.utils import save_metadata_to_file

                if save_metadata_to_file(filepath, updated_data):
                    messagebox.showinfo("保存成功", "歌曲元数据已成功更新！")
                    if self.on_save_callback:
                        self.on_save_callback(updated_data)
                    self.destroy()
                else:
                    messagebox.showerror("保存失败", "无法将元数据写入音频文件。")
            else:
                messagebox.showerror("文件不存在", "找不到对应的本地音频文件。")
        except Exception as e:
            messagebox.showerror("错误", f"保存元数据失败：{e}")
