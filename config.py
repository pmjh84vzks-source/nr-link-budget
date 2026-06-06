"""
config.py - 5G NR Link Budget Calculator Configuration Database
Contains NR band definitions, channel model parameters, slot configurations, and MCS tables.
"""

# ============================================================
# 3GPP NR Sub-6GHz Band Definitions
# ============================================================
# Format: band_name: (dl_low, dl_high, ul_low, ul_high, duplex_mode, default_bw_mhz)
# Frequencies in MHz, duplex_mode: 'FDD' or 'TDD' or 'SUL'

NR_BANDS = {
    # Sub-1GHz bands
    "n1": {
        "dl_low": 2110, "dl_high": 2170, "ul_low": 1920, "ul_high": 1980,
        "duplex": "FDD", "name": "2100 MHz", "default_bw": 20,
        "tdd_config": None
    },
    "n3": {
        "dl_low": 1805, "dl_high": 1880, "ul_low": 1710, "ul_high": 1785,
        "duplex": "FDD", "name": "1800 MHz", "default_bw": 20,
        "tdd_config": None
    },
    "n5": {
        "dl_low": 869, "dl_high": 894, "ul_low": 824, "ul_high": 849,
        "duplex": "FDD", "name": "850 MHz", "default_bw": 10,
        "tdd_config": None
    },
    "n7": {
        "dl_low": 2620, "dl_high": 2690, "ul_low": 2500, "ul_high": 2570,
        "duplex": "FDD", "name": "2600 MHz", "default_bw": 20,
        "tdd_config": None
    },
    "n8": {
        "dl_low": 925, "dl_high": 960, "ul_low": 880, "ul_high": 915,
        "duplex": "FDD", "name": "900 MHz", "default_bw": 10,
        "tdd_config": None
    },
    "n20": {
        "dl_low": 791, "dl_high": 821, "ul_low": 832, "ul_high": 862,
        "duplex": "FDD", "name": "800 MHz", "default_bw": 10,
        "tdd_config": None
    },
    "n28": {
        "dl_low": 758, "dl_high": 803, "ul_low": 703, "ul_high": 748,
        "duplex": "FDD", "name": "700 MHz", "default_bw": 20,
        "tdd_config": None
    },
    "n71": {
        "dl_low": 617, "dl_high": 652, "ul_low": 663, "ul_high": 698,
        "duplex": "FDD", "name": "600 MHz", "default_bw": 20,
        "tdd_config": None
    },

    # 1-3 GHz TDD bands
    "n34": {
        "dl_low": 2010, "dl_high": 2025, "ul_low": 2010, "ul_high": 2025,
        "duplex": "TDD", "name": "TD-SCDMA A", "default_bw": 15,
        "tdd_config": "2:2"  # DL:UL ratio
    },
    "n38": {
        "dl_low": 2570, "dl_high": 2620, "ul_low": 2570, "ul_high": 2620,
        "duplex": "TDD", "name": "2600 MHz TDD", "default_bw": 20,
        "tdd_config": "3:1"
    },
    "n39": {
        "dl_low": 1880, "dl_high": 1920, "ul_low": 1880, "ul_high": 1920,
        "duplex": "TDD", "name": "1900 MHz TDD", "default_bw": 20,
        "tdd_config": "2:2"
    },
    "n40": {
        "dl_low": 2300, "dl_high": 2400, "ul_low": 2300, "ul_high": 2400,
        "duplex": "TDD", "name": "2300 MHz TDD", "default_bw": 20,
        "tdd_config": "3:1"
    },
    "n41": {
        "dl_low": 2496, "dl_high": 2690, "ul_low": 2496, "ul_high": 2690,
        "duplex": "TDD", "name": "2.5 GHz (Sprint)", "default_bw": 20,
        "tdd_config": "3:1"
    },
    "n50": {
        "dl_low": 1432, "dl_high": 1517, "ul_low": 1432, "ul_high": 1517,
        "duplex": "TDD", "name": "1500 MHz L-band", "default_bw": 20,
        "tdd_config": "2:2"
    },

    # 3-6 GHz C-band (主力5G频段)
    "n77": {
        "dl_low": 3300, "dl_high": 4200, "ul_low": 3300, "ul_high": 4200,
        "duplex": "TDD", "name": "C-band (3.3-4.2 GHz)", "default_bw": 100,
        "tdd_config": "3:1"
    },
    "n78": {
        "dl_low": 3300, "dl_high": 3800, "ul_low": 3300, "ul_high": 3800,
        "duplex": "TDD", "name": "C-band (3.3-3.8 GHz)", "default_bw": 100,
        "tdd_config": "3:1"
    },
    "n79": {
        "dl_low": 4400, "dl_high": 5000, "ul_low": 4400, "ul_high": 5000,
        "duplex": "TDD", "name": "C-band (4.4-5.0 GHz)", "default_bw": 100,
        "tdd_config": "3:1"
    },

    # SUL (Supplementary Uplink) bands
    "n80": {
        "dl_low": None, "dl_high": None, "ul_low": 1710, "ul_high": 1785,
        "duplex": "SUL", "name": "1800 MHz SUL", "default_bw": 20,
        "tdd_config": None
    },
    "n81": {
        "dl_low": None, "dl_high": None, "ul_low": 880, "ul_high": 915,
        "duplex": "SUL", "name": "900 MHz SUL", "default_bw": 10,
        "tdd_config": None
    },
    "n82": {
        "dl_low": None, "dl_high": None, "ul_low": 832, "ul_high": 862,
        "duplex": "SUL", "name": "800 MHz SUL", "default_bw": 10,
        "tdd_config": None
    },
    "n83": {
        "dl_low": None, "dl_high": None, "ul_low": 703, "ul_high": 748,
        "duplex": "SUL", "name": "700 MHz SUL", "default_bw": 20,
        "tdd_config": None
    },
    "n95": {
        "dl_low": None, "dl_high": None, "ul_low": 2010, "ul_high": 2025,
        "duplex": "SUL", "name": "TD-SCDMA A SUL", "default_bw": 15,
        "tdd_config": None
    },
    "n98": {
        "dl_low": None, "dl_high": None, "ul_low": 1880, "ul_high": 1920,
        "duplex": "SUL", "name": "1900 MHz SUL", "default_bw": 20,
        "tdd_config": None
    },
}


# ============================================================
# TDD Slot Configuration Definitions
# ============================================================
# Format: config_name: {"dl_ratio": float, "ul_ratio": float, "special_slot": str, "gap_symbols": int}
# Based on 3GPP TS 38.213 Table 11.1.1-1

TDD_SLOT_CONFIGS = {
    # Name: (DL slots, UL slots, special slot position, gap symbols in special slot)
    "DDDSU (4:1)": {
        "dl_slots": 7, "ul_slots": 2, "special_slot": "D",
        "gap_symbols": 6,  # 10D:2G:2U in special slot
        "dl_ratio": 0.79, "ul_ratio": 0.21,
        "pattern": "DDDDDDDSUU"  # 10 slots per frame
    },
    "DDSU (3:1)": {
        "dl_slots": 6, "ul_slots": 3, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.68, "ul_ratio": 0.32,
        "pattern": "DDDDDSUUUU"
    },
    "DSU (2:1)": {
        "dl_slots": 4, "ul_slots": 4, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.53, "ul_ratio": 0.47,
        "pattern": "DDDSUUUUUU"
    },
    "DDDDDDDSUU (7:2:1)": {
        "dl_slots": 7, "ul_slots": 2, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.82, "ul_ratio": 0.18,
        "pattern": "DDDDDDDSUU"
    },
    "DDDDDSUUUU (6:3:1)": {
        "dl_slots": 6, "ul_slots": 3, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.71, "ul_ratio": 0.29,
        "pattern": "DDDDDSUUUU"
    },
    "DDDSUUUUUU (5:4:1)": {
        "dl_slots": 5, "ul_slots": 4, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.61, "ul_ratio": 0.39,
        "pattern": "DDDSUUUUUU"
    },
    "2.5ms DDDSU": {
        "dl_slots": 3, "ul_slots": 1, "special_slot": "D",
        "gap_symbols": 10,
        "dl_ratio": 0.75, "ul_ratio": 0.25,
        "pattern": "DDDSU"  # 2.5ms periodicity
    },
    "2.5ms DDSU": {
        "dl_slots": 2, "ul_slots": 1, "special_slot": "D",
        "gap_symbols": 10,
        "dl_ratio": 0.60, "ul_ratio": 0.40,
        "pattern": "DDSU"
    },
    "5ms DDDSUDDSUU": {
        "dl_slots": 6, "ul_slots": 3, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.68, "ul_ratio": 0.32,
        "pattern": "DDDSUDDSUU"
    },
    "FDD (1:1)": {
        "dl_slots": 5, "ul_slots": 5, "special_slot": None,
        "gap_symbols": 0,
        "dl_ratio": 0.50, "ul_ratio": 0.50,
        "pattern": "Full Duplex"
    },
    # China-specific TDD configs for n41(2.6G) and n79(4.9G)
    "DDDSU (8:2)": {
        "dl_slots": 8, "ul_slots": 2, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.82, "ul_ratio": 0.18,
        "pattern": "DDDDDDDDSUU"
    },
    "DDSU (7:3)": {
        "dl_slots": 7, "ul_slots": 3, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.75, "ul_ratio": 0.25,
        "pattern": "DDDDDDDSUUU"
    },
    "DSUU (5:5) 3:2": {
        "dl_slots": 6, "ul_slots": 4, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.60, "ul_ratio": 0.40,
        "pattern": "DDDDDSUUUUU"
    },
    "DSUU (4:6) 2:3": {
        "dl_slots": 4, "ul_slots": 6, "special_slot": "D",
        "gap_symbols": 6,
        "dl_ratio": 0.40, "ul_ratio": 0.60,
        "pattern": "DDDSUUUUUUU"
    },
    # SUL - Supplementary Uplink (all uplink)
    "SUL Only (Full UL)": {
        "dl_slots": 0, "ul_slots": 10, "special_slot": None,
        "gap_symbols": 0,
        "dl_ratio": 0.0, "ul_ratio": 1.0,
        "pattern": "UUUUUUUUUU"
    },
}


# ============================================================
# 3GPP TR 38.901 Channel Model Parameters
# ============================================================

CHANNEL_MODELS = {
    "UMa (Urban Macro)": {
        "key": "UMa",
        "description": "Urban Macro cell, BS above rooftop, 0.5-100 GHz",
        "h_bs_default": 25,      # m
        "h_ue_default": 1.5,     # m
        "d_min": 10,             # m
        "d_max": 5000,           # m
        "sf_los": 4.0,           # dB
        "sf_nlos": 6.0,          # dB
        "los_prob_formula": "uma",
        "applicability": "Urban macro cellular",
    },
    "UMi (Urban Micro)": {
        "key": "UMi",
        "description": "Urban Micro cell, street canyon, BS below rooftop, 0.5-100 GHz",
        "h_bs_default": 10,      # m
        "h_ue_default": 1.5,     # m
        "d_min": 10,             # m
        "d_max": 5000,           # m
        "sf_los": 4.0,           # dB
        "sf_nlos": 7.82,         # dB
        "los_prob_formula": "umi",
        "applicability": "Urban micro cellular / Dense urban",
    },
    "RMa (Rural Macro)": {
        "key": "RMa",
        "description": "Rural Macro cell, 0.5-30 GHz",
        "h_bs_default": 35,      # m
        "h_ue_default": 1.5,     # m
        "d_min": 10,             # m
        "d_max": 10000,          # m
        "sf_los": 4.0,           # dB
        "sf_nlos": 8.0,          # dB
        "los_prob_formula": "rma",
        "applicability": "Rural / Highway",
    },
    "InH (Indoor Hotspot)": {
        "key": "InH",
        "description": "Indoor Hotspot, 0.5-100 GHz",
        "h_bs_default": 3,       # m (ceiling mounted)
        "h_ue_default": 1.5,     # m
        "d_min": 1,              # m
        "d_max": 150,            # m
        "sf_los": 3.0,           # dB
        "sf_nlos": 8.03,         # dB
        "los_prob_formula": "inh",
        "applicability": "Indoor office / shopping mall",
    },
    "Highway (RMa LOS)": {
        "key": "RMa_LOS",
        "description": "Highway scenario, predominantly LOS, based on RMa",
        "h_bs_default": 35,      # m
        "h_ue_default": 1.5,     # m
        "d_min": 10,             # m
        "d_max": 10000,          # m
        "sf_los": 4.0,           # dB
        "sf_nlos": 8.0,          # dB
        "los_prob_formula": "rma",  # Highway uses RMa with forced LOS
        "applicability": "Highway coverage",
        "force_los": True,
    },
}


# ============================================================
# Default Path Loss Formula Templates (for custom formula input)
# ============================================================

DEFAULT_PL_FORMULAS = {
    "UMa": {
        "name": "3GPP UMa Path Loss",
        "formula": "uma_pathloss(d, fc, h_bs, h_ue)",
        "description": "3GPP TR 38.901 UMa model: LOS/NLOS with breakpoint",
        "editable": False,
    },
    "UMi": {
        "name": "3GPP UMi Path Loss",
        "formula": "umi_pathloss(d, fc, h_bs, h_ue)",
        "description": "3GPP TR 38.901 UMi model: LOS/NLOS with breakpoint",
        "editable": False,
    },
    "RMa": {
        "name": "3GPP RMa Path Loss",
        "formula": "rma_pathloss(d, fc, h_bs, h_ue)",
        "description": "3GPP TR 38.901 RMa model: LOS/NLOS rural",
        "editable": False,
    },
    "InH": {
        "name": "3GPP InH Path Loss",
        "formula": "inh_pathloss(d, fc, h_bs, h_ue)",
        "description": "3GPP TR 38.901 InH model: LOS/NLOS indoor",
        "editable": False,
    },
    "Custom": {
        "name": "Custom Formula",
        "formula": "28.0 + 22.0*log10(d) + 20.0*log10(fc)",
        "description": "User-defined path loss formula. Available variables: d (m), fc (GHz), h_bs (m), h_ue (m)",
        "editable": True,
    },
}


# ============================================================
# MCS Table for Throughput Calculation
# ============================================================
# Based on 3GPP TS 38.214 Table 5.1.3.1-1/2 (QPSK to 256QAM)
# Format: mcs_index: {"mod": str, "rate": float, "spectral_efficiency": float, "sinr_req": float}

MCS_TABLE = {
    # MCS 0-9: QPSK
    0:  {"mod": "QPSK", "rate": 120.0/1024,  "se": 0.2344, "sinr_req": -6.5},
    1:  {"mod": "QPSK", "rate": 157.0/1024,  "se": 0.3066, "sinr_req": -5.0},
    2:  {"mod": "QPSK", "rate": 193.0/1024,  "se": 0.3770, "sinr_req": -3.5},
    3:  {"mod": "QPSK", "rate": 251.0/1024,  "se": 0.4902, "sinr_req": -2.0},
    4:  {"mod": "QPSK", "rate": 308.0/1024,  "se": 0.6016, "sinr_req": -0.5},
    5:  {"mod": "QPSK", "rate": 379.0/1024,  "se": 0.7402, "sinr_req": 1.0},
    6:  {"mod": "QPSK", "rate": 449.0/1024,  "se": 0.8770, "sinr_req": 2.5},
    7:  {"mod": "QPSK", "rate": 526.0/1024,  "se": 1.0273, "sinr_req": 4.0},
    8:  {"mod": "QPSK", "rate": 602.0/1024,  "se": 1.1758, "sinr_req": 5.5},
    9:  {"mod": "QPSK", "rate": 679.0/1024,  "se": 1.3262, "sinr_req": 7.0},
    # MCS 10-16: 16QAM
    10: {"mod": "16QAM", "rate": 340.0/1024,  "se": 1.3281, "sinr_req": 7.5},
    11: {"mod": "16QAM", "rate": 378.0/1024,  "se": 1.4766, "sinr_req": 9.0},
    12: {"mod": "16QAM", "rate": 434.0/1024,  "se": 1.6953, "sinr_req": 10.5},
    13: {"mod": "16QAM", "rate": 490.0/1024,  "se": 1.9141, "sinr_req": 12.0},
    14: {"mod": "16QAM", "rate": 553.0/1024,  "se": 2.1602, "sinr_req": 13.5},
    15: {"mod": "16QAM", "rate": 616.0/1024,  "se": 2.4063, "sinr_req": 15.0},
    16: {"mod": "16QAM", "rate": 658.0/1024,  "se": 2.5703, "sinr_req": 16.0},
    # MCS 17-23: 64QAM
    17: {"mod": "64QAM", "rate": 438.0/1024,  "se": 2.5664, "sinr_req": 16.5},
    18: {"mod": "64QAM", "rate": 466.0/1024,  "se": 2.7305, "sinr_req": 18.0},
    19: {"mod": "64QAM", "rate": 517.0/1024,  "se": 3.0293, "sinr_req": 19.5},
    20: {"mod": "64QAM", "rate": 567.0/1024,  "se": 3.3223, "sinr_req": 21.0},
    21: {"mod": "64QAM", "rate": 616.0/1024,  "se": 3.6094, "sinr_req": 22.5},
    22: {"mod": "64QAM", "rate": 666.0/1024,  "se": 3.9023, "sinr_req": 24.0},
    23: {"mod": "64QAM", "rate": 719.0/1024,  "se": 4.2129, "sinr_req": 25.5},
    # MCS 24-27: 256QAM
    24: {"mod": "256QAM", "rate": 466.0/1024, "se": 3.6094, "sinr_req": 23.0},
    25: {"mod": "256QAM", "rate": 517.0/1024, "se": 4.0078, "sinr_req": 24.5},
    26: {"mod": "256QAM", "rate": 567.0/1024, "se": 4.3945, "sinr_req": 26.0},
    27: {"mod": "256QAM", "rate": 616.0/1024, "se": 4.7734, "sinr_req": 28.0},
}


# ============================================================
# NR Bandwidth Configuration (PRB count per bandwidth and SCS)
# ============================================================

NR_BANDWIDTHS = {
    # SCS 15kHz
    "15kHz": {
        5: 25, 10: 52, 15: 79, 20: 106, 25: 133, 30: 160, 40: 216, 50: 270,
    },
    # SCS 30kHz
    "30kHz": {
        5: 11, 10: 24, 15: 38, 20: 51, 25: 65, 30: 78, 40: 106, 50: 133,
        60: 162, 70: 189, 80: 217, 90: 245, 100: 273,
    },
    # SCS 60kHz
    "60kHz": {
        10: 11, 15: 18, 20: 24, 25: 31, 30: 38, 40: 51, 50: 65, 60: 79,
        70: 93, 80: 107, 90: 121, 100: 135,
    },
}


# ============================================================
# Penetration Loss Models (3GPP TR 38.901 Section 7.4.3)
# ============================================================

PENETRATION_LOSS = {
    "None": 0,
    "Low-loss building (3.5GHz)": 5,
    "Typical building (3.5GHz)": 15,
    "High-loss building (3.5GHz)": 25,
    "Indoor deep (3.5GHz)": 35,
    "Car penetration": 9,
    "Train penetration": 15,
    "Low-loss (sub-1GHz)": 3,
    "Typical (sub-1GHz)": 8,
    "Custom": None,  # Will use custom value
}


# ============================================================
# Default Application Parameters
# ============================================================

DEFAULT_PARAMS = {
    "direction": "Downlink",
    "band": "n78",
    "bandwidth": 100,        # MHz
    "scs": "30kHz",
    "channel_model": "UMa (Urban Macro)",
    "h_bs": 25,              # m
    "h_ue": 1.5,             # m
    "tx_power": 46,          # dBm (gNB total)
    "ue_tx_power": 23,       # dBm (UE)
    "tx_ant_gain": 18,       # dBi (gNB)
    "rx_ant_gain": 0,        # dBi (UE)
    "ue_tx_ant_gain": 0,     # dBi (UE tx)
    "ue_rx_ant_gain": 18,    # dBi (gNB rx)
    "cable_loss": 3,         # dB
    "body_loss": 0,          # dB
    "penetration_loss": 0,   # dB
    "noise_figure_dl": 7,    # dB (UE)
    "noise_figure_ul": 5,    # dB (gNB)
    "interference_margin": 3, # dB
    "shadow_fading_margin": 8,  # dB
    "ho_gain_sf": 0,         # dB (handover gain to shadow fading)
    "mimo_streams_dl": 4,    # layers
    "mimo_streams_ul": 2,    # layers
    "target_distance": 500,  # m
    "target_rate": 100,      # Mbps
    "temperature": 290,      # K
    # Uplink RB allocation & Shannon model parameters
    "ul_rb_strategy": "Auto",       # "Auto" or "Fixed"
    "ul_rb_count": 0,               # 0 means use all available RBs (for Fixed mode)
    "beta_factor": 0.8,             # Spectral efficiency discount factor (0~1)
}


# ============================================================
# Application Paths and Resources
# ============================================================

import os
import sys


def _resolve_base_dir():
    """Resolve application base directory, supporting both normal Python and PyInstaller frozen builds."""
    if getattr(sys, "frozen", False):
        # PyInstaller (onefile or onedir): resources are unpacked next to sys.executable / sys._MEIPASS
        if hasattr(sys, "_MEIPASS"):
            return sys._MEIPASS
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = _resolve_base_dir()
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
PAIMON_IMAGE_PATH = os.path.join(ASSETS_DIR, "paimon.png")
ICON_PATH = os.path.join(ASSETS_DIR, "icon.ico")

# Create assets directory if not exists (only needed in non-frozen dev mode)
os.makedirs(ASSETS_DIR, exist_ok=True)
