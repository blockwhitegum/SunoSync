from PIL import ImageFont

# --- 星夜黑胶 (Midnight Studio) 现代暗黑音乐配色 ---
BG_DARK = "#0E0F14"         # 主窗口深邃背景
BG_SIDEBAR = "#13151D"      # 侧边栏深石板灰
BG_CARD = "#181B26"         # 主卡片/容器表面
BG_CARD_ALT = "#1E2230"     # 次级卡片/强调行
BG_INPUT = "#141720"        # 输入框表面
BG_HOVER = "#23283A"        # 悬浮高亮
BG_PLAYER = "#11131B"       # 底部播放器栏

FG_PRIMARY = "#F3F4F6"      # 主文字（柔和亮白）
FG_SECONDARY = "#94A3B8"    # 次要文字（高级冷灰）
FG_MUTED = "#64748B"        # 弱化提示文字

ACCENT = "#7C5CFF"          # 品牌主色（电光紫）
ACCENT_HOVER = "#6746F0"    # 品牌主色悬停
ACCENT_SOFT = "#221D3D"     # 紫色微光底色（选中态）
ACCENT_TEXT = "#C4B5FD"     # 浅紫高亮字

PINK = "#EC4899"            # 辅助玫红
GREEN = "#10B981"           # 翡翠绿（成功/保留）
GREEN_HOVER = "#059669"
YELLOW = "#F59E0B"          # 琥珀金（星标/收藏）
RED = "#EF4444"             # 珊瑚红（危险/删除）
RED_HOVER = "#DC2626"
RED_SOFT = "#3B1820"

BORDER = "#262B3D"          # 柔和分割线/卡片边框
BORDER_LIGHT = "#333A52"    # 较亮边框
PILL_BG = "#222638"         # 未选中胶囊/次级按钮

FONT_FAMILY = "Microsoft YaHei UI"
MONO_FONT = "Consolas"


class ThemeManager:
    def __init__(self):
        self.bg_dark = BG_DARK
        self.bg_sidebar = BG_SIDEBAR
        self.card_bg = BG_CARD
        self.bg_card = BG_CARD
        self.bg_input = BG_INPUT
        self.hover_row = BG_HOVER
        self.player_bg = BG_PLAYER

        self.fg_primary = FG_PRIMARY
        self.fg_secondary = FG_SECONDARY
        self.fg_muted = FG_MUTED

        self.accent_purple = ACCENT
        self.accent_purple_hover = ACCENT_HOVER
        self.accent_soft = ACCENT_SOFT
        self.accent_pink = PINK
        self.accent_red = RED
        self.accent_green = GREEN
        self.accent_yellow = YELLOW

        self.accent_navy = "#1A1D2D"
        self.accent_navy_light = "#282D45"

        self.border_subtle = BORDER
        self.card_border = BORDER
        self.pill_inactive = PILL_BG

        # 中文字体栈
        self.font_family = FONT_FAMILY
        self.font_fallback = "Segoe UI"

        self.section_font = (self.font_family, 12, "bold")
        self.title_font = (self.font_family, 24, "bold")
        self.mono_font = (MONO_FONT, 10)
        self.nav_font = (self.font_family, 12, "bold")
        self.body_font = (self.font_family, 12)
        self.small_font = (self.font_family, 11)

    def load_title_font(self, size):
        for font_name in ("msyhbd.ttc", "msyh.ttc", "arial.ttf"):
            try:
                return ImageFont.truetype(font_name, size)
            except OSError:
                continue
        return ImageFont.load_default()

    def apply_treeview_style(self):
        import tkinter.ttk as ttk
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "Treeview",
            background=self.card_bg,
            foreground=self.fg_primary,
            fieldbackground=self.card_bg,
            borderwidth=0,
            rowheight=32,
            font=self.body_font,
        )
        style.map(
            "Treeview",
            background=[("selected", self.accent_soft)],
            foreground=[("selected", self.fg_primary)],
        )
        style.configure(
            "Treeview.Heading",
            background=self.bg_sidebar,
            foreground=self.fg_secondary,
            relief="flat",
            font=self.nav_font,
        )
        style.map(
            "Treeview.Heading",
            background=[("active", self.hover_row)],
        )
