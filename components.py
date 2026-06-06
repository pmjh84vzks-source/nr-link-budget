"""
components.py - Custom UI Components with Genshin Impact Style
Glass cards, golden buttons, styled entries, and decorative elements.
"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw, ImageFilter, ImageChops
import os
import sys

from styles import COLORS, FONTS, draw_star


# ============================================================
# Glassmorphism Card Frame
# ============================================================

class GlassCard(tk.Frame):
    """
    A card with glassmorphism effect - semi-transparent with subtle border glow.
    Uses PIL to create a blurred background effect.
    """

    def __init__(self, parent, title=None, title_color=None,
                 padding=15, radius=12, **kwargs):
        self.card_radius = radius
        self.card_title = title
        self.title_color = title_color or COLORS["gold_dark"]

        # Extract custom bg color if provided
        bg_color = kwargs.pop('bg', COLORS["bg_primary"])

        super().__init__(parent, bg=bg_color, **kwargs)

        self.padding = padding

        # Create inner frame for content with cream background
        self.inner_bg = COLORS["glass_light"]
        self.content = tk.Frame(self, bg=self.inner_bg, padx=padding, pady=padding)
        self.content.pack(fill="both", expand=True, padx=2, pady=2)

        # Title label if provided
        if title:
            self.title_frame = tk.Frame(self.content, bg=self.inner_bg)
            self.title_frame.pack(fill="x", pady=(0, 10))

            # Decorative star
            self.title_star = tk.Canvas(
                self.title_frame, width=16, height=16,
                bg=self.inner_bg, highlightthickness=0
            )
            self.title_star.pack(side="left", padx=(0, 6))
            draw_star(self.title_star, 8, 8, 6, COLORS["gold_primary"])

            self.title_label = tk.Label(
                self.title_frame,
                text=title,
                font=FONTS["heading"],
                bg=self.inner_bg,
                fg=self.title_color,
            )
            self.title_label.pack(side="left")

            # Bottom gold line
            self.sep = tk.Frame(self.content, height=1, bg=COLORS["gold_pale"])
            self.sep.pack(fill="x", pady=(0, 8))

    def get_content_frame(self):
        """Return the inner content frame for adding widgets."""
        return self.content


# ============================================================
# Golden Button with Hover Effects
# ============================================================

class GoldButton(tk.Button):
    """Button with gold gradient background and hover glow effect."""

    def __init__(self, parent, text, command=None, variant="primary",
                 width=None, height=None, **kwargs):
        self.variant = variant
        self.hover_state = False

        # Color configuration per variant
        if variant == "primary":
            self.normal_bg = COLORS["gold_primary"]
            self.hover_bg = COLORS["gold_light"]
            self.press_bg = COLORS["gold_dark"]
            self.normal_fg = "white"
            self.font = FONTS["body_bold"]
        elif variant == "secondary":
            self.normal_bg = COLORS["bg_secondary"]
            self.hover_bg = COLORS["bg_dark"]
            self.press_bg = COLORS["gold_pale"]
            self.normal_fg = COLORS["text_primary"]
            self.font = FONTS["body"]
        elif variant == "accent":
            self.normal_bg = COLORS["element_anemo"]
            self.hover_bg = "#8DD4BC"
            self.press_bg = "#5AA88E"
            self.normal_fg = "white"
            self.font = FONTS["body_bold"]
        elif variant == "ghost":
            self.normal_bg = COLORS["bg_primary"]
            self.hover_bg = COLORS["bg_secondary"]
            self.press_bg = COLORS["bg_dark"]
            self.normal_fg = COLORS["text_muted"]
            self.font = FONTS["caption"]

        super().__init__(
            parent,
            text=text,
            font=self.font,
            bg=self.normal_bg,
            fg=self.normal_fg,
            activebackground=self.press_bg,
            activeforeground=self.normal_fg,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=command,
            width=width,
            height=height,
            padx=20 if variant == "primary" else 15,
            pady=6,
            **kwargs
        )

        # Bind hover events
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, event):
        self.hover_state = True
        self.config(bg=self.hover_bg)

    def _on_leave(self, event):
        self.hover_state = False
        self.config(bg=self.normal_bg)

    def _on_press(self, event):
        self.config(bg=self.press_bg)

    def _on_release(self, event):
        self.config(bg=self.hover_bg if self.hover_state else self.normal_bg)


# ============================================================
# Styled Entry with Unit Label
# ============================================================

class UnitEntry(tk.Frame):
    """
    Entry field with unit label on the right side.
    Provides consistent styling for parameter inputs.
    """

    def __init__(self, parent, label_text, unit_text="",
                 default_value="", width=12, tooltip=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)

        self.label_text = label_text
        self.unit_text = unit_text
        self.tooltip = tooltip

        # Label
        self.label = tk.Label(
            self,
            text=label_text,
            font=FONTS["body"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
            anchor="w",
        )
        self.label.pack(side="left", padx=(0, 8))

        # Entry frame (for border effect)
        self.entry_frame = tk.Frame(
            self,
            bg=COLORS["gold_pale"],
            padx=1,
            pady=1,
        )
        self.entry_frame.pack(side="left")

        # Entry widget
        vcmd = (self.register(self._validate_numeric), '%P')
        self.entry = tk.Entry(
            self.entry_frame,
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            width=width,
            highlightbackground=COLORS["gold_dark"],
            highlightthickness=1,
            insertbackground=COLORS["gold_primary"],
            validate="key",
            validatecommand=vcmd,
        )
        self.entry.pack(padx=2, pady=2)
        self.entry.insert(0, str(default_value))

        # Unit label
        if unit_text:
            self.unit_label = tk.Label(
                self,
                text=unit_text,
                font=FONTS["caption"],
                bg=COLORS["bg_primary"],
                fg=COLORS["text_muted"],
                anchor="w",
            )
            self.unit_label.pack(side="left", padx=(6, 0))

        # Tooltip binding
        if tooltip:
            self.label.bind("<Enter>", self._show_tooltip)
            self.label.bind("<Leave>", self._hide_tooltip)
            self._tooltip_window = None

    def _validate_numeric(self, value):
        """Allow numeric input including decimal point and negative sign."""
        if value == "" or value == "-" or value == "." or value == "-.":
            return True
        try:
            float(value)
            return True
        except ValueError:
            return False

    def get(self):
        """Get entry value as string."""
        return self.entry.get()

    def get_float(self):
        """Get entry value as float."""
        val = self.entry.get()
        if val == "" or val == "-" or val == "." or val == "-.":
            return 0.0
        try:
            return float(val)
        except ValueError:
            return 0.0

    def get_int(self):
        """Get entry value as int."""
        return int(self.get_float())

    def set(self, value):
        """Set entry value."""
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(value))

    def _show_tooltip(self, event):
        if self._tooltip_window:
            return
        x = event.x_root + 15
        y = event.y_root + 10
        self._tooltip_window = tk.Toplevel(self)
        self._tooltip_window.wm_overrideredirect(True)
        self._tooltip_window.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            self._tooltip_window,
            text=self.tooltip,
            font=FONTS["caption"],
            bg=COLORS["text_primary"],
            fg="white",
            padx=8,
            pady=4,
        )
        label.pack()

    def _hide_tooltip(self, event):
        if self._tooltip_window:
            self._tooltip_window.destroy()
            self._tooltip_window = None


# ============================================================
# Styled Combobox
# ============================================================

class StyledCombobox(tk.Frame):
    """Combobox with label and consistent styling."""

    def __init__(self, parent, label_text, values, default=None,
                 width=18, command=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)

        self.command = command

        # Label
        self.label = tk.Label(
            self,
            text=label_text,
            font=FONTS["body"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
            anchor="w",
        )
        self.label.pack(side="left", padx=(0, 8))

        # Combobox
        self.var = tk.StringVar()
        if default and default in values:
            self.var.set(default)
        elif values:
            self.var.set(values[0])

        self.combo = ttk.Combobox(
            self,
            textvariable=self.var,
            values=values,
            width=width,
            state="readonly",
            font=FONTS["body"],
        )
        self.combo.pack(side="left")

        # Bind selection event
        if command:
            self.combo.bind("<<ComboboxSelected>>", self._on_select)

    def _on_select(self, event):
        if self.command:
            self.command(self.var.get())

    def get(self):
        return self.var.get()

    def set(self, value):
        self.var.set(value)

    def set_values(self, values, default=None):
        self.combo["values"] = values
        if default and default in values:
            self.var.set(default)
        elif values:
            self.var.set(values[0])


# ============================================================
# Result Display Row
# ============================================================

class ResultRow(tk.Frame):
    """A row for displaying calculation results with label and value."""

    def __init__(self, parent, label_text, value_text="",
                 value_color=None, is_highlight=False, **kwargs):
        bg = COLORS["bg_primary"] if not is_highlight else COLORS["gold_pale"]
        super().__init__(parent, bg=bg, **kwargs)

        self.label = tk.Label(
            self,
            text=label_text,
            font=FONTS["body"],
            bg=bg,
            fg=COLORS["text_secondary"],
            anchor="w",
            width=28,
        )
        self.label.pack(side="left")

        self.value_label = tk.Label(
            self,
            text=value_text,
            font=FONTS["body_bold"] if is_highlight else FONTS["body"],
            bg=bg,
            fg=value_color or COLORS["text_primary"],
            anchor="e",
        )
        self.value_label.pack(side="right")

    def set_value(self, text, color=None):
        self.value_label.config(text=text)
        if color:
            self.value_label.config(fg=color)


# ============================================================
# Separator with Gold Accent
# ============================================================

class GoldSeparator(tk.Frame):
    """Horizontal separator with gold styling."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)

        self.line = tk.Frame(self, height=1, bg=COLORS["gold_pale"])
        self.line.pack(fill="x", pady=8)


# ============================================================
# Scrollable Frame
# ============================================================

class ScrollableFrame(tk.Frame):
    """Scrollable frame using Canvas + Scrollbar for content overflow."""

    def __init__(self, parent, **kwargs):
        bg = kwargs.pop('bg', COLORS["bg_primary"])
        super().__init__(parent, bg=bg, **kwargs)

        # Canvas for scrolling content
        self.canvas = tk.Canvas(
            self,
            bg=bg,
            highlightthickness=0,
        )
        self.scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview,
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Inner frame that holds actual content
        self.inner_frame = tk.Frame(self.canvas, bg=bg)
        self.inner_window = self.canvas.create_window(
            (0, 0),
            window=self.inner_frame,
            anchor="nw",
            tags="inner_frame",
        )

        # Update scroll region when inner frame resizes
        self.inner_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse wheel support
        self._bind_mousewheel(self.canvas)
        self._bind_mousewheel(self.inner_frame)

    def _on_frame_configure(self, event=None):
        """Reset the scroll region to encompass the inner frame."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Resize inner window to match canvas width."""
        self.canvas.itemconfig(self.inner_window, width=event.width)

    def _bind_mousewheel(self, widget):
        """Bind mouse wheel to scroll the canvas."""
        def _on_mousewheel(event):
            # macOS event.delta is typically ±1, on Windows/Linux ±120
            delta = event.delta
            if abs(delta) < 120:
                delta = delta * 120
            self.canvas.yview_scroll(int(-1 * (delta / 120)), "units")
            return "break"

        widget.bind("<MouseWheel>", _on_mousewheel)
        # Recursively bind to all child widgets
        for child in widget.winfo_children():
            self._bind_mousewheel(child)

    def get_frame(self):
        """Return the inner content frame for adding widgets."""
        return self.inner_frame

    def _force_update(self):
        """Force scroll region update."""
        self._on_frame_configure()
        self.update_idletasks()


# ============================================================
# Paimon Image Widget with Gradient Mask
# ============================================================

class PaimonWidget(tk.Canvas):
    """
    Widget displaying the Paimon image with gradient mask for seamless blending.
    Creates a soft fade-out effect on the right edge to blend with background.
    """

    def __init__(self, parent, image_path, target_height=120, **kwargs):
        self.target_height = target_height
        self.original_image = None
        self.photo_image = None

        super().__init__(
            parent,
            bg=COLORS["bg_primary"],
            highlightthickness=0,
            width=100,
            height=target_height,
        )

        # Try multiple possible paths
        found_path = self._find_image(image_path)
        if found_path:
            print(f"[Paimon] Loading image from: {found_path}")
            self.load_image(found_path)
        else:
            print(f"[Paimon] Image not found. Searched paths:")
            print(f"  1. {image_path}")
            if hasattr(parent, 'winfo_toplevel'):
                try:
                    exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
                    alt = os.path.join(exe_dir, "assets", "paimon.png")
                    print(f"  2. {alt}")
                except:
                    pass
            print(f"[Paimon] Please place paimon.png in the assets/ folder")
            self._show_placeholder()

    def _find_image(self, image_path):
        """Search for image in multiple locations."""
        if not image_path:
            return None

        # List of paths to try
        candidates = [image_path]

        # Try relative to script location
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            candidates.append(os.path.join(script_dir, "assets", "paimon.png"))
        except:
            pass

        # Try relative to working directory
        candidates.append(os.path.join("assets", "paimon.png"))

        # Try relative to executable
        try:
            exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
            candidates.append(os.path.join(exe_dir, "assets", "paimon.png"))
            candidates.append(os.path.join(exe_dir, "paimon.png"))
        except:
            pass

        # Try absolute path resolution
        candidates.append(os.path.abspath(os.path.join("assets", "paimon.png")))

        for p in candidates:
            p = os.path.normpath(p)
            if os.path.isfile(p):
                return p
        return None

    def _show_placeholder(self):
        """Show placeholder text when Paimon image is not available."""
        ph_width = 100
        self.config(width=ph_width, height=self.target_height)
        self.delete("all")
        # Draw a subtle border
        self.create_rectangle(
            2, 2, ph_width - 2, self.target_height - 2,
            outline=COLORS["gold_pale"], width=1, dash=(3, 3)
        )
        self.create_text(
            ph_width // 2, self.target_height // 2 - 10,
            text="[Paimon]",
            font=FONTS["caption_bold"],
            fill=COLORS["text_muted"],
        )
        self.create_text(
            ph_width // 2, self.target_height // 2 + 10,
            text="not found",
            font=FONTS["caption"],
            fill=COLORS["text_muted"],
        )

    def load_image(self, image_path):
        """Load and process the Paimon image with gradient mask."""
        try:
            # Open original image
            img = Image.open(image_path)

            # Convert to RGBA if needed
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            print(f"[Paimon] Image size: {img.size}, mode: {img.mode}")

            # Calculate target width maintaining aspect ratio
            aspect = img.width / img.height
            target_width = int(self.target_height * aspect)
            print(f"[Paimon] Resizing to: {target_width}x{self.target_height}")

            # Resize using high-quality resampling
            try:
                img = img.resize((target_width, self.target_height), Image.LANCZOS)
            except AttributeError:
                img = img.resize((target_width, self.target_height), Image.ANTIALIAS)

            # Create gradient mask for right edge fade
            mask = Image.new("L", (target_width, self.target_height), 255)
            pixels = mask.load()

            # Gradient fade on right 35% of image for smooth blend
            fade_start = int(target_width * 0.60)
            fade_end = target_width
            for x in range(fade_start, fade_end):
                progress = (x - fade_start) / max(1, fade_end - fade_start)
                alpha = int(255 * (1.0 - progress))
                for y in range(self.target_height):
                    pixels[x, y] = alpha

            # Apply gradient mask to alpha channel
            r, g, b, a = img.split()
            a = ImageChops.multiply(a, mask)
            img = Image.merge("RGBA", (r, g, b, a))

            # Store PIL image to prevent GC
            self.original_image = img

            # Create PhotoImage - MUST keep reference as instance variable
            self.photo_image = ImageTk.PhotoImage(img)
            print(f"[Paimon] PhotoImage created successfully")

            # Update canvas size and draw
            self.config(width=target_width, height=self.target_height)
            self.delete("all")
            item = self.create_image(
                target_width // 2, self.target_height // 2,
                image=self.photo_image,
                anchor="center",
            )
            print(f"[Paimon] Image drawn on canvas, item id: {item}")

        except Exception as e:
            print(f"[Paimon] ERROR loading image: {e}")
            import traceback
            traceback.print_exc()
            self._show_placeholder()
            self.create_text(
                60, self.target_height // 2,
                text="[Paimon]",
                font=FONTS["caption"],
                fill=COLORS["text_muted"],
            )


# ============================================================
# Direction Toggle Button (DL/UL Switch)
# ============================================================

class DirectionToggle(tk.Frame):
    """Toggle switch for Downlink/Uplink selection."""

    def __init__(self, parent, command=None, default="Downlink", **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)

        self.command = command
        self.current = default

        # Frame for toggle
        self.toggle_frame = tk.Frame(
            self,
            bg=COLORS["bg_dark"],
            padx=2,
            pady=2,
        )
        self.toggle_frame.pack()

        self.dl_btn = tk.Label(
            self.toggle_frame,
            text="Downlink",
            font=FONTS["body_bold"],
            bg=COLORS["gold_primary"] if default == "Downlink" else COLORS["bg_dark"],
            fg="white" if default == "Downlink" else COLORS["text_muted"],
            padx=15,
            pady=5,
            cursor="hand2",
        )
        self.dl_btn.pack(side="left")
        self.dl_btn.bind("<Button-1>", lambda e: self.set_direction("Downlink"))

        self.ul_btn = tk.Label(
            self.toggle_frame,
            text="Uplink",
            font=FONTS["body_bold"],
            bg=COLORS["gold_primary"] if default == "Uplink" else COLORS["bg_dark"],
            fg="white" if default == "Uplink" else COLORS["text_muted"],
            padx=15,
            pady=5,
            cursor="hand2",
        )
        self.ul_btn.pack(side="left")
        self.ul_btn.bind("<Button-1>", lambda e: self.set_direction("Uplink"))

    def set_direction(self, direction):
        if direction == self.current:
            return
        self.current = direction

        if direction == "Downlink":
            self.dl_btn.config(bg=COLORS["gold_primary"], fg="white")
            self.ul_btn.config(bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        else:
            self.dl_btn.config(bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
            self.ul_btn.config(bg=COLORS["gold_primary"], fg="white")

        if self.command:
            self.command(direction)

    def get(self):
        return self.current
