"""
styles.py - Genshin Impact Inspired UI Styles for 5G NR Link Budget Calculator
Implements the signature ivory-white + champagne gold + glassmorphism aesthetic.
"""

import math
import sys
import tkinter as tk

# ============================================================
# Platform-compatible Frame
# ============================================================

Frame = tk.Frame
_FONT_FAMILY = "Microsoft YaHei UI"

# ============================================================
# Color Palette - Genshin Impact Inspired
# ============================================================

COLORS = {
    # Primary background - warm ivory/cream
    "bg_primary": "#FAF6F0",           # Warm ivory white
    "bg_secondary": "#F5EFE6",         # Slightly darker cream
    "bg_dark": "#E8E0D4",              # Darker cream for depth

    # Glassmorphism card backgrounds
    "glass_light": "#FFFFFF",          # Pure white for glass base
    "glass_alpha": 220,                # Alpha for glass (0-255)
    "glass_border": "#E8DDD0",         # Soft beige border

    # Champagne gold accents
    "gold_primary": "#D4A84B",         # Rich champagne gold
    "gold_light": "#E8C97A",           # Light gold
    "gold_dark": "#B8923A",            # Dark gold
    "gold_pale": "#F0E0B8",            # Pale gold for backgrounds
    "gold_shimmer": "#FFE8A0",         # Shimmer highlight

    # Text colors
    "text_primary": "#3D3229",         # Dark warm brown
    "text_secondary": "#6B5E52",       # Medium brown
    "text_muted": "#9A8E82",           # Light brown/gray
    "text_gold": "#C4943A",            # Gold text

    # Element attribute colors (subtle accents)
    "element_anemo": "#74C2A8",        # Wind green
    "element_geo": "#FAB632",          # Geo yellow
    "element_pyro": "#EF7A35",         # Fire orange
    "element_hydro": "#4CC2F1",        # Water blue
    "element_cryo": "#9FD6E3",         # Ice cyan
    "element_electro": "#AF8EC1",      # Electro purple
    "element_dendro": "#A5C23B",       # Dendro green

    # UI state colors
    "state_active": "#D4A84B",         # Gold active
    "state_hover": "#E8C97A",          # Light gold hover
    "state_disabled": "#C4B8A8",       # Muted disabled
    "state_error": "#E07060",          # Soft red error
    "state_success": "#7DB88A",        # Soft green success

    # Gradient definitions (for borders/highlights)
    "gradient_gold": ("#F0E0B8", "#D4A84B", "#B8923A"),
    "gradient_ivory": ("#FFFFFF", "#FAF6F0", "#F0E8DC"),
}


# ============================================================
# Font Configuration
# ============================================================

FONTS = {
    "title": ("Microsoft YaHei UI", 16, "bold"),
    "subtitle": ("Microsoft YaHei UI", 12, "bold"),
    "heading": ("Microsoft YaHei UI", 11, "bold"),
    "body": ("Microsoft YaHei UI", 10, "normal"),
    "body_bold": ("Microsoft YaHei UI", 10, "bold"),
    "caption": ("Microsoft YaHei UI", 9, "normal"),
    "caption_bold": ("Microsoft YaHei UI", 9, "bold"),
    "mono": ("Consolas", 10, "normal"),
    "mono_small": ("Consolas", 9, "normal"),
}

# Fallback font stack (for cross-platform compatibility)
FONT_FALLBACK = (_FONT_FAMILY, "SimHei", "PingFang SC", "Noto Sans CJK SC", "sans-serif")


# ============================================================
# Custom Tkinter Style Definitions
# ============================================================

def apply_styles(style):
    """Apply all custom styles to a ttk.Style object."""
    # Use clam theme for full color control (aqua on macOS limits custom colors)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    # Configure base font
    style.configure(".", font=FONTS["body"])

    # --- Frame Styles ---
    style.configure(
        "Genshin.TFrame",
        background=COLORS["bg_primary"],
    )

    style.configure(
        "Glass.TFrame",
        background=COLORS["glass_light"],
    )

    style.configure(
        "GoldBorder.TFrame",
        background=COLORS["bg_primary"],
    )

    # --- Label Styles ---
    style.configure(
        "Genshin.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["text_primary"],
        font=FONTS["body"],
    )

    style.configure(
        "GenshinTitle.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["text_primary"],
        font=FONTS["title"],
    )

    style.configure(
        "GenshinSubtitle.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["text_secondary"],
        font=FONTS["subtitle"],
    )

    style.configure(
        "GenshinHeading.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["text_primary"],
        font=FONTS["heading"],
    )

    style.configure(
        "GenshinCaption.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["text_muted"],
        font=FONTS["caption"],
    )

    style.configure(
        "GenshinGold.TLabel",
        background=COLORS["bg_primary"],
        foreground=COLORS["gold_primary"],
        font=FONTS["body_bold"],
    )

    # --- Button Styles ---
    style.configure(
        "Genshin.TButton",
        font=FONTS["body_bold"],
        foreground=COLORS["text_primary"],
        background=COLORS["bg_secondary"],
    )

    style.configure(
        "GenshinGold.TButton",
        font=FONTS["body_bold"],
        foreground="#FFFFFF",
        background=COLORS["gold_primary"],
    )

    style.map(
        "GenshinGold.TButton",
        background=[("active", COLORS["gold_light"]), ("pressed", COLORS["gold_dark"])],
        foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")],
    )

    # --- Entry Styles ---
    style.configure(
        "Genshin.TEntry",
        font=FONTS["body"],
        fieldbackground=COLORS["glass_light"],
        foreground=COLORS["text_primary"],
    )

    # --- Combobox Styles ---
    # Configure default TCombobox so all comboboxes pick this up automatically
    style.configure(
        "TCombobox",
        font=FONTS["body"],
        fieldbackground=COLORS["glass_light"],
        foreground=COLORS["text_primary"],
        background=COLORS["bg_secondary"],
        arrowcolor=COLORS["gold_primary"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", COLORS["glass_light"]), ("active", COLORS["glass_light"])],
        selectbackground=[("readonly", COLORS["gold_pale"])],
        selectforeground=[("readonly", COLORS["text_primary"])],
    )

    # Also keep the named variant for explicit use
    style.configure(
        "Genshin.TCombobox",
        font=FONTS["body"],
        fieldbackground=COLORS["glass_light"],
        foreground=COLORS["text_primary"],
        background=COLORS["bg_secondary"],
        arrowcolor=COLORS["gold_primary"],
    )

    # --- Notebook (Tab) Styles ---
    style.configure(
        "Genshin.TNotebook",
        background=COLORS["bg_primary"],
        tabmargins=[2, 5, 2, 0],
    )

    style.configure(
        "Genshin.TNotebook.Tab",
        font=FONTS["body_bold"],
        padding=[15, 8],
        background=COLORS["bg_secondary"],
        foreground=COLORS["text_secondary"],
    )

    style.map(
        "Genshin.TNotebook.Tab",
        background=[("selected", COLORS["gold_pale"]), ("active", COLORS["bg_dark"])],
        foreground=[("selected", COLORS["text_primary"]), ("active", COLORS["text_primary"])],
        expand=[("selected", [1, 1, 1, 0])],
    )

    # --- Scrollbar Styles ---
    style.configure(
        "Vertical.TScrollbar",
        background=COLORS["bg_secondary"],
        troughcolor=COLORS["bg_primary"],
        bordercolor=COLORS["bg_primary"],
        arrowcolor=COLORS["gold_primary"],
        gripcount=0,
    )
    style.map(
        "Vertical.TScrollbar",
        background=[("active", COLORS["gold_pale"]), ("pressed", COLORS["gold_primary"])],
    )

    # --- Separator ---
    style.configure(
        "Genshin.TSeparator",
        background=COLORS["gold_pale"],
    )

    # --- Checkbutton ---
    style.configure(
        "Genshin.TCheckbutton",
        font=FONTS["body"],
        background=COLORS["bg_primary"],
        foreground=COLORS["text_primary"],
    )

    # --- Radiobutton ---
    style.configure(
        "Genshin.TRadiobutton",
        font=FONTS["body"],
        background=COLORS["bg_primary"],
        foreground=COLORS["text_primary"],
    )

    # --- Labelframe (Card style) ---
    style.configure(
        "GenshinCard.TLabelframe",
        background=COLORS["bg_primary"],
        borderwidth=1,
    )

    style.configure(
        "GenshinCard.TLabelframe.Label",
        font=FONTS["heading"],
        background=COLORS["bg_primary"],
        foreground=COLORS["gold_dark"],
    )

    return style


# ============================================================
# Canvas Drawing Helpers
# ============================================================

def draw_rounded_rect(canvas, x, y, w, h, radius, fill, outline=None, width=1, alpha=255):
    """Draw a rounded rectangle on a canvas with optional alpha transparency."""
    # Create polygon points for rounded rectangle
    points = [
        x + radius, y,
        x + w - radius, y,
        x + w, y,
        x + w, y + radius,
        x + w, y + h - radius,
        x + w, y + h,
        x + w - radius, y + h,
        x + radius, y + h,
        x, y + h,
        x, y + h - radius,
        x, y + radius,
        x, y,
    ]

    # Convert hex color to RGBA
    if fill.startswith('#'):
        r = int(fill[1:3], 16)
        g = int(fill[3:5], 16)
        b = int(fill[5:7], 16)
        fill_rgba = f'#{r:02x}{g:02x}{b:02x}'
    else:
        fill_rgba = fill

    item = canvas.create_polygon(
        points,
        fill=fill_rgba,
        outline=outline,
        width=width,
        smooth=True,
    )
    return item


def draw_gold_border(canvas, x, y, w, h, radius, width=2):
    """Draw a decorative gold gradient border."""
    # Outer glow
    canvas.create_line(
        x + radius, y, x + w - radius, y,
        fill=COLORS["gold_shimmer"], width=width + 1, smooth=True
    )
    canvas.create_line(
        x + w, y + radius, x + w, y + h - radius,
        fill=COLORS["gold_shimmer"], width=width + 1, smooth=True
    )
    canvas.create_line(
        x + w - radius, y + h, x + radius, y + h,
        fill=COLORS["gold_dark"], width=width + 1, smooth=True
    )
    canvas.create_line(
        x, y + h - radius, x, y + radius,
        fill=COLORS["gold_dark"], width=width + 1, smooth=True
    )

    # Inner solid border
    canvas.create_line(
        x + radius, y + width, x + w - radius, y + width,
        fill=COLORS["gold_primary"], width=1, smooth=True
    )


def draw_star(canvas, cx, cy, size, fill, outline=None):
    """Draw a 4-pointed star (Genshin Vision style)."""
    points = []
    for i in range(8):
        angle = math.radians(i * 45 - 45)
        if i % 2 == 0:
            r = size  # outer point
        else:
            r = size * 0.4  # inner point
        px = cx + r * math.cos(angle)
        py = cy + r * math.sin(angle)
        points.extend([px, py])

    return canvas.create_polygon(
        points,
        fill=fill,
        outline=outline,
        width=1,
        smooth=True
    )


def draw_decorative_corner(canvas, x, y, size, color, position='tl'):
    """Draw decorative corner ornament (L-shape with star)."""
    if position == 'tl':  # top-left
        canvas.create_line(x, y + size, x, y, x + size, y, fill=color, width=2)
        draw_star(canvas, x + size//2, y + size//2, 4, color)
    elif position == 'tr':  # top-right
        canvas.create_line(x - size, y, x, y, x, y + size, fill=color, width=2)
        draw_star(canvas, x - size//2, y + size//2, 4, color)
    elif position == 'bl':  # bottom-left
        canvas.create_line(x, y - size, x, y, x + size, y, fill=color, width=2)
        draw_star(canvas, x + size//2, y - size//2, 4, color)
    elif position == 'br':  # bottom-right
        canvas.create_line(x - size, y, x, y, x, y - size, fill=color, width=2)
        draw_star(canvas, x - size//2, y - size//2, 4, color)


# ============================================================
# Widget Configuration Helpers
# ============================================================

def style_label(widget, style="body", color_key="text_primary"):
    """Apply Genshin style to a tkinter Label widget."""
    font_key = style if style in FONTS else "body"
    widget.configure(
        font=FONTS[font_key],
        bg=COLORS["bg_primary"],
        fg=COLORS[color_key],
    )
    return widget


def style_entry(widget):
    """Apply Genshin style to a tkinter Entry widget."""
    widget.configure(
        font=FONTS["body"],
        bg=COLORS["glass_light"],
        fg=COLORS["text_primary"],
        relief="solid",
        bd=1,
        highlightbackground=COLORS["gold_pale"],
        highlightcolor=COLORS["gold_primary"],
        highlightthickness=1,
        insertbackground=COLORS["gold_primary"],
    )
    return widget


def style_button(widget, variant="primary"):
    """Apply Genshin style to a tkinter Button widget."""
    if variant == "primary":
        widget.configure(
            font=FONTS["body_bold"],
            bg=COLORS["gold_primary"],
            fg="white",
            activebackground=COLORS["gold_light"],
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=8,
        )
    elif variant == "secondary":
        widget.configure(
            font=FONTS["body"],
            bg=COLORS["bg_secondary"],
            fg=COLORS["text_primary"],
            activebackground=COLORS["bg_dark"],
            activeforeground=COLORS["text_primary"],
            relief="solid",
            bd=1,
            cursor="hand2",
            padx=15,
            pady=6,
        )
    elif variant == "ghost":
        widget.configure(
            font=FONTS["caption"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_muted"],
            activebackground=COLORS["bg_secondary"],
            activeforeground=COLORS["text_secondary"],
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=4,
        )
    return widget


def style_combobox(widget):
    """Apply Genshin style to a ttk.Combobox widget."""
    # Note: Combobox styling is mostly done through ttk.Style
    # This is for any additional widget-level config
    pass


# ============================================================
# Window Styling
# ============================================================

def apply_window_style(root):
    """Apply global window styling - resizable, no fixed size."""
    root.configure(bg=COLORS["bg_primary"])

    # Set reasonable minimum window size (for laptop screens)
    root.minsize(1000, 650)

    # Use ~80% of screen size as initial size (leaves room for dock/menu bar)
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    window_w = int(screen_w * 0.80)
    window_h = int(screen_h * 0.80)
    # Cap maximum initial size
    window_w = min(window_w, 1500)
    window_h = min(window_h, 900)
    x = (screen_w - window_w) // 2
    y = (screen_h - window_h) // 2
    # Ensure window top doesn't hide under macOS menu bar
    y = max(y, 30)
    root.geometry(f"{window_w}x{window_h}+{x}+{y}")

    # Allow window resizing
    root.resizable(True, True)

    # Combobox dropdown listbox styling (warm ivory theme)
    root.option_add('*TCombobox*Listbox.background', COLORS["glass_light"])
    root.option_add('*TCombobox*Listbox.foreground', COLORS["text_primary"])
    root.option_add('*TCombobox*Listbox.selectBackground', COLORS["gold_pale"])
    root.option_add('*TCombobox*Listbox.selectForeground', COLORS["text_primary"])
    root.option_add('*TCombobox*Listbox.relief', 'solid')
    root.option_add('*TCombobox*Listbox.borderwidth', '1')
