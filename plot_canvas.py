"""
plot_canvas.py - Embedded Matplotlib Plot Canvas for Tkinter
Provides Genshin-styled plotting with customizable parameter annotations.
"""

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.ticker import AutoMinorLocator
import matplotlib.patches as mpatches
import numpy as np

from styles import COLORS, FONTS
from utils import format_rate, format_distance


# ============================================================
# Genshin-styled Matplotlib Figure
# ============================================================

class PlotCanvas(tk.Frame):
    """
    Embedded matplotlib plot with Genshin Impact styling.
    Supports throughput vs distance plots with annotation options.
    """

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)

        # Create matplotlib figure with custom styling
        self.fig = Figure(
            figsize=(8, 6),
            dpi=100,
            facecolor=COLORS["bg_primary"],
            edgecolor=COLORS["gold_pale"],
        )

        # Apply Genshin style to matplotlib
        self._apply_mpl_style()

        self.ax = self.fig.add_subplot(111)
        self._style_axes()

        # Embed in Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()

        # Toolbar frame
        self.toolbar_frame = tk.Frame(self, bg=COLORS["bg_primary"])
        self.toolbar_frame.pack(fill="x", side="bottom")

        # Navigation toolbar
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.toolbar_frame)
        self.toolbar.configure(bg=COLORS["bg_primary"])
        self.toolbar.update()

        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Auto-resize figure when canvas changes size
        self.canvas.get_tk_widget().bind("<Configure>", self._on_resize)

        # Annotation options
        self.show_params = {
            "band": tk.BooleanVar(value=True),
            "bandwidth": tk.BooleanVar(value=True),
            "frequency": tk.BooleanVar(value=False),
            "channel_model": tk.BooleanVar(value=True),
            "tx_power": tk.BooleanVar(value=False),
            "mimo": tk.BooleanVar(value=True),
            "direction": tk.BooleanVar(value=True),
        }

        # Current plot data
        self.current_data = None
        self.current_params = None

    def _apply_mpl_style(self):
        """Apply Genshin color scheme to matplotlib."""
        mpl_colors = {
            'axes.facecolor': COLORS["bg_primary"],
            'axes.edgecolor': COLORS["gold_pale"],
            'axes.labelcolor': COLORS["text_primary"],
            'text.color': COLORS["text_primary"],
            'xtick.color': COLORS["text_secondary"],
            'ytick.color': COLORS["text_secondary"],
            'grid.color': COLORS["gold_pale"],
            'grid.alpha': 0.3,
            'figure.facecolor': COLORS["bg_primary"],
            'axes.titlesize': 12,
            'axes.labelsize': 10,
            'xtick.labelsize': 9,
            'ytick.labelsize': 9,
            'legend.fontsize': 9,
        }
        for key, val in mpl_colors.items():
            matplotlib.rcParams[key] = val

    def _style_axes(self):
        """Style the axes with Genshin colors."""
        self.ax.set_facecolor(COLORS["bg_primary"])
        self.ax.tick_params(colors=COLORS["text_secondary"])
        self.ax.xaxis.label.set_color(COLORS["text_primary"])
        self.ax.yaxis.label.set_color(COLORS["text_primary"])
        self.ax.title.set_color(COLORS["text_primary"])
        self.ax.title.set_fontweight('bold')

        # Grid
        self.ax.grid(True, alpha=0.3, color=COLORS["gold_pale"], linestyle='--')
        self.ax.set_axisbelow(True)

        # Spine colors
        for spine in self.ax.spines.values():
            spine.set_color(COLORS["gold_pale"])
            spine.set_linewidth(1.2)

    def _on_resize(self, event):
        """Auto-resize matplotlib figure when Tkinter canvas changes size."""
        try:
            width = event.width
            height = event.height
            if width > 100 and height > 100:
                # Convert pixels to inches at 100 dpi
                self.fig.set_size_inches(width / 100, height / 100, forward=False)
                self.fig.tight_layout()
                self.canvas.draw_idle()
        except Exception:
            pass

    def clear(self):
        """Clear the plot."""
        self.ax.clear()
        self._style_axes()
        self.canvas.draw()
        self.current_data = None
        self.current_params = None

    def plot_throughput_vs_distance(self, distances, throughputs,
                                     params=None, title=None,
                                     highlight_point=None):
        """
        Plot throughput vs distance curve.

        distances: list of distances in meters
        throughputs: list of throughputs in Mbps
        params: dict of simulation parameters for annotation
        title: plot title
        highlight_point: (distance, throughput) tuple to highlight
        """
        self.current_data = (distances, throughputs)
        self.current_params = params

        self.ax.clear()
        self._style_axes()

        # Convert distances to km if large
        max_dist = max(distances) if distances else 0
        if max_dist >= 1000:
            dist_values = [d / 1000.0 for d in distances]
            x_label = "Distance (km)"
        else:
            dist_values = distances
            x_label = "Distance (m)"

        # Plot main curve
        self.ax.plot(
            dist_values, throughputs,
            color=COLORS["gold_primary"],
            linewidth=2.5,
            marker='o',
            markersize=4,
            markerfacecolor=COLORS["gold_light"],
            markeredgecolor=COLORS["gold_dark"],
            markeredgewidth=0.8,
            label="Throughput",
            zorder=3,
        )

        # Fill area under curve with gradient-like effect
        self.ax.fill_between(
            dist_values, throughputs,
            alpha=0.1,
            color=COLORS["gold_primary"],
            zorder=1,
        )

        # Highlight specific point if provided
        if highlight_point:
            hd, ht = highlight_point
            if max_dist >= 1000:
                hd = hd / 1000.0
            self.ax.plot(hd, ht, 'o',
                        color=COLORS["element_pyro"],
                        markersize=12,
                        markeredgecolor="white",
                        markeredgewidth=2,
                        zorder=5,
                        label=f"Selected: {ht:.1f} Mbps @ {hd:.2f} km" if max_dist >= 1000 else f"Selected: {ht:.1f} Mbps @ {hd:.0f} m")

        # Add annotation with key parameters
        if params:
            self._add_param_annotation(params)

        # Labels and title
        self.ax.set_xlabel(x_label, fontweight='bold')
        self.ax.set_ylabel("Throughput (Mbps)", fontweight='bold')

        if title:
            self.ax.set_title(title, fontweight='bold', pad=15)
        else:
            self.ax.set_title("5G NR Throughput vs Distance", fontweight='bold', pad=15)

        # Legend
        self.ax.legend(
            loc='upper right',
            framealpha=0.9,
            facecolor=COLORS["bg_primary"],
            edgecolor=COLORS["gold_pale"],
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def plot_distance_vs_rate(self, rates, distances,
                               params=None, title=None):
        """
        Plot distance vs target rate curve (reverse calculation).

        rates: list of target rates in Mbps
        distances: list of calculated distances in meters
        """
        self.current_data = (rates, distances)
        self.current_params = params

        self.ax.clear()
        self._style_axes()

        # Convert distances to km if large
        max_dist = max(distances) if distances else 0
        if max_dist >= 1000:
            dist_values = [d / 1000.0 for d in distances]
            y_label = "Coverage Distance (km)"
        else:
            dist_values = distances
            y_label = "Coverage Distance (m)"

        # Plot
        self.ax.plot(
            rates, dist_values,
            color=COLORS["element_anemo"],
            linewidth=2.5,
            marker='s',
            markersize=5,
            markerfacecolor=COLORS["element_hydro"],
            markeredgecolor=COLORS["element_anemo"],
            markeredgewidth=1,
            label="Coverage Distance",
            zorder=3,
        )

        self.ax.fill_between(
            rates, dist_values,
            alpha=0.1,
            color=COLORS["element_anemo"],
            zorder=1,
        )

        # Add annotation
        if params:
            self._add_param_annotation(params)

        self.ax.set_xlabel("Target Rate (Mbps)", fontweight='bold')
        self.ax.set_ylabel(y_label, fontweight='bold')

        if title:
            self.ax.set_title(title, fontweight='bold', pad=15)
        else:
            self.ax.set_title("Coverage Distance vs Target Rate", fontweight='bold', pad=15)

        self.ax.legend(
            loc='upper right',
            framealpha=0.9,
            facecolor=COLORS["bg_primary"],
            edgecolor=COLORS["gold_pale"],
        )

        self.fig.tight_layout()
        self.canvas.draw()

    def _add_param_annotation(self, params):
        """Add parameter text annotation to the plot."""
        lines = []

        if self.show_params["direction"].get():
            direction = params.get("direction", "DL")
            lines.append(f"Direction: {direction}")

        if self.show_params["band"].get():
            band = params.get("band", "n78")
            lines.append(f"Band: {band}")

        if self.show_params["bandwidth"].get():
            bw = params.get("bandwidth", 100)
            lines.append(f"Bandwidth: {bw} MHz")

        if self.show_params["frequency"].get():
            fc = params.get("frequency_ghz", 3.5)
            lines.append(f"Frequency: {fc:.2f} GHz")

        if self.show_params["channel_model"].get():
            ch = params.get("channel_model", "UMa")
            lines.append(f"Model: {ch}")

        if self.show_params["tx_power"].get():
            pwr = params.get("tx_power", 46)
            lines.append(f"Tx Power: {pwr} dBm")

        if self.show_params["mimo"].get():
            streams = params.get("mimo_streams", 4)
            lines.append(f"MIMO: {streams}x{streams}")

        if lines:
            text = "\n".join(lines)
            # Place in upper left, semi-transparent background
            bbox_props = dict(
                boxstyle="round,pad=0.5",
                facecolor=COLORS["bg_primary"],
                edgecolor=COLORS["gold_pale"],
                alpha=0.9,
            )
            self.ax.text(
                0.02, 0.98, text,
                transform=self.ax.transAxes,
                fontsize=8,
                verticalalignment='top',
                horizontalalignment='left',
                bbox=bbox_props,
                color=COLORS["text_secondary"],
                family='sans-serif',
            )

    def add_annotation_controls(self, parent):
        """Add checkboxes for controlling annotation display."""
        frame = tk.LabelFrame(
            parent,
            text="Show Parameters",
            font=FONTS["caption_bold"],
            bg=COLORS["bg_primary"],
            fg=COLORS["gold_dark"],
            padx=5,
            pady=5,
        )

        for key, var in self.show_params.items():
            cb = tk.Checkbutton(
                frame,
                text=key.replace("_", " ").title(),
                variable=var,
                font=FONTS["caption"],
                bg=COLORS["bg_primary"],
                fg=COLORS["text_secondary"],
                selectcolor=COLORS["gold_pale"],
                activebackground=COLORS["bg_primary"],
                command=self._refresh_annotation,
            )
            cb.pack(anchor="w")

        return frame

    def _refresh_annotation(self):
        """Refresh plot with current annotation settings."""
        if self.current_data and self.current_params:
            distances, throughputs = self.current_data
            self.plot_throughput_vs_distance(
                distances, throughputs,
                params=self.current_params,
            )

    def save_figure(self, filepath):
        """Save current figure to file."""
        try:
            self.fig.savefig(
                filepath,
                dpi=150,
                bbox_inches='tight',
                facecolor=COLORS["bg_primary"],
            )
            return True
        except Exception as e:
            print(f"Save error: {e}")
            return False
