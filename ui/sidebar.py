import customtkinter as ctk
from core.theme import (
    BG_SIDEBAR, BG_HOVER, ACCENT, ACCENT_SOFT, ACCENT_TEXT,
    FG_PRIMARY, FG_SECONDARY, FG_MUTED, BORDER, FONT_FAMILY,
)


class Sidebar(ctk.CTkFrame):
    """现代音乐客户端风格左侧导航栏。"""

    def __init__(self, parent, on_navigate, **kwargs):
        super().__init__(
            parent,
            width=232,
            corner_radius=0,
            fg_color=BG_SIDEBAR,
            **kwargs,
        )
        self.grid_propagate(False)
        self.pack_propagate(False)

        self.on_navigate = on_navigate
        self.buttons = {}
        self.indicators = {}

        self._create_widgets()

    def _create_widgets(self):
        # --- 品牌头部 ---
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(22, 16), padx=18)

        brand_row = ctk.CTkFrame(header_frame, fg_color="transparent")
        brand_row.pack(fill="x")

        # 品牌徽标圆角块
        badge = ctk.CTkLabel(
            brand_row,
            text="♫",
            width=36,
            height=36,
            corner_radius=10,
            fg_color=ACCENT,
            text_color="#FFFFFF",
            font=(FONT_FAMILY, 17, "bold"),
        )
        badge.pack(side="left", padx=(0, 10))

        title_col = ctk.CTkFrame(brand_row, fg_color="transparent")
        title_col.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            title_col,
            text="SunoSync",
            font=(FONT_FAMILY, 17, "bold"),
            text_color=FG_PRIMARY,
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_col,
            text="AI 音乐库同步助手",
            font=(FONT_FAMILY, 10),
            text_color=FG_MUTED,
            anchor="w",
        ).pack(anchor="w")

        # 分割线
        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=(0, 14))

        # --- 主导航区域 ---
        self.nav_container = ctk.CTkFrame(self, fg_color="transparent")
        self.nav_container.pack(side="top", fill="both", expand=True, anchor="n")

        self._add_section_label("发现与概览", self.nav_container)
        self._add_nav_item("仪表盘", "◈", "dashboard", parent=self.nav_container)
        self._add_nav_item("批量下载", "⬇", "downloader", parent=self.nav_container)

        self._add_section_label("我的音乐", self.nav_container, top_pad=14)
        self._add_nav_item("下载暂存", "📥", "downloads", parent=self.nav_container)
        self._add_nav_item("精选曲库", "🎵", "library", parent=self.nav_container)
        self._add_nav_item("已忽略", "⊘", "ignored", parent=self.nav_container)

        self._add_section_label("创作工具", self.nav_container, top_pad=14)
        self._add_nav_item("提示词库", "✦", "vault", parent=self.nav_container)

        # --- 底部设置区域 ---
        self.bottom_container = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_container.pack(side="bottom", fill="x", pady=(8, 16))

        ctk.CTkFrame(self.bottom_container, height=1, fg_color=BORDER).pack(
            fill="x", padx=16, pady=(0, 10)
        )
        self._add_nav_item("偏好设置", "⚙", "settings", parent=self.bottom_container)

    def _add_section_label(self, text, parent, top_pad=2):
        ctk.CTkLabel(
            parent,
            text=text,
            font=(FONT_FAMILY, 10, "bold"),
            text_color=FG_MUTED,
            anchor="w",
        ).pack(fill="x", padx=22, pady=(top_pad, 4))

    def set_active(self, view_name):
        """更新导航项选中态。"""
        for name, btn in self.buttons.items():
            if name == view_name:
                btn.configure(
                    fg_color=ACCENT_SOFT,
                    text_color=FG_PRIMARY,
                    hover_color=ACCENT_SOFT,
                    font=(FONT_FAMILY, 13, "bold"),
                )
                if name in self.indicators:
                    self.indicators[name].configure(fg_color=ACCENT)
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=FG_SECONDARY,
                    hover_color=BG_HOVER,
                    font=(FONT_FAMILY, 13),
                )
                if name in self.indicators:
                    self.indicators[name].configure(fg_color="transparent")

    def handle_click(self, view_name):
        self.on_navigate(view_name)

    def _add_nav_item(self, text, icon, view_name, parent=None, bottom=False):
        target = parent if parent else self

        item_frame = ctk.CTkFrame(target, fg_color="transparent", height=40)
        item_frame.pack(fill="x", pady=2, padx=10)

        indicator = ctk.CTkFrame(
            item_frame,
            width=4,
            height=22,
            fg_color="transparent",
            corner_radius=2,
        )
        indicator.pack(side="left", padx=(2, 6), pady=8)
        self.indicators[view_name] = indicator

        btn = ctk.CTkButton(
            item_frame,
            text=f"  {icon}   {text}",
            anchor="w",
            command=lambda: self.handle_click(view_name),
            fg_color="transparent",
            text_color=FG_SECONDARY,
            hover_color=BG_HOVER,
            corner_radius=10,
            height=38,
            font=(FONT_FAMILY, 13),
        )
        btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.buttons[view_name] = btn
