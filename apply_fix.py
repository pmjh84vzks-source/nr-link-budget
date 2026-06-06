#!/usr/bin/env python3
"""
macOS tkinter 8.5 兼容性修复脚本
解决 tk.Frame bg 被 Aqua 主题忽略、ScrollableFrame 初始宽度为 0 导致内容被挤压的问题
"""

import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# 1. 修复 styles.py
# ============================================================
styles_path = os.path.join(BASE, "styles.py")
with open(styles_path, "r", encoding="utf-8") as f:
    styles_src = f.read()

# 在 import math 后添加 sys 和 tk
styles_src = styles_src.replace(
    'import math\n\n# ============================================================',
    'import math\nimport sys\nimport tkinter as tk\n\n# ============================================================\n# Platform-compatible Frame\n# ============================================================\n\nif sys.platform == "darwin":\n    class _MacFrame(tk.Label):\n        def __init__(self, master=None, **kwargs):\n            kwargs.setdefault("text", "")\n            kwargs.setdefault("padx", 0)\n            kwargs.setdefault("pady", 0)\n            super().__init__(master, **kwargs)\n    Frame = _MacFrame\n    _FONT_FAMILY = "Arial"\nelse:\n    Frame = tk.Frame\n    _FONT_FAMILY = "Microsoft YaHei UI"\n\n# ============================================================'
)

# 替换字体
styles_src = styles_src.replace('"Microsoft YaHei UI"', '_FONT_FAMILY')
styles_src = styles_src.replace(
    'FONT_FALLBACK = ("Microsoft YaHei UI", "SimHei", "PingFang SC", "Noto Sans CJK SC", "sans-serif")',
    '''if sys.platform == "darwin":\n    FONT_FALLBACK = ("Arial", "Helvetica", "PingFang SC", "Noto Sans CJK SC", "sans-serif")\nelse:\n    FONT_FALLBACK = ("Microsoft YaHei UI", "SimHei", "PingFang SC", "Noto Sans CJK SC", "sans-serif")'''
)

with open(styles_path, "w", encoding="utf-8") as f:
    f.write(styles_src)
print("[OK] styles.py patched")

# ============================================================
# 2. 修复 components.py
# ============================================================
comp_path = os.path.join(BASE, "components.py")
with open(comp_path, "r", encoding="utf-8") as f:
    comp_src = f.read()

# 导入 Frame
comp_src = comp_src.replace(
    'from styles import COLORS, FONTS, draw_star',
    'from styles import COLORS, FONTS, draw_star, Frame as _Frame'
)

# GlassCard 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class GlassCard(tk.Frame):', 'class GlassCard(_Frame):')
# GlassCard 内部 content 也用 _Frame
comp_src = comp_src.replace(
    'self.content = tk.Frame(self, bg=self.inner_bg, padx=padding, pady=padding)',
    'self.content = _Frame(self, bg=self.inner_bg, padx=padding, pady=padding)'
)

# GoldButton 已经是 tk.Button，不用改

# UnitEntry 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class UnitEntry(tk.Frame):', 'class UnitEntry(_Frame):')
# UnitEntry 内部 label 和 entry_frame 的父 self 已经是 _Frame，但 entry_frame 本身需要 _Frame
comp_src = comp_src.replace(
    'self.entry_frame = tk.Frame(\n            self,\n            bg=COLORS["gold_pale"],\n            padx=1,\n            pady=1,\n        )',
    'self.entry_frame = _Frame(\n            self,\n            bg=COLORS["gold_pale"],\n            padx=1,\n            pady=1,\n        )'
)

# StyledCombobox 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class StyledCombobox(tk.Frame):', 'class StyledCombobox(_Frame):')

# ResultRow 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class ResultRow(tk.Frame):', 'class ResultRow(_Frame):')

# GoldSeparator 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class GoldSeparator(tk.Frame):', 'class GoldSeparator(_Frame):')

# ScrollableFrame 修复：保留 tk.Frame 作为外层（内部有 Canvas 覆盖），但 scrollable_frame 用 _Frame
comp_src = comp_src.replace(
    'class ScrollableFrame(tk.Frame):',
    'class ScrollableFrame(tk.Frame):  # outer stays tk.Frame; canvas covers it'
)
comp_src = comp_src.replace(
    'self.scrollable_frame = tk.Frame(\n            self.canvas,\n            bg=COLORS["bg_primary"],\n        )',
    'self.scrollable_frame = _Frame(\n            self.canvas,\n            bg=COLORS["bg_primary"],\n        )'
)

# 修复 ScrollableFrame 的 create_window：增加初始 width，防止 0 宽度挤压内容
old_create_window = '''self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw",
        )'''
new_create_window = '''self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw",
            width=300,  # prevent 0-width squeeze on macOS old tkinter
        )'''
comp_src = comp_src.replace(old_create_window, new_create_window)

# 修复 ScrollableFrame 的 scrollregion 更新时机：使用 after_idle
old_configure = '''self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )'''
new_configure = '''self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.after_idle(self._update_scrollregion)
        )'''
comp_src = comp_src.replace(old_configure, new_configure)

# 添加 _update_scrollregion 和 _force_update 方法
old_on_canvas_configure = '''    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)'''
new_on_canvas_configure = '''    def _update_scrollregion(self):
        """Safely update scrollregion after layout settles."""
        try:
            bbox = self.canvas.bbox("all")
            if bbox:
                self.canvas.configure(scrollregion=bbox)
        except Exception:
            pass

    def _force_update(self):
        """Force canvas window width and scrollregion update."""
        try:
            w = self.canvas.winfo_width()
            if w > 1:
                self.canvas.itemconfig(self.canvas_window, width=w)
            self._update_scrollregion()
            self.update_idletasks()
        except Exception:
            pass

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        self.after_idle(self._update_scrollregion)'''
comp_src = comp_src.replace(old_on_canvas_configure, new_on_canvas_configure)

# DirectionToggle 继承 tk.Frame -> _Frame
comp_src = comp_src.replace('class DirectionToggle(tk.Frame):', 'class DirectionToggle(_Frame):')
# DirectionToggle 内部 toggle_frame 也改
comp_src = comp_src.replace(
    'self.toggle_frame = tk.Frame(\n            self,\n            bg=COLORS["bg_dark"],\n            padx=2,\n            pady=2,\n        )',
    'self.toggle_frame = _Frame(\n            self,\n            bg=COLORS["bg_dark"],\n            padx=2,\n            pady=2,\n        )'
)

with open(comp_path, "w", encoding="utf-8") as f:
    f.write(comp_src)
print("[OK] components.py patched")

# ============================================================
# 3. 修复 plot_canvas.py
# ============================================================
plot_path = os.path.join(BASE, "plot_canvas.py")
with open(plot_path, "r", encoding="utf-8") as f:
    plot_src = f.read()

plot_src = plot_src.replace(
    'from styles import COLORS, FONTS',
    'from styles import COLORS, FONTS, Frame as _Frame'
)
plot_src = plot_src.replace('class PlotCanvas(tk.Frame):', 'class PlotCanvas(_Frame):')
# toolbar_frame 也改
plot_src = plot_src.replace(
    'self.toolbar_frame = tk.Frame(self, bg=COLORS["bg_primary"])',
    'self.toolbar_frame = _Frame(self, bg=COLORS["bg_primary"])'
)

with open(plot_path, "w", encoding="utf-8") as f:
    f.write(plot_src)
print("[OK] plot_canvas.py patched")

# ============================================================
# 4. 修复 nr_link_budget.py
# ============================================================
main_path = os.path.join(BASE, "nr_link_budget.py")
with open(main_path, "r", encoding="utf-8") as f:
    main_src = f.read()

# 导入 Frame
main_src = main_src.replace(
    'from styles import COLORS, FONTS, apply_styles, apply_window_style',
    'from styles import COLORS, FONTS, apply_styles, apply_window_style, Frame as _Frame'
)

# result_scroll 改为实例变量
main_src = main_src.replace(
    '''        # Scrollable results area
        result_scroll = ScrollableFrame(self.result_frame)
        result_scroll.pack(fill="both", expand=True)
        self.result_content = result_scroll.get_frame()''',
    '''        # Scrollable results area
        self.result_scroll = ScrollableFrame(self.result_frame)
        self.result_scroll.pack(fill="both", expand=True)
        self.result_content = self.result_scroll.get_frame()'''
)

# 在 __init__ 末尾添加延迟刷新
old_init_end = '''        # Initialize with defaults
        self._set_default_values()'''
new_init_end = '''        # Initialize with defaults
        self._set_default_values()

        # Force layout refresh after window shows (macOS old tkinter fix)
        self.root.after(200, self._force_layout_update)'''
main_src = main_src.replace(old_init_end, new_init_end)

# 添加 _force_layout_update 方法
old_clear_results = '''    def _clear_results(self):'''
new_clear_results = '''    def _force_layout_update(self):
        """Force all scrollable frames to update their layout."""
        try:
            self.param_scroll._force_update()
            if hasattr(self, 'result_scroll'):
                self.result_scroll._force_update()
            self.main_frame.update_idletasks()
        except Exception as e:
            print(f"[LayoutUpdate] {e}")

    def _clear_results(self):'''
main_src = main_src.replace(old_clear_results, new_clear_results)

# 关键 Frame 替换（只替换有 bg 参数、用户可见的容器）
replacements = [
    ('self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])', 'self.main_frame = _Frame(self.root, bg=COLORS["bg_primary"])'),
    ('footer = tk.Frame(self.root, bg=COLORS["bg_primary"], height=28)', 'footer = _Frame(self.root, bg=COLORS["bg_primary"], height=28)'),
    ('self.result_frame = tk.Frame(\n            self.main_frame,\n            bg=COLORS["bg_secondary"],\n            padx=10,\n            pady=10,\n        )', 'self.result_frame = _Frame(\n            self.main_frame,\n            bg=COLORS["bg_secondary"],\n            padx=10,\n            pady=10,\n        )'),
    ('self.plot_frame = tk.Frame(\n            self.main_frame,\n            bg=COLORS["bg_primary"],\n        )', 'self.plot_frame = _Frame(\n            self.main_frame,\n            bg=COLORS["bg_primary"],\n        )'),
]

for old, new in replacements:
    main_src = main_src.replace(old, new)

with open(main_path, "w", encoding="utf-8") as f:
    f.write(main_src)
print("[OK] nr_link_budget.py patched")

print("\nAll patches applied. Please run the app again.")
