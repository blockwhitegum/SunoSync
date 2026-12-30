import customtkinter as ctk
import json
import os
import shutil
import time
import uuid
import appdirs
from tkinter import messagebox
from core.utils import safe_messagebox
from core.theme import (
    BG_CARD, BG_INPUT, BG_HOVER, ACCENT, ACCENT_HOVER, ACCENT_SOFT,
    GREEN, GREEN_HOVER, RED, RED_HOVER,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)


class PromptManager:
    """管理本地保存的 Suno 提示词 JSON 文件。"""

    def __init__(self, filename="prompts.json"):
        data_dir = appdirs.user_data_dir("SunoSync", "InternetThot")
        self.filepath = os.path.join(data_dir, filename)
        os.makedirs(data_dir, exist_ok=True)

        if not os.path.exists(self.filepath):
            legacy_path = os.path.join(
                appdirs.user_data_dir("SunoSync", "SunoSync"), filename
            )
            if os.path.exists(legacy_path):
                try:
                    shutil.copy2(legacy_path, self.filepath)
                    print(f"Vault: migrated prompts from {legacy_path} to {self.filepath}")
                except Exception as e:
                    print(f"Vault: failed to migrate prompts from {legacy_path}: {e}")

        self.prompts = {}
        self.load()

    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.prompts = json.load(f)
            except Exception:
                self.prompts = {}

    def save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.prompts, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving prompts: {e}")

    def add_prompt(self, title, text, tags=""):
        uid = str(uuid.uuid4())
        self.prompts[uid] = {
            "title": title,
            "text": text,
            "tags": [t.strip() for t in tags.split(",") if t.strip()] if isinstance(tags, str) else tags,
            "created_at": time.time(),
        }
        self.save()
        return uid

    def delete_prompt(self, uid):
        if uid in self.prompts:
            del self.prompts[uid]
            self.save()
            return True
        return False

    def get_all(self):
        return dict(sorted(self.prompts.items(), key=lambda item: item[1]["title"].lower()))


class VaultTab(ctk.CTkFrame):
    """提示词灵感库视图。"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.manager = PromptManager()
        self.selected_uid = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- 左侧提示词列表 ---
        self.sidebar = ctk.CTkFrame(
            self,
            width=270,
            corner_radius=12,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
        )
        self.sidebar.grid(row=0, column=0, sticky="ns", padx=(12, 8), pady=12)
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦  提示词库",
            font=(FONT_FAMILY, 16, "bold"),
            text_color=FG_PRIMARY,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(14, 8))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self.refresh_list)
        self.search = ctk.CTkEntry(
            self.sidebar,
            placeholder_text="搜索提示词标题...",
            textvariable=self.search_var,
            height=34,
            corner_radius=8,
            font=(FONT_FAMILY, 12),
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=FG_PRIMARY,
            placeholder_text_color=FG_MUTED,
        )
        self.search.pack(fill="x", padx=12, pady=(0, 10))

        ctk.CTkButton(
            self.sidebar,
            text="＋ 新建提示词",
            command=self.new_prompt,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            height=36,
            font=(FONT_FAMILY, 13, "bold"),
            corner_radius=10,
        ).pack(fill="x", padx=12, pady=(0, 10))

        self.scroll_list = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.scroll_list.pack(fill="both", expand=True, padx=6, pady=(0, 8))

        # --- 右侧编辑区 ---
        self.content = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        self.content.grid(row=0, column=1, sticky="nsew", padx=(4, 12), pady=12)

        inner = ctk.CTkFrame(self.content, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=22, pady=18)

        ctk.CTkLabel(
            inner, text="标题", anchor="w", font=(FONT_FAMILY, 12, "bold"), text_color=FG_SECONDARY
        ).pack(anchor="w")
        self.title_entry = ctk.CTkEntry(
            inner,
            placeholder_text="例如：赛博朋克合成波 / 抒情钢琴男声",
            height=36,
            corner_radius=8,
            font=(FONT_FAMILY, 13),
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=FG_PRIMARY,
            placeholder_text_color=FG_MUTED,
        )
        self.title_entry.pack(fill="x", pady=(6, 14))

        ctk.CTkLabel(
            inner, text="风格标签（用逗号分隔）", anchor="w", font=(FONT_FAMILY, 12, "bold"), text_color=FG_SECONDARY
        ).pack(anchor="w")
        self.tags_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Dark, Synthwave, Fast, Female Vocals",
            height=36,
            corner_radius=8,
            font=(FONT_FAMILY, 12),
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=FG_PRIMARY,
            placeholder_text_color=FG_MUTED,
        )
        self.tags_entry.pack(fill="x", pady=(6, 14))

        ctk.CTkLabel(
            inner, text="提示词正文 (Prompt / Lyrics)", anchor="w", font=(FONT_FAMILY, 12, "bold"), text_color=FG_SECONDARY
        ).pack(anchor="w")
        self.prompt_text = ctk.CTkTextbox(
            inner,
            font=(FONT_FAMILY, 13),
            fg_color=BG_INPUT,
            text_color=FG_PRIMARY,
            border_width=1,
            border_color=BORDER,
            corner_radius=10,
        )
        self.prompt_text.pack(fill="both", expand=True, pady=(6, 16))

        # 底部操作按钮
        self.btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        self.btn_frame.pack(fill="x")

        self.del_btn = ctk.CTkButton(
            self.btn_frame,
            text="删除",
            command=self.delete_current,
            fg_color="transparent",
            hover_color=RED_HOVER,
            border_width=1,
            border_color=RED,
            text_color=RED,
            width=90,
            height=36,
            font=(FONT_FAMILY, 12, "bold"),
            corner_radius=8,
        )
        self.del_btn.pack(side="left")

        self.save_btn = ctk.CTkButton(
            self.btn_frame,
            text="保存",
            command=self.save_prompt,
            width=100,
            height=36,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 13, "bold"),
            corner_radius=8,
        )
        self.save_btn.pack(side="right", padx=(8, 0))

        self.copy_btn = ctk.CTkButton(
            self.btn_frame,
            text="一键复制",
            command=self.copy_to_clipboard,
            width=110,
            height=36,
            fg_color=GREEN,
            hover_color=GREEN_HOVER,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 13, "bold"),
            corner_radius=8,
        )
        self.copy_btn.pack(side="right", padx=6)

        self.status_lbl = ctk.CTkLabel(
            self.btn_frame, text="", text_color=GREEN, font=(FONT_FAMILY, 12, "bold")
        )
        self.status_lbl.pack(side="right", padx=12)

        self.prompt_buttons = {}
        self.refresh_list()
        self.new_prompt()

    def refresh(self):
        self.manager.load()
        self.refresh_list()

    def refresh_list(self, *args):
        for w in self.scroll_list.winfo_children():
            w.destroy()
        self.prompt_buttons.clear()

        search = self.search_var.get().lower()
        all_prompts = self.manager.get_all()

        if not all_prompts:
            ctk.CTkLabel(
                self.scroll_list,
                text="暂无保存的提示词",
                font=(FONT_FAMILY, 12),
                text_color=FG_MUTED,
            ).pack(pady=24)
            return

        for uid, data in all_prompts.items():
            title = data.get("title", "未命名")
            if search and search not in title.lower():
                continue

            btn = ctk.CTkButton(
                self.scroll_list,
                text=f"  {title}",
                anchor="w",
                fg_color=ACCENT_SOFT if uid == self.selected_uid else "transparent",
                text_color=FG_PRIMARY if uid == self.selected_uid else FG_SECONDARY,
                hover_color=BG_HOVER,
                corner_radius=8,
                height=34,
                font=(FONT_FAMILY, 12),
                command=lambda u=uid: self.load_prompt(u),
            )
            btn.pack(fill="x", pady=2)
            self.prompt_buttons[uid] = btn

    def load_prompt(self, uid):
        if uid not in self.manager.prompts:
            return

        data = self.manager.prompts[uid]
        self.selected_uid = uid

        self.title_entry.delete(0, "end")
        self.title_entry.insert(0, data.get("title", ""))

        tags = data.get("tags", [])
        self.tags_entry.delete(0, "end")
        self.tags_entry.insert(0, ", ".join(tags) if isinstance(tags, list) else str(tags))

        self.prompt_text.delete("1.0", "end")
        raw_text = data.get("text", "")
        if raw_text:
            self.prompt_text.insert("1.0", raw_text.replace("\\n", "\n"))

        for u, btn in self.prompt_buttons.items():
            btn.configure(
                fg_color=ACCENT_SOFT if u == uid else "transparent",
                text_color=FG_PRIMARY if u == uid else FG_SECONDARY,
            )

    def new_prompt(self):
        self.selected_uid = None
        self.title_entry.delete(0, "end")
        self.tags_entry.delete(0, "end")
        self.prompt_text.delete("1.0", "end")

    def save_prompt(self):
        title = self.title_entry.get().strip()
        text = self.prompt_text.get("1.0", "end-1c").strip()
        tags = self.tags_entry.get().strip()

        if not title:
            safe_messagebox(messagebox.showerror, "提示", "标题不能为空")
            return

        if self.selected_uid:
            self.manager.prompts[self.selected_uid]["title"] = title
            self.manager.prompts[self.selected_uid]["text"] = text
            self.manager.prompts[self.selected_uid]["tags"] = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
            self.manager.save()
        else:
            self.selected_uid = self.manager.add_prompt(title, text, tags)

        self.refresh_list()
        self.show_status("✓ 已保存")
        self.load_prompt(self.selected_uid)

    def delete_current(self):
        if not self.selected_uid:
            return
        if safe_messagebox(messagebox.askyesno, "确认删除", "确定要删除这条提示词吗？"):
            self.manager.delete_prompt(self.selected_uid)
            self.new_prompt()
            self.refresh_list()

    def copy_to_clipboard(self):
        text = self.prompt_text.get("1.0", "end-1c")
        if text:
            import pyperclip
            pyperclip.copy(text)
            self.show_status("✓ 已复制到剪贴板")

    def show_status(self, msg):
        self.status_lbl.configure(text=msg)
        self.after(2200, lambda: self.status_lbl.configure(text=""))
