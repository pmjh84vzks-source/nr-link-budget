"""
nr_link_budget.py - 5G NR Link Budget Calculator
Main application with Genshin Impact inspired UI.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os
import webbrowser

from PIL import Image, ImageTk, ImageEnhance

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    NR_BANDS, TDD_SLOT_CONFIGS, CHANNEL_MODELS,
    DEFAULT_PARAMS, PAIMON_IMAGE_PATH, ASSETS_DIR
)
from styles import COLORS, FONTS, apply_styles, apply_window_style
from components import (
    GlassCard, GoldButton, UnitEntry, StyledCombobox,
    ResultRow, GoldSeparator, ScrollableFrame, PaimonWidget,
    DirectionToggle
)
from plot_canvas import PlotCanvas
from link_budget_calc import calculate_link_budget, get_pathloss
from utils import (
    parse_batch_input, validate_batch_size,
    format_number, format_rate, format_distance,
    safe_float, safe_int, export_results_to_csv,
    get_valid_tdd_configs
)


# ============================================================
# Main Application Class
# ============================================================

class NRLinkBudgetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("5G NR Link Budget Calculator - 旅行者の通信工具")

        # Apply window styling
        apply_window_style(self.root)

        # Initialize ttk styles
        self.style = ttk.Style()
        apply_styles(self.style)

        # State tracking to prevent recursive callbacks
        self._updating_ui = False
        self._calculation_mode = "distance_to_rate"  # or "rate_to_distance"

        # Build UI
        self._create_menu()
        self._create_main_layout()
        self._create_parameter_panel()
        self._create_result_panel()
        self._create_plot_panel()

        # Initialize with defaults
        self._set_default_values()

        # Force layout refresh after window shows (macOS old tkinter fix)
        self.root.after(200, self._force_layout_update)

    # ============================================================
    # Menu Bar
    # ============================================================

    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export Results to CSV...", command=self._export_csv)
        file_menu.add_command(label="Save Plot...", command=self._save_plot)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Reset to Defaults", command=self._set_default_values)
        tools_menu.add_command(label="Clear Results", command=self._clear_results)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Algorithm Guide (算法说明书)", command=self._show_algorithm_guide)
        help_menu.add_command(label="Path Loss Formula Help", command=self._show_formula_help)
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self._show_about)

    # ============================================================
    # Main Layout
    # ============================================================

    def _create_main_layout(self):
        """Create the main three-panel layout with footer - resizable."""
        # Main container fills entire window and expands with it
        self.main_frame = tk.Frame(self.root, bg=COLORS["bg_primary"])
        self.main_frame.pack(fill="both", expand=True, padx=8, pady=(8, 4))

        # Configure grid weights - all columns scale with window
        # weight ratio 2:1:3 (param:result:plot)
        self.main_frame.columnconfigure(0, weight=2, minsize=320)  # Parameters
        self.main_frame.columnconfigure(1, weight=1, minsize=220)  # Results
        self.main_frame.columnconfigure(2, weight=3, minsize=350)  # Plot
        self.main_frame.rowconfigure(0, weight=1)

        # Footer - "来自提瓦特大陆的派蒙学者"
        footer = tk.Frame(self.root, bg=COLORS["bg_primary"], height=28)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        # Decorative stars on sides
        footer_left = tk.Canvas(footer, width=60, height=24, bg=COLORS["bg_primary"], highlightthickness=0)
        footer_left.pack(side="left", padx=(20, 0))
        from styles import draw_star
        draw_star(footer_left, 12, 12, 5, COLORS["gold_pale"])
        draw_star(footer_left, 32, 12, 3, COLORS["gold_pale"])
        draw_star(footer_left, 48, 12, 2, COLORS["gold_pale"])

        footer_right = tk.Canvas(footer, width=60, height=24, bg=COLORS["bg_primary"], highlightthickness=0)
        footer_right.pack(side="right", padx=(0, 20))
        draw_star(footer_right, 12, 12, 2, COLORS["gold_pale"])
        draw_star(footer_right, 28, 12, 3, COLORS["gold_pale"])
        draw_star(footer_right, 48, 12, 5, COLORS["gold_pale"])

        # Center text
        tk.Label(
            footer,
            text="\u6765\u81ea\u63d0\u74e6\u7279\u5927\u9646\u7684\u6d3e\u8499\u5b66\u8005",  # 来自提瓦特大陆的派蒙学者
            font=("Microsoft YaHei UI", 10, "bold"),
            bg=COLORS["bg_primary"],
            fg=COLORS["gold_dark"],
        ).pack(expand=True)

    # ============================================================
    # Parameter Panel (Left)
    # ============================================================

    def _create_parameter_panel(self):
        """Create the left parameter input panel."""
        # Scrollable container for parameters
        self.param_scroll = ScrollableFrame(self.main_frame)
        self.param_scroll.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        p = self.param_scroll.get_frame()

        # === Header with Paimon ===
        header_frame = tk.Frame(p, bg=COLORS["bg_primary"])
        header_frame.pack(fill="x", pady=(0, 10))

        # Paimon image widget
        self.paimon_widget = PaimonWidget(
            header_frame, PAIMON_IMAGE_PATH, target_height=100
        )
        self.paimon_widget.pack(side="left", padx=(0, 10))

        # Title next to Paimon
        title_frame = tk.Frame(header_frame, bg=COLORS["bg_primary"])
        title_frame.pack(side="left", fill="y")

        tk.Label(
            title_frame,
            text="5G NR Link Budget",
            font=FONTS["title"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="旅行者の通信规划工具",
            font=FONTS["caption"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w")

        # === Direction Toggle ===
        dir_frame = tk.Frame(p, bg=COLORS["bg_primary"])
        dir_frame.pack(fill="x", pady=(0, 12))

        tk.Label(
            dir_frame,
            text="Direction:",
            font=FONTS["body_bold"],
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 10))

        self.direction_toggle = DirectionToggle(
            dir_frame,
            command=self._on_direction_change,
            default="Downlink",
        )
        self.direction_toggle.pack(side="left")

        GoldSeparator(p)

        # === System Configuration Card ===
        sys_card = GlassCard(p, title="System Configuration")
        sys_card.pack(fill="x", pady=(0, 10))
        sc = sys_card.get_content_frame()

        # Band selection
        self.band_var = tk.StringVar(value="n78")
        tk.Label(
            sc, text="NR Band:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
        ).pack(anchor="w")

        band_frame = tk.Frame(sc, bg=COLORS["glass_light"])
        band_frame.pack(fill="x", pady=(2, 8))

        self.band_combo = ttk.Combobox(
            band_frame,
            textvariable=self.band_var,
            values=list(NR_BANDS.keys()),
            width=15,
            state="readonly",
            font=FONTS["body"],
        )
        self.band_combo.pack(side="left")
        self.band_combo.bind("<<ComboboxSelected>>", self._on_band_change)

        self.band_info_label = tk.Label(
            band_frame,
            text="TDD | 3.5 GHz",
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_muted"],
        )
        self.band_info_label.pack(side="left", padx=(10, 0))

        # Bandwidth
        bw_frame = tk.Frame(sc, bg=COLORS["glass_light"])
        bw_frame.pack(fill="x", pady=2)

        self.bw_var = tk.StringVar(value="100")
        tk.Label(
            bw_frame, text="Bandwidth:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=12, anchor="w",
        ).pack(side="left")
        ttk.Combobox(
            bw_frame,
            textvariable=self.bw_var,
            values=["5", "10", "15", "20", "25", "30", "40", "50", "60", "70", "80", "90", "100"],
            width=10,
            state="readonly",
            font=FONTS["body"],
        ).pack(side="left")
        tk.Label(
            bw_frame, text="MHz", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(side="left", padx=(4, 0))

        # SCS
        scs_frame = tk.Frame(sc, bg=COLORS["glass_light"])
        scs_frame.pack(fill="x", pady=2)

        self.scs_var = tk.StringVar(value="30kHz")
        tk.Label(
            scs_frame, text="SCS:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=12, anchor="w",
        ).pack(side="left")
        ttk.Combobox(
            scs_frame,
            textvariable=self.scs_var,
            values=["15kHz", "30kHz", "60kHz"],
            width=10,
            state="readonly",
            font=FONTS["body"],
        ).pack(side="left")

        # TDD Configuration
        self.tdd_frame = tk.Frame(sc, bg=COLORS["glass_light"])
        self.tdd_frame.pack(fill="x", pady=2)

        self.tdd_var = tk.StringVar(value="DDDSU (4:1)")
        self.tdd_label = tk.Label(
            self.tdd_frame, text="TDD Config:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=12, anchor="w",
        )
        self.tdd_label.pack(side="left")
        self.tdd_combo = ttk.Combobox(
            self.tdd_frame,
            textvariable=self.tdd_var,
            values=list(TDD_SLOT_CONFIGS.keys()),
            width=18,
            state="readonly",
            font=FONTS["body"],
        )
        self.tdd_combo.pack(side="left")

        GoldSeparator(p)

        # === Channel Model Card ===
        ch_card = GlassCard(p, title="Channel Model (3GPP 38.901)")
        ch_card.pack(fill="x", pady=(0, 10))
        cc = ch_card.get_content_frame()

        self.ch_model_var = tk.StringVar(value="UMa (Urban Macro)")
        tk.Label(
            cc, text="Scenario:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
        ).pack(anchor="w")
        ttk.Combobox(
            cc,
            textvariable=self.ch_model_var,
            values=list(CHANNEL_MODELS.keys()),
            width=28,
            state="readonly",
            font=FONTS["body"],
        ).pack(fill="x", pady=(2, 8))
        self.ch_model_var.trace_add("write", self._on_channel_model_change)

        # Heights
        h_frame = tk.Frame(cc, bg=COLORS["glass_light"])
        h_frame.pack(fill="x", pady=2)

        self.h_bs_entry = UnitEntry(
            h_frame, "BS Height:", "m",
            default_value="25", width=8,
        )
        self.h_bs_entry.pack(side="left", padx=(0, 10))

        self.h_ue_entry = UnitEntry(
            h_frame, "UE Height:", "m",
            default_value="1.5", width=8,
        )
        self.h_ue_entry.pack(side="left")

        # Custom formula checkbox and entry
        self.use_custom_pl = tk.BooleanVar(value=False)
        tk.Checkbutton(
            cc,
            text="Use Custom Path Loss Formula",
            variable=self.use_custom_pl,
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_secondary"],
            selectcolor=COLORS["gold_pale"],
            command=self._toggle_custom_formula,
        ).pack(anchor="w", pady=(8, 2))

        self.custom_formula_frame = tk.Frame(cc, bg=COLORS["glass_light"])
        self.custom_formula_frame.pack(fill="x")

        tk.Label(
            self.custom_formula_frame,
            text="Formula:", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(anchor="w")

        # Show default formula
        from config import DEFAULT_PL_FORMULAS
        default_formula = DEFAULT_PL_FORMULAS["UMa"]["formula"]
        self.custom_formula_text = tk.Text(
            self.custom_formula_frame,
            font=FONTS["mono_small"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            height=2,
            wrap=tk.WORD,
            state="disabled",
        )
        self.custom_formula_text.pack(fill="x", pady=2)

        # Formula help button
        GoldButton(
            self.custom_formula_frame,
            "Formula Syntax Help",
            variant="ghost",
            command=self._show_formula_help,
        ).pack(anchor="e")

        # Store current formula string
        self.current_formula_str = default_formula

        GoldSeparator(p)

        # === Guide Card ( hyperlink to Huawei 3MS ) ===
        guide_card = GlassCard(p, title="Principle & Config Guide")
        guide_card.pack(fill="x", pady=(0, 10))
        gc = guide_card.get_content_frame()

        guide_text = (
            "For the detailed principle, formulas, and configuration "
            "guidelines of this link budget tool, please visit:"
        )
        tk.Label(
            gc, text=guide_text, font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_secondary"],
            wraplength=350, justify="left",
        ).pack(anchor="w", pady=(0, 6))

        # Hyperlink-style label
        link_label = tk.Label(
            gc,
            text="https://3ms.huawei.com/km/blogs/details/21571211",
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["element_hydro"],
            cursor="hand2",
        )
        link_label.pack(anchor="w")
        link_label.bind("<Button-1>", lambda e: webbrowser.open("https://3ms.huawei.com/km/blogs/details/21571211"))
        link_label.bind("<Enter>", lambda e: link_label.config(fg=COLORS["element_anemo"], font=FONTS["caption_bold"]))
        link_label.bind("<Leave>", lambda e: link_label.config(fg=COLORS["element_hydro"], font=FONTS["caption"]))

        # === RF Parameters Card ===
        rf_card = GlassCard(p, title="RF Parameters")
        rf_card.pack(fill="x", pady=(0, 10))
        rc = rf_card.get_content_frame()

        # Tx Power
        self.tx_power_entry = UnitEntry(
            rc, "Tx Power:", "dBm",
            default_value="46", width=10,
        )
        self.tx_power_entry.pack(fill="x", pady=2)

        # Tx Antenna Gain
        self.tx_ant_gain_entry = UnitEntry(
            rc, "Tx Ant Gain:", "dBi",
            default_value="18", width=10,
        )
        self.tx_ant_gain_entry.pack(fill="x", pady=2)

        # Rx Antenna Gain
        self.rx_ant_gain_entry = UnitEntry(
            rc, "Rx Ant Gain:", "dBi",
            default_value="0", width=10,
        )
        self.rx_ant_gain_entry.pack(fill="x", pady=2)

        # Cable Loss
        self.cable_loss_entry = UnitEntry(
            rc, "Cable Loss:", "dB",
            default_value="3", width=10,
        )
        self.cable_loss_entry.pack(fill="x", pady=2)

        GoldSeparator(p)

        # === Losses and Margins Card ===
        loss_card = GlassCard(p, title="Losses & Margins")
        loss_card.pack(fill="x", pady=(0, 10))
        lc = loss_card.get_content_frame()

        self.body_loss_entry = UnitEntry(
            lc, "Body Loss:", "dB",
            default_value="0", width=10,
        )
        self.body_loss_entry.pack(fill="x", pady=2)

        self.pen_loss_entry = UnitEntry(
            lc, "Penetration:", "dB",
            default_value="0", width=10,
        )
        self.pen_loss_entry.pack(fill="x", pady=2)

        self.noise_fig_entry = UnitEntry(
            lc, "Noise Figure:", "dB",
            default_value="7", width=10,
        )
        self.noise_fig_entry.pack(fill="x", pady=2)

        self.interf_margin_entry = UnitEntry(
            lc, "Interference:", "dB",
            default_value="3", width=10,
        )
        self.interf_margin_entry.pack(fill="x", pady=2)

        self.sf_margin_entry = UnitEntry(
            lc, "Shadow Fading:", "dB",
            default_value="8", width=10,
        )
        self.sf_margin_entry.pack(fill="x", pady=2)

        self.ho_gain_entry = UnitEntry(
            lc, "HO Gain to SF:", "dB",
            default_value="0", width=10,
        )
        self.ho_gain_entry.pack(fill="x", pady=2)

        GoldSeparator(p)

        # === MIMO Card ===
        mimo_card = GlassCard(p, title="MIMO Configuration")
        mimo_card.pack(fill="x", pady=(0, 10))
        mc = mimo_card.get_content_frame()

        mimo_frame = tk.Frame(mc, bg=COLORS["glass_light"])
        mimo_frame.pack(fill="x", pady=2)

        self.mimo_streams_entry = UnitEntry(
            mimo_frame, "Streams:", "",
            default_value="4", width=8,
        )
        self.mimo_streams_entry.pack(side="left", padx=(0, 10))

        # Antenna config display
        self.ant_config_label = tk.Label(
            mimo_frame,
            text="gNB: 64T64R | UE: 2T4R",
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_muted"],
        )
        self.ant_config_label.pack(side="left")

        # gNB Antenna config
        ant_frame = tk.Frame(mc, bg=COLORS["glass_light"])
        ant_frame.pack(fill="x", pady=4)

        tk.Label(
            ant_frame, text="gNB Tx:", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_secondary"],
        ).pack(side="left")
        self.gnb_tx_ant = ttk.Combobox(
            ant_frame, values=["1", "2", "4", "8", "16", "32", "64"],
            width=6, state="readonly", font=FONTS["body"],
        )
        self.gnb_tx_ant.set("64")
        self.gnb_tx_ant.pack(side="left", padx=(4, 10))

        tk.Label(
            ant_frame, text="Rx:", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_secondary"],
        ).pack(side="left")
        self.gnb_rx_ant = ttk.Combobox(
            ant_frame, values=["1", "2", "4", "8", "16", "32", "64"],
            width=6, state="readonly", font=FONTS["body"],
        )
        self.gnb_rx_ant.set("64")
        self.gnb_rx_ant.pack(side="left", padx=4)

        ue_ant_frame = tk.Frame(mc, bg=COLORS["glass_light"])
        ue_ant_frame.pack(fill="x", pady=4)

        tk.Label(
            ue_ant_frame, text="UE  Tx:", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_secondary"],
        ).pack(side="left")
        self.ue_tx_ant = ttk.Combobox(
            ue_ant_frame, values=["1", "2", "4"],
            width=6, state="readonly", font=FONTS["body"],
        )
        self.ue_tx_ant.set("2")
        self.ue_tx_ant.pack(side="left", padx=(4, 10))

        tk.Label(
            ue_ant_frame, text="Rx:", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_secondary"],
        ).pack(side="left")
        self.ue_rx_ant = ttk.Combobox(
            ue_ant_frame, values=["1", "2", "4"],
            width=6, state="readonly", font=FONTS["body"],
        )
        self.ue_rx_ant.set("4")
        self.ue_rx_ant.pack(side="left", padx=4)

        GoldSeparator(p)

        # === Uplink Configuration Card (Shannon Model) ===
        self.ul_card = GlassCard(p, title="Uplink Config (Shannon)")
        self.ul_card.pack(fill="x", pady=(0, 10))
        ul_c = self.ul_card.get_content_frame()

        # RB allocation strategy
        rb_frame = tk.Frame(ul_c, bg=COLORS["glass_light"])
        rb_frame.pack(fill="x", pady=2)

        tk.Label(
            rb_frame, text="RB Strategy:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=12, anchor="w",
        ).pack(side="left")

        self.ul_rb_strategy = tk.StringVar(value="Auto")
        self.ul_rb_combo = ttk.Combobox(
            rb_frame,
            textvariable=self.ul_rb_strategy,
            values=["Auto", "Fixed"],
            width=10,
            state="readonly",
            font=FONTS["body"],
        )
        self.ul_rb_combo.pack(side="left")
        self.ul_rb_combo.bind("<<ComboboxSelected>>", self._on_ul_rb_strategy_change)

        # Fixed RB count (shown only when strategy is Fixed)
        self.ul_rb_fixed_frame = tk.Frame(ul_c, bg=COLORS["glass_light"])
        self.ul_rb_fixed_frame.pack(fill="x", pady=2)

        tk.Label(
            self.ul_rb_fixed_frame, text="Fixed RBs:", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=12, anchor="w",
        ).pack(side="left")

        self.ul_rb_count_entry = tk.Entry(
            self.ul_rb_fixed_frame,
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            width=10,
            insertbackground=COLORS["gold_primary"],
        )
        self.ul_rb_count_entry.pack(side="left")
        self.ul_rb_count_entry.insert(0, "50")

        tk.Label(
            self.ul_rb_fixed_frame,
            text="RBs", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(side="left", padx=(4, 0))

        # Beta factor (spectral efficiency discount)
        beta_frame = tk.Frame(ul_c, bg=COLORS["glass_light"])
        beta_frame.pack(fill="x", pady=2)

        tk.Label(
            beta_frame, text="Beta (SE factor):", font=FONTS["body"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            width=14, anchor="w",
        ).pack(side="left")

        self.beta_entry = tk.Entry(
            beta_frame,
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            width=8,
            insertbackground=COLORS["gold_primary"],
        )
        self.beta_entry.pack(side="left")
        self.beta_entry.insert(0, "0.8")

        tk.Label(
            beta_frame,
            text="(0~1, default 0.8)", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(side="left", padx=(6, 0))

        # Help text
        tk.Label(
            ul_c,
            text="Auto: optimizes RB count for max throughput",
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_muted"],
            wraplength=350,
        ).pack(anchor="w", pady=(4, 0))

        GoldSeparator(p)

        # === Calculation Mode Card ===
        calc_card = GlassCard(p, title="Calculation")
        calc_card.pack(fill="x", pady=(0, 10))
        calc_c = calc_card.get_content_frame()

        # Mode selection
        mode_frame = tk.Frame(calc_c, bg=COLORS["glass_light"])
        mode_frame.pack(fill="x", pady=(0, 8))

        self.calc_mode = tk.StringVar(value="distance_to_rate")

        tk.Radiobutton(
            mode_frame,
            text="Distance -> Rate",
            variable=self.calc_mode,
            value="distance_to_rate",
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            selectcolor=COLORS["gold_pale"],
            command=self._on_calc_mode_change,
        ).pack(side="left", padx=(0, 10))

        tk.Radiobutton(
            mode_frame,
            text="Rate -> Distance",
            variable=self.calc_mode,
            value="rate_to_distance",
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            selectcolor=COLORS["gold_pale"],
            command=self._on_calc_mode_change,
        ).pack(side="left")

        # Distance input (for distance_to_rate mode)
        self.dist_input_frame = tk.Frame(calc_c, bg=COLORS["glass_light"])
        self.dist_input_frame.pack(fill="x", pady=2)

        tk.Label(
            self.dist_input_frame,
            text="Distance:", font=FONTS["body_bold"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 8))

        self.distance_entry = tk.Entry(
            self.dist_input_frame,
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            width=18,
            insertbackground=COLORS["gold_primary"],
        )
        self.distance_entry.pack(side="left")
        self.distance_entry.insert(0, "100:100:500")

        tk.Label(
            self.dist_input_frame,
            text="m", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(side="left", padx=(4, 0))

        # Help text for batch input
        self.batch_help_label = tk.Label(
            calc_c,
            text="Tip: Use 100:100:500 for batch (start:step:end), or single value",
            font=FONTS["caption"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_muted"],
            wraplength=350,
        )
        self.batch_help_label.pack(anchor="w", pady=(2, 0))

        # Rate input (for rate_to_distance mode) - hidden by default
        self.rate_input_frame = tk.Frame(calc_c, bg=COLORS["glass_light"])

        tk.Label(
            self.rate_input_frame,
            text="Target Rate:", font=FONTS["body_bold"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
        ).pack(side="left", padx=(0, 8))

        self.rate_entry = tk.Entry(
            self.rate_input_frame,
            font=FONTS["body"],
            bg=COLORS["glass_light"],
            fg=COLORS["text_primary"],
            relief="solid",
            bd=1,
            width=18,
            insertbackground=COLORS["gold_primary"],
        )
        self.rate_entry.pack(side="left")
        self.rate_entry.insert(0, "10:10:100")

        tk.Label(
            self.rate_input_frame,
            text="Mbps", font=FONTS["caption"],
            bg=COLORS["glass_light"], fg=COLORS["text_muted"],
        ).pack(side="left", padx=(4, 0))

        # Calculate button
        btn_frame = tk.Frame(calc_c, bg=COLORS["glass_light"])
        btn_frame.pack(fill="x", pady=(12, 4))

        self.calc_btn = GoldButton(
            btn_frame,
            "Calculate",
            variant="primary",
            command=self._calculate,
        )
        self.calc_btn.pack(side="left", padx=(0, 8))

        self.clear_btn = GoldButton(
            btn_frame,
            "Clear",
            variant="secondary",
            command=self._clear_results,
        )
        self.clear_btn.pack(side="left")

    # ============================================================
    # Result Panel (Middle)
    # ============================================================

    def _create_result_panel(self):
        """Create the middle result display panel."""
        self.result_frame = tk.Frame(
            self.main_frame,
            bg=COLORS["bg_secondary"],
            padx=10,
            pady=10,
        )
        self.result_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        self.result_frame.columnconfigure(0, weight=1)
        self.result_frame.rowconfigure(1, weight=1)  # Scrollable area expands

        # Result title
        tk.Label(
            self.result_frame,
            text="Results",
            font=FONTS["subtitle"],
            bg=COLORS["bg_secondary"],
            fg=COLORS["gold_dark"],
        ).pack(anchor="w", pady=(0, 10))

        # Scrollable results area
        self.result_scroll = ScrollableFrame(self.result_frame)
        self.result_scroll.pack(fill="both", expand=True)
        self.result_content = self.result_scroll.get_frame()

        # Summary section
        self.summary_card = GlassCard(
            self.result_content,
            title="Summary",
        )
        self.summary_card.pack(fill="x", pady=(0, 10))
        sc = self.summary_card.get_content_frame()

        self.summary_rows = {}
        summary_items = [
            ("Mode", "-"),
            ("Distance", "-"),
            ("Path Loss", "-"),
            ("Rx Power", "-"),
            ("SINR", "-"),
            ("MCS", "-"),
            ("Modulation", "-"),
            ("RB Alloc", "-"),
            ("Power/RB", "-"),
            ("Throughput", "-"),
        ]

        for label, default in summary_items:
            row = ResultRow(sc, label, default)
            row.pack(fill="x", pady=1)
            self.summary_rows[label] = row

        # Details section
        self.details_card = GlassCard(
            self.result_content,
            title="Details",
        )
        self.details_card.pack(fill="x", pady=(0, 10))
        dc = self.details_card.get_content_frame()

        self.detail_rows = {}
        detail_items = [
            ("Frequency", "-"),
            ("Bandwidth", "-"),
            ("EIRP", "-"),
            ("Thermal Noise", "-"),
            ("Noise Floor", "-"),
            ("Margins", "-"),
            ("MIMO Streams", "-"),
            ("Spectral Efficiency", "-"),
            ("Beta Factor", "-"),
        ]

        for label, default in detail_items:
            row = ResultRow(dc, label, default)
            row.pack(fill="x", pady=1)
            self.detail_rows[label] = row

        # Export button
        export_frame = tk.Frame(self.result_content, bg=COLORS["bg_primary"])
        export_frame.pack(fill="x", pady=(5, 0))

        GoldButton(
            export_frame,
            "Export CSV",
            variant="secondary",
            command=self._export_csv,
        ).pack(side="left", padx=(0, 5))

        GoldButton(
            export_frame,
            "Save Plot",
            variant="secondary",
            command=self._save_plot,
        ).pack(side="left")

        # === Watermark area (Genshin characters) ===
        self._create_watermark_area(self.result_content)

    def _create_watermark_area(self, parent):
        """
        Load user's own watermark image with auto brightness/contrast adjustment.
        Place your image at: assets/watermark_user.png
        The image will be auto-dimmed and made semi-transparent to blend in.
        """
        watermark_frame = tk.Frame(parent, bg=COLORS["bg_primary"], height=200)
        watermark_frame.pack(fill="x", pady=(15, 0))
        watermark_frame.pack_propagate(False)

        # User's image path - place your image here
        user_img_path = os.path.join(ASSETS_DIR, "watermark_user.png")
        self.watermark_photo = None  # Keep reference

        if not os.path.exists(user_img_path):
            # Show hint text
            hint_frame = tk.Frame(watermark_frame, bg=COLORS["bg_primary"])
            hint_frame.place(relx=0.5, rely=0.5, anchor="center")
            tk.Label(
                hint_frame,
                text="[ Watermark Area ]",
                font=FONTS["caption_bold"],
                bg=COLORS["bg_primary"],
                fg=COLORS["gold_pale"],
            ).pack()
            tk.Label(
                hint_frame,
                text="Place your image at assets/watermark_user.png",
                font=FONTS["caption"],
                bg=COLORS["bg_primary"],
                fg=COLORS["text_muted"],
            ).pack()
            return

        try:
            from PIL import ImageEnhance

            # Load user's image
            img = Image.open(user_img_path).convert("RGBA")

            # Auto-adjust: reduce brightness and contrast for subtle watermark effect
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.0)  # 60% brightness
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(0.7)  # 70% contrast

            # Resize to fit the frame height while maintaining aspect ratio
            frame_h = 200
            aspect = img.width / img.height
            target_w = min(int(frame_h * aspect), 400)  # Cap width
            target_h = int(target_w / aspect)
            if target_h > frame_h:
                target_h = frame_h
                target_w = int(target_h * aspect)
            img = img.resize((target_w, target_h), Image.LANCZOS)

            # Make semi-transparent (watermark effect)
            r, g, b, a = img.split()
            a = a.point(lambda x: int(x * 0.5))  # 10% opacity - very subtle
            img = Image.merge("RGBA", (r, g, b, a))

            # Display
            self.watermark_photo = ImageTk.PhotoImage(img)
            lbl = tk.Label(
                watermark_frame,
                image=self.watermark_photo,
                bg=COLORS["bg_primary"],
            )
            lbl.place(relx=0.5, rely=0.5, anchor="center")

        except Exception as e:
            print(f"[Watermark] Error processing user image: {e}")
            tk.Label(
                watermark_frame,
                text="[Image load error]",
                font=FONTS["caption"],
                bg=COLORS["bg_primary"],
                fg=COLORS["state_error"],
            ).place(relx=0.5, rely=0.5, anchor="center")

    # ============================================================
    # Plot Panel (Right)
    # ============================================================

    def _create_plot_panel(self):
        """Create the right plot panel."""
        self.plot_frame = tk.Frame(
            self.main_frame,
            bg=COLORS["bg_primary"],
        )
        self.plot_frame.grid(row=0, column=2, sticky="nsew")
        self.plot_frame.columnconfigure(0, weight=1)
        self.plot_frame.rowconfigure(0, weight=1)

        # Plot canvas
        self.plot = PlotCanvas(self.plot_frame)
        self.plot.pack(fill="both", expand=True)

        # Annotation controls
        self.ann_ctrl = self.plot.add_annotation_controls(self.plot_frame)
        self.ann_ctrl.pack(fill="x", pady=(5, 0))

    # ============================================================
    # Event Handlers
    # ============================================================

    def _on_direction_change(self, direction):
        """Handle direction toggle change."""
        if self._updating_ui:
            return
        self._update_direction_labels(direction)

    def _on_ul_rb_strategy_change(self, event=None):
        """Handle uplink RB strategy change."""
        strategy = self.ul_rb_strategy.get()
        if strategy == "Fixed":
            self.ul_rb_fixed_frame.pack(fill="x", pady=2)
        else:
            self.ul_rb_fixed_frame.pack_forget()

    def _on_band_change(self, event=None):
        """Handle band selection change."""
        if self._updating_ui:
            return
        band = self.band_var.get()
        band_info = NR_BANDS.get(band, {})

        # Update band info label
        duplex = band_info.get("duplex", "TDD")
        freq = (band_info.get("dl_low", 0) + band_info.get("dl_high", 0)) / 2

        if duplex == "FDD":
            direction = self.direction_toggle.get()
            if direction == "Downlink":
                freq = (band_info.get("dl_low", 0) + band_info.get("dl_high", 0)) / 2
            else:
                freq = (band_info.get("ul_low", 0) + band_info.get("ul_high", 0)) / 2
            self.band_info_label.config(
                text=f"FDD | {freq:.0f} MHz | {direction}"
            )
        elif duplex == "SUL":
            freq = (band_info.get("ul_low", 0) + band_info.get("ul_high", 0)) / 2
            self.band_info_label.config(
                text=f"SUL | {freq:.0f} MHz | Uplink Only"
            )
        else:
            self.band_info_label.config(
                text=f"TDD | {freq:.0f} MHz"
            )

        # Update TDD config options based on band
        valid_tdd = get_valid_tdd_configs(band)
        current_tdd = self.tdd_var.get()

        self.tdd_combo["values"] = valid_tdd
        if current_tdd in valid_tdd:
            self.tdd_var.set(current_tdd)
        elif valid_tdd:
            self.tdd_var.set(valid_tdd[0])

        # Disable/enable TDD config based on duplex mode
        if duplex == "FDD":
            self.tdd_combo.config(state="disabled")
            self.tdd_label.config(fg=COLORS["text_muted"])
        else:
            self.tdd_combo.config(state="readonly")
            self.tdd_label.config(fg=COLORS["text_primary"])

        # If SUL, force uplink direction
        if duplex == "SUL":
            self.direction_toggle.set_direction("Uplink")

    def _on_channel_model_change(self, *args):
        """Handle channel model change - update default formula display."""
        model_name = self.ch_model_var.get()
        model_key = CHANNEL_MODELS.get(model_name, {}).get("key", "UMa")

        from config import DEFAULT_PL_FORMULAS
        formula_info = DEFAULT_PL_FORMULAS.get(model_key, DEFAULT_PL_FORMULAS["UMa"])

        self.custom_formula_text.config(state="normal")
        self.custom_formula_text.delete("1.0", tk.END)
        self.custom_formula_text.insert("1.0", formula_info["formula"])
        self.custom_formula_text.config(state="disabled")

        self.current_formula_str = formula_info["formula"]

    def _toggle_custom_formula(self):
        """Toggle custom formula input."""
        if self.use_custom_pl.get():
            self.custom_formula_text.config(state="normal")
        else:
            self.custom_formula_text.config(state="disabled")

    def _on_calc_mode_change(self):
        """Handle calculation mode change."""
        mode = self.calc_mode.get()

        if mode == "distance_to_rate":
            self.dist_input_frame.pack(fill="x", pady=2)
            self.rate_input_frame.pack_forget()
            self.batch_help_label.config(
                text="Tip: Use 100:100:500 for batch (start:step:end), or single value in meters"
            )
        else:
            self.dist_input_frame.pack_forget()
            self.rate_input_frame.pack(fill="x", pady=2)
            self.batch_help_label.config(
                text="Tip: Use 10:10:100 for batch (start:step:end), or single value in Mbps"
            )

    # ============================================================
    # Calculation Logic
    # ============================================================

    def _get_params_from_ui(self):
        """Extract all parameters from UI widgets."""
        direction = self.direction_toggle.get()

        params = {
            "direction": direction,
            "band": self.band_var.get(),
            "bandwidth": self.bw_var.get(),
            "scs": self.scs_var.get(),
            "channel_model": self.ch_model_var.get(),
            "h_bs": self.h_bs_entry.get_float(),
            "h_ue": self.h_ue_entry.get_float(),
            "tdd_config": self.tdd_var.get(),
            "cable_loss": self.cable_loss_entry.get_float(),
            "body_loss": self.body_loss_entry.get_float(),
            "penetration_loss": self.pen_loss_entry.get_float(),
            "interference_margin": self.interf_margin_entry.get_float(),
            "shadow_fading_margin": self.sf_margin_entry.get_float(),
            "ho_gain_sf": self.ho_gain_entry.get_float(),
            "temperature": 290,
        }

        # Direction-specific parameters
        if direction == "Downlink":
            params["tx_power"] = self.tx_power_entry.get_float()
            params["tx_ant_gain"] = self.tx_ant_gain_entry.get_float()
            params["rx_ant_gain"] = self.rx_ant_gain_entry.get_float()
            params["noise_figure_dl"] = self.noise_fig_entry.get_float()
            params["mimo_streams_dl"] = self.mimo_streams_entry.get_int()
        else:  # Uplink
            params["ue_tx_power"] = self.tx_power_entry.get_float()
            params["ue_tx_ant_gain"] = self.tx_ant_gain_entry.get_float()
            params["ue_rx_ant_gain"] = self.rx_ant_gain_entry.get_float()
            params["noise_figure_ul"] = self.noise_fig_entry.get_float()
            params["mimo_streams_ul"] = self.mimo_streams_entry.get_int()
            # Uplink Shannon model parameters
            params["ul_rb_strategy"] = self.ul_rb_strategy.get()
            try:
                params["ul_rb_count"] = int(self.ul_rb_count_entry.get())
            except ValueError:
                params["ul_rb_count"] = 0
            try:
                beta_val = float(self.beta_entry.get())
                params["beta_factor"] = max(0.0, min(1.0, beta_val))
            except ValueError:
                params["beta_factor"] = 0.8

        # Custom formula
        if self.use_custom_pl.get():
            formula = self.custom_formula_text.get("1.0", tk.END).strip()
            params["custom_pl_formula"] = formula

        return params

    def _calculate(self):
        """Main calculation handler."""
        mode = self.calc_mode.get()
        params = self._get_params_from_ui()

        try:
            if mode == "distance_to_rate":
                self._calculate_distance_to_rate(params)
            else:
                self._calculate_rate_to_distance(params)
        except Exception as e:
            messagebox.showerror("Calculation Error", str(e))

    def _calculate_distance_to_rate(self, base_params):
        """Calculate throughput from distance input."""
        # Parse distance input
        dist_input = self.distance_entry.get().strip()
        if not dist_input:
            messagebox.showwarning("Input Error", "Please enter a distance value")
            return

        try:
            distances = parse_batch_input(dist_input)
        except ValueError as e:
            messagebox.showerror("Parse Error", str(e))
            return

        # Validate batch size
        distances, warning = validate_batch_size(distances, 1000)
        if warning:
            messagebox.showwarning("Batch Warning", warning)

        # Calculate for each distance
        results = []
        throughputs = []
        valid_distances = []

        for d in distances:
            p = base_params.copy()
            p["distance"] = d
            try:
                result = calculate_link_budget(p)
                results.append(result)
                throughputs.append(result.get("throughput_mbps", 0))
                valid_distances.append(d)
            except Exception as e:
                print(f"Error at distance {d}: {e}")

        if not results:
            messagebox.showerror("Error", "No valid results calculated")
            return

        # Store results
        self.current_results = results

        # Update summary with first/selected result
        self._update_summary_distance_to_rate(results[0])

        # Plot
        if len(valid_distances) > 1:
            self.plot.plot_throughput_vs_distance(
                valid_distances, throughputs,
                params=results[0],
                title=f"Throughput vs Distance ({base_params['direction']})",
            )
        else:
            self.plot.plot_throughput_vs_distance(
                valid_distances, throughputs,
                params=results[0],
                title=f"Throughput at {valid_distances[0]}m ({base_params['direction']})",
                highlight_point=(valid_distances[0], throughputs[0]),
            )

    def _calculate_rate_to_distance(self, base_params):
        """Calculate coverage distance from rate target."""
        # Parse rate input
        rate_input = self.rate_entry.get().strip()
        if not rate_input:
            messagebox.showwarning("Input Error", "Please enter a target rate")
            return

        try:
            rates = parse_batch_input(rate_input)
        except ValueError as e:
            messagebox.showerror("Parse Error", str(e))
            return

        # Validate batch size
        rates, warning = validate_batch_size(rates, 1000)
        if warning:
            messagebox.showwarning("Batch Warning", warning)

        # Calculate for each rate
        results = []
        distances = []
        valid_rates = []

        for r in rates:
            p = base_params.copy()
            p["target_rate"] = r
            try:
                result = calculate_link_budget(p)
                results.append(result)
                distances.append(result.get("calculated_distance_m", 0))
                valid_rates.append(r)
            except Exception as e:
                print(f"Error at rate {r}: {e}")

        if not results:
            messagebox.showerror("Error", "No valid results calculated")
            return

        self.current_results = results

        # Update summary
        self._update_summary_rate_to_distance(results[0])

        # Plot
        if len(valid_rates) > 1:
            self.plot.plot_distance_vs_rate(
                valid_rates, distances,
                params=results[0],
                title=f"Coverage vs Rate ({base_params['direction']})",
            )
        else:
            self.plot.plot_distance_vs_rate(
                valid_rates, distances,
                params=results[0],
                title=f"Coverage at {valid_rates[0]} Mbps ({base_params['direction']})",
            )

    # ============================================================
    # Update UI with Results
    # ============================================================

    def _update_summary_distance_to_rate(self, result):
        """Update summary panel for distance-to-rate mode."""
        self.summary_rows["Mode"].set_value("Distance -> Rate")
        self.summary_rows["Distance"].set_value(
            format_distance(result.get("distance_m", 0))
        )
        self.summary_rows["Path Loss"].set_value(
            f"{result.get('path_loss_db', 0):.1f} dB"
        )
        self.summary_rows["Rx Power"].set_value(
            f"{result.get('rx_power_dbm', 0):.1f} dBm"
        )
        self.summary_rows["SINR"].set_value(
            f"{result.get('sinr_db', 0):.1f} dB",
            color=COLORS["element_anemo"] if result.get("sinr_db", 0) > 0 else COLORS["state_error"],
        )
        self.summary_rows["MCS"].set_value(
            f"{result.get('mcs_index', 0)}"
        )
        self.summary_rows["Modulation"].set_value(
            result.get("modulation", "-"),
            color=COLORS["gold_dark"],
        )
        # Uplink-specific: RB allocation info
        if "ul_n_rb" in result:
            n_rb = result.get("ul_n_rb", 0)
            n_rb_max = result.get("ul_n_rb_max", 0)
            self.summary_rows["RB Alloc"].set_value(
                f"{n_rb} / {n_rb_max} ({result.get('ul_strategy', 'Auto')})",
                color=COLORS["element_anemo"],
            )
            pprb = result.get("ul_power_per_rb_dbm", 0)
            self.summary_rows["Power/RB"].set_value(
                f"{pprb:.1f} dBm/RB",
                color=COLORS["text_secondary"],
            )
            self.detail_rows["Beta Factor"].set_value(
                f"{result.get('ul_beta', 0.8):.2f}",
                color=COLORS["gold_dark"],
            )
        else:
            self.summary_rows["RB Alloc"].set_value("-")
            self.summary_rows["Power/RB"].set_value("-")
            self.detail_rows["Beta Factor"].set_value("-")

        self.summary_rows["Throughput"].set_value(
            format_rate(result.get("throughput_mbps", 0)),
            color=COLORS["gold_primary"],
        )

        self.detail_rows["Frequency"].set_value(
            f"{result.get('frequency_ghz', 0):.2f} GHz"
        )
        self.detail_rows["Bandwidth"].set_value(
            f"{result.get('bandwidth_mhz', 0)} MHz"
        )
        self.detail_rows["EIRP"].set_value(
            f"{result.get('eirp_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Thermal Noise"].set_value(
            f"{result.get('thermal_noise_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Noise Floor"].set_value(
            f"{result.get('noise_floor_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Margins"].set_value(
            f"{result.get('total_margin_db', 0):.1f} dB"
        )
        self.detail_rows["MIMO Streams"].set_value(
            f"{result.get('mimo_streams', 1)}"
        )
        self.detail_rows["Spectral Efficiency"].set_value(
            f"{result.get('spectral_efficiency', 0):.2f} bps/Hz"
        )

    def _update_summary_rate_to_distance(self, result):
        """Update summary panel for rate-to-distance mode."""
        self.summary_rows["Mode"].set_value("Rate -> Distance")
        self.summary_rows["Distance"].set_value(
            format_distance(result.get("calculated_distance_m", 0)),
            color=COLORS["gold_primary"],
        )
        self.summary_rows["Path Loss"].set_value(
            f"{result.get('verify_path_loss_db', 0):.1f} dB"
        )
        self.summary_rows["Rx Power"].set_value(
            f"{result.get('verify_rx_power_dbm', 0):.1f} dBm"
        )
        self.summary_rows["SINR"].set_value(
            f"{result.get('verify_sinr_db', 0):.1f} dB"
        )
        self.summary_rows["MCS"].set_value(
            f"{result.get('required_mcs', 0)}"
        )
        self.summary_rows["Modulation"].set_value(
            result.get("required_modulation", "-"),
            color=COLORS["gold_dark"],
        )
        # Uplink-specific: RB allocation info
        if "ul_n_rb" in result:
            n_rb = result.get("ul_n_rb", 0)
            n_rb_max = result.get("ul_n_rb_max", 0)
            self.summary_rows["RB Alloc"].set_value(
                f"{n_rb} / {n_rb_max}",
                color=COLORS["element_anemo"],
            )
            pprb = result.get("ul_power_per_rb_dbm", 0)
            self.summary_rows["Power/RB"].set_value(
                f"{pprb:.1f} dBm/RB",
                color=COLORS["text_secondary"],
            )
            self.detail_rows["Beta Factor"].set_value(
                f"{result.get('ul_beta', 0.8):.2f}",
                color=COLORS["gold_dark"],
            )
        else:
            self.summary_rows["RB Alloc"].set_value("-")
            self.summary_rows["Power/RB"].set_value("-")
            self.detail_rows["Beta Factor"].set_value("-")

        self.summary_rows["Throughput"].set_value(
            format_rate(result.get("verify_throughput_mbps", 0)),
            color=COLORS["gold_primary"],
        )

        self.detail_rows["Frequency"].set_value(
            f"{result.get('frequency_ghz', 0):.2f} GHz"
        )
        self.detail_rows["Bandwidth"].set_value(
            f"{result.get('bandwidth_mhz', 0)} MHz"
        )
        self.detail_rows["EIRP"].set_value(
            f"{result.get('eirp_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Thermal Noise"].set_value(
            f"{result.get('thermal_noise_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Noise Floor"].set_value(
            f"{result.get('noise_floor_dbm', 0):.1f} dBm"
        )
        self.detail_rows["Margins"].set_value(
            f"{result.get('total_margin_db', 0):.1f} dB"
        )
        self.detail_rows["MIMO Streams"].set_value(
            f"{result.get('mimo_streams', 1)}"
        )
        self.detail_rows["Spectral Efficiency"].set_value(
            f"{result.get('required_se', 0):.2f} bps/Hz"
        )

    # ============================================================
    # UI Helpers
    # ============================================================

    def _update_direction_labels(self, direction):
        """Update UI labels based on direction."""
        if direction == "Downlink":
            self.tx_power_entry.label.config(text="Tx Power (gNB):")
            self.tx_ant_gain_entry.label.config(text="gNB Ant Gain:")
            self.rx_ant_gain_entry.label.config(text="UE Ant Gain:")
            self.noise_fig_entry.label.config(text="UE Noise Figure:")
            # Hide uplink config card
            self.ul_card.pack_forget()
        else:
            self.tx_power_entry.label.config(text="Tx Power (UE):")
            self.tx_ant_gain_entry.label.config(text="UE Ant Gain:")
            self.rx_ant_gain_entry.label.config(text="gNB Ant Gain:")
            self.noise_fig_entry.label.config(text="gNB Noise Figure:")
            # Show uplink config card (re-insert after MIMO card)
            # Find the GoldSeparator after MIMO card and insert after it
            self.ul_card.pack(fill="x", pady=(0, 10))

        # Refresh band display
        self._on_band_change()

    def _set_default_values(self):
        """Reset all parameters to defaults."""
        self._updating_ui = True

        try:
            self.direction_toggle.set_direction("Downlink")
            self.band_var.set("n78")
            self.bw_var.set("100")
            self.scs_var.set("30kHz")
            self.tdd_var.set("DDDSU (4:1)")
            self.ch_model_var.set("UMa (Urban Macro)")

            self.h_bs_entry.set("25")
            self.h_ue_entry.set("1.5")
            self.tx_power_entry.set("46")
            self.tx_ant_gain_entry.set("18")
            self.rx_ant_gain_entry.set("0")
            self.cable_loss_entry.set("3")
            self.body_loss_entry.set("0")
            self.pen_loss_entry.set("0")
            self.noise_fig_entry.set("7")
            self.interf_margin_entry.set("3")
            self.sf_margin_entry.set("8")
            self.ho_gain_entry.set("0")
            self.mimo_streams_entry.set("4")

            # Uplink config defaults
            self.ul_rb_strategy.set("Auto")
            self.ul_rb_count_entry.delete(0, tk.END)
            self.ul_rb_count_entry.insert(0, "50")
            self.beta_entry.delete(0, tk.END)
            self.beta_entry.insert(0, "0.8")
            self._on_ul_rb_strategy_change()

            self.distance_entry.delete(0, tk.END)
            self.distance_entry.insert(0, "100:100:500")
            self.rate_entry.delete(0, tk.END)
            self.rate_entry.insert(0, "10:10:100")

            self.calc_mode.set("distance_to_rate")
            self._on_calc_mode_change()

            self._on_band_change()
            self._update_direction_labels("Downlink")
        finally:
            self._updating_ui = False

    def _force_layout_update(self):
        """Force all scrollable frames to update their layout."""
        try:
            self.param_scroll._force_update()
            if hasattr(self, 'result_scroll'):
                self.result_scroll._force_update()
            self.main_frame.update_idletasks()
        except Exception as e:
            print(f"[LayoutUpdate] {e}")

    def _clear_results(self):
        """Clear all results and plots."""
        self.plot.clear()

        for row in self.summary_rows.values():
            row.set_value("-")
        for row in self.detail_rows.values():
            row.set_value("-")

        self.current_results = []

    def _export_csv(self):
        """Export results to CSV file with embedded configuration parameters."""
        if not hasattr(self, 'current_results') or not self.current_results:
            messagebox.showwarning("No Data", "No results to export. Please run a calculation first.")
            return

        # Collect current configuration parameters
        config_params = self._get_params_from_ui()

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Results to CSV",
        )
        if filepath:
            if export_results_to_csv(self.current_results, filepath, config_params):
                messagebox.showinfo("Success", f"Results with configuration exported to {filepath}")
            else:
                messagebox.showerror("Error", "Failed to export results")

    def _save_plot(self):
        """Save current plot to file."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("PDF files", "*.pdf"),
                ("All files", "*.*"),
            ],
            title="Save Plot",
        )
        if filepath:
            if self.plot.save_figure(filepath):
                messagebox.showinfo("Success", f"Plot saved to {filepath}")
            else:
                messagebox.showerror("Error", "Failed to save plot")

    def _show_about(self):
        """Show about dialog."""
        messagebox.showinfo(
            "About",
            "5G NR Link Budget Calculator\n"
            "旅行者の通信规划工具\n\n"
            "Version: 2.0\n"
            "Features:\n"
            "- 3GPP TR 38.901 Path Loss Models\n"
            "- Sub-6GHz NR Bands\n"
            "- Distance <-> Rate bidirectional calculation\n"
            "- Batch calculation support (MATLAB-style syntax)\n"
            "- Genshin Impact inspired UI\n\n"
            "Place your Paimon image at:\n"
            f"{PAIMON_IMAGE_PATH}"
        )

    def _show_formula_help(self):
        """Show formula help dialog."""
        help_text = (
            "Custom Path Loss Formula Syntax\n"
            "================================\n\n"
            "Available Variables:\n"
            "  d     - Distance in meters (2D)\n"
            "  fc    - Carrier frequency in GHz\n"
            "  h_bs  - Base station height in meters\n"
            "  h_ue  - UE height in meters\n\n"
            "Available Functions:\n"
            "  log10(x)  - Base-10 logarithm\n"
            "  log(x)    - Natural logarithm\n"
            "  sqrt(x)   - Square root\n"
            "  exp(x)    - Exponential\n"
            "  pow(x, y) - Power function\n"
            "  pi        - Pi constant\n\n"
            "Example Formulas:\n"
            "  3GPP UMa:  28.0 + 22.0*log10(d) + 20.0*log10(fc)\n"
            "  Simple:    32.45 + 20.0*log10(d) + 20.0*log10(fc)\n"
            "  Free Space: 32.45 + 20.0*log10(d) + 20.0*log10(fc)\n\n"
            "Note: The formula should return path loss in dB."
        )
        messagebox.showinfo("Formula Help", help_text)

    def _show_algorithm_guide(self):
        """Open algorithm specification window with detailed calculation flow."""
        win = tk.Toplevel(self.root)
        win.title("Algorithm Specification / 算法说明书")
        win.geometry("780x650")
        win.configure(bg=COLORS["bg_primary"])
        win.transient(self.root)
        win.grab_set()

        # Center on parent
        win.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 780) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 650) // 2
        win.geometry(f"+{x}+{y}")

        # Title
        tk.Label(
            win, text="5G NR Link Budget - Algorithm Specification",
            font=FONTS["title"], bg=COLORS["bg_primary"], fg=COLORS["gold_dark"],
        ).pack(pady=(15, 5))

        tk.Label(
            win, text="5G NR链路预算计算器 - 算法说明书",
            font=FONTS["subtitle"], bg=COLORS["bg_primary"], fg=COLORS["text_secondary"],
        ).pack(pady=(0, 10))

        # Notebook tabs for DL and UL
        nb = ttk.Notebook(win, style="Genshin.TNotebook")
        nb.pack(fill="both", expand=True, padx=15, pady=10)

        # ===== Downlink Tab =====
        dl_frame = tk.Frame(nb, bg=COLORS["bg_primary"])
        nb.add(dl_frame, text="  Downlink Algorithm  ")

        dl_text = tk.Text(
            dl_frame, wrap=tk.WORD, font=FONTS["mono"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            padx=15, pady=15, spacing1=4, spacing2=2,
            relief="flat", bd=0,
            state="normal",
        )
        dl_scroll = ttk.Scrollbar(dl_frame, orient="vertical", command=dl_text.yview)
        dl_text.configure(yscrollcommand=dl_scroll.set)
        dl_scroll.pack(side="right", fill="y")
        dl_text.pack(side="left", fill="both", expand=True)

        dl_content = (
            "=== DOWNLINK LINK BUDGET ALGORITHM ===\n"
            "\u4e0b\u884c\u94fe\u8def\u9884\u7b97\u7b97\u6cd5\n\n"
            "--------------------------------------------------\n\n"
            "STEP 1: Path Loss Calculation (3GPP TR 38.901)\n"
            "  \u8def\u5f84\u635f\u8017\u8ba1\u7b97\uff083GPP TR 38.901\uff09\n"
            "  PL(d) = f(d, fc, h_bs, h_ue, scenario)\n"
            "    - d: 2D distance [m]\n"
            "    - fc: Carrier frequency [GHz]\n"
            "    - h_bs: Base station antenna height [m]\n"
            "    - h_ue: UE antenna height [m]\n"
            "    - scenario: UMa / UMi / RMa / InH / Highway\n"
            "  Supports LOS/NLOS dual-state with breakpoint\n"
            "  Supports custom formula input\n\n"
            "STEP 2: Effective Isotropic Radiated Power (EIRP)\n"
            "  \u7b49\u6548\u5168\u5411\u8f90\u5c04\u529f\u7387\n"
            "  EIRP = Tx_Power + Tx_Ant_Gain - Cable_Loss [dBm]\n\n"
            "STEP 3: Received Power\n"
            "  \u63a5\u6536\u529f\u7387\n"
            "  Rx_Power = EIRP - PL - Margins + Rx_Ant_Gain [dBm]\n"
            "  Margins = Body_Loss + Penetration + Interference + ShadowFading\n\n"
            "STEP 4: SINR Calculation\n"
            "  \u4fe1\u5e72\u6bd4\u8ba1\u7b97\n"
            "  Thermal_Noise = -174 + 10*log10(BW[Hz]) + NF [dBm]\n"
            "  SINR = Rx_Power - Thermal_Noise - Interference_Margin [dB]\n\n"
            "STEP 5: MCS Selection (3GPP TS 38.214 Table 5.1.3.1)\n"
            "  MCS\u9009\u62e9\uff083GPP TS 38.214 \u88685.1.3.1\uff09\n"
            "  Lookup MCS from SINR threshold table:\n"
            "    MCS 0-9:  QPSK    (SE: 0.23~1.33 bps/Hz)\n"
            "    MCS 10-16: 16QAM  (SE: 1.33~2.57 bps/Hz)\n"
            "    MCS 17-23: 64QAM  (SE: 2.57~4.21 bps/Hz)\n"
            "    MCS 24-27: 256QAM (SE: 3.61~4.77 bps/Hz)\n\n"
            "STEP 6: Throughput Calculation\n"
            "  \u541e\u5410\u91cf\u8ba1\u7b97\n"
            "  Throughput = SE * BW[MHz] * MIMO_Streams * TDD_Ratio * 0.75 [Mbps]\n"
            "    - SE: Spectral Efficiency from selected MCS [bps/Hz]\n"
            "    - BW: Channel bandwidth [MHz]\n"
            "    - MIMO_Streams: Number of spatial layers\n"
            "    - TDD_Ratio: DL slot ratio from configuration\n"
            "    - 0.75: Overhead factor (control/signaling)\n\n"
            "--------------------------------------------------\n"
            "Key Parameters:\n"
            "  - Band: 3GPP NR sub-6GHz bands (n1~n79)\n"
            "  - BW: 5/10/15/20/25/30/40/50/60/70/80/90/100 MHz\n"
            "  - SCS: 15/30/60 kHz\n"
            "  - Channel Models: UMa, UMi, RMa, InH, Highway\n"
            "  - TDD Configs: DDDSU, DDSU, DSU, FDD, etc.\n"
        )
        dl_text.insert("1.0", dl_content)
        dl_text.config(state="disabled")

        # ===== Uplink Tab =====
        ul_frame = tk.Frame(nb, bg=COLORS["bg_primary"])
        nb.add(ul_frame, text="  Uplink Algorithm (Shannon)  ")

        ul_text = tk.Text(
            ul_frame, wrap=tk.WORD, font=FONTS["mono"],
            bg=COLORS["glass_light"], fg=COLORS["text_primary"],
            padx=15, pady=15, spacing1=4, spacing2=2,
            relief="flat", bd=0,
            state="normal",
        )
        ul_scroll = ttk.Scrollbar(ul_frame, orient="vertical", command=ul_text.yview)
        ul_text.configure(yscrollcommand=ul_scroll.set)
        ul_scroll.pack(side="right", fill="y")
        ul_text.pack(side="left", fill="both", expand=True)

        ul_content = (
            "=== UPLINK LINK BUDGET ALGORITHM (Modified Shannon) ===\n"
            "\u4e0a\u884c\u94fe\u8def\u9884\u7b97\u7b97\u6cd5\uff08\u4fee\u6b63\u9999\u519c\u516c\u5f0f\uff09\n\n"
            "--------------------------------------------------\n\n"
            "STEP 1: Path Loss Calculation (same as DL)\n"
            "  PL(d) = f(d, fc, h_bs, h_ue, scenario) [dB]\n\n"
            "STEP 2: RB Allocation Strategy\n"
            "  RB\u5206\u914d\u7b56\u7565\uff1aAuto (\u81ea\u52a8\u5bfb\u4f18) / Fixed (\u56fa\u5b9aRB\u6570)\n\n"
            "STEP 3: Per-RB Power Calculation\n"
            "  \u6bcfRB\u529f\u7387\u8ba1\u7b97\n"
            "  P_RB = Tx_Power - 10*log10(N_RB) [dBm/RB]\n"
            "    - Tx_Power: UE total transmit power [dBm]\n"
            "    - N_RB: Number of allocated resource blocks\n\n"
            "STEP 4: Per-RB Received Power\n"
            "  \u6bcfRB\u63a5\u6536\u529f\u7387\n"
            "  Rx_P_RB = P_RB + Tx_Ant_Gain - Cable - PL - Other_Losses + Rx_Ant_Gain [dBm]\n\n"
            "STEP 5: Per-RB SINR\n"
            "  \u6bcfRB\u4fe1\u5e72\u6bd4\n"
            "  Noise_RB = -174 + 10*log10(12 * SCS) + NF [dBm/RB]\n"
            "    - SCS: Subcarrier spacing [Hz] (15k/30k/60k)\n"
            "    - 12: Subcarriers per RB\n"
            "  SINR_RB = Rx_P_RB - Noise_RB - Interference_Margin [dB]\n\n"
            "STEP 6: Modified Shannon Formula for SE\n"
            "  \u4fee\u6b63\u9999\u519c\u516c\u5f0f\u8ba1\u7b97\u8c31\u6548\n"
            "  SE = beta * log2(1 + SINR_linear) [bps/Hz]\n"
            "    - beta: Spectral efficiency discount factor (default 0.8)\n"
            "    - SINR_linear = 10^(SINR_RB / 10)\n"
            "    - beta accounts for engineering gap vs. theoretical limit\n"
            "    - SE capped at 8.0 bps/Hz (practical maximum)\n\n"
            "STEP 7: Dual-Factor RB Optimization (Auto Mode)\n"
            "  RB\u53cc\u56e0\u7d20\u5bfb\u4f18\uff08Auto\u6a21\u5f0f\uff09\n"
            "  For N_RB = 1 to N_RB_max:\n"
            "    (a) P_RB = Tx_Power - 10*log10(N_RB)  [power dilution]\n"
            "    (b) SINR_RB = f(P_RB, PL, ...)        [per-RB SINR]\n"
            "    (c) SE = beta * log2(1 + SINR_linear)  [spectral efficiency]\n"
            "    (d) TP = SE * N_RB * 12*SCS/1e6 * TDD_Ratio * 0.75 [throughput]\n"
            "  Select N_RB that maximizes TP\n\n"
            "  Tradeoff:\n"
            "    More RBs -> lower P_RB -> lower SINR -> lower SE\n"
            "    But: more bandwidth (N_RB) compensates for lower SE\n"
            "    Optimal point balances power density vs. bandwidth\n\n"
            "STEP 8: Throughput Calculation\n"
            "  \u541e\u5410\u91cf\u8ba1\u7b97\n"
            "  Throughput = SE * N_RB * (12*SCS)/1e6 * TDD_UL_Ratio * 0.75 [Mbps]\n"
            "    - (12*SCS)/1e6: RB bandwidth in MHz\n"
            "    - TDD_UL_Ratio: UL slot ratio\n"
            "    - 0.75: Overhead factor\n\n"
            "--------------------------------------------------\n"
            "Key Uplink Parameters:\n"
            "  - UE Tx Power: 23 dBm (typical)\n"
            "  - Beta factor: 0.8 (default, configurable 0~1)\n"
            "  - RB Strategy: Auto (optimization) / Fixed (manual)\n"
            "  - gNB NF: 5 dB (typical, lower than UE)\n"
        )
        ul_text.insert("1.0", ul_content)
        ul_text.config(state="disabled")

        # Close button
        btn_frame = tk.Frame(win, bg=COLORS["bg_primary"])
        btn_frame.pack(pady=10)
        GoldButton(btn_frame, "Close", command=win.destroy).pack()


# ============================================================
# Main Entry Point
# ============================================================

def main():
    root = tk.Tk()
    app = NRLinkBudgetApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
