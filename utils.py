"""
utils.py - Utility Functions for 5G NR Link Budget Calculator
Includes batch parameter parsing, input validation, and helper functions.
"""

import re
import numpy as np


# ============================================================
# Batch Input Parsing (MATLAB-style start:step:end)
# ============================================================

def parse_batch_input(input_str):
    """
    Parse batch input string in MATLAB-style syntax: start:step:end
    Also supports single values and comma-separated lists.

    Examples:
        "500" -> [500]
        "100:100:500" -> [100, 200, 300, 400, 500]
        "100:50:500" -> [100, 150, 200, 250, 300, 350, 400, 450, 500]
        "100, 200, 300, 400, 500" -> [100, 200, 300, 400, 500]
        "100:100:500, 600, 700" -> [100, 200, 300, 400, 500, 600, 700]

    Returns: list of float values
    Raises: ValueError if parsing fails
    """
    input_str = input_str.strip()
    if not input_str:
        raise ValueError("Empty input")

    # First, try to parse as a simple single value
    try:
        single_val = float(input_str)
        return [single_val]
    except ValueError:
        pass  # Not a single value, continue parsing

    # Check for comma-separated values first (may contain colon ranges)
    if ',' in input_str:
        parts = [p.strip() for p in input_str.split(',')]
        result = []
        for part in parts:
            if ':' in part:
                result.extend(_parse_colon_range(part))
            else:
                result.append(float(part))
        return result

    # Check for colon-separated range
    if ':' in input_str:
        return _parse_colon_range(input_str)

    # Try space-separated values
    parts = input_str.split()
    if len(parts) > 1:
        return [float(p) for p in parts]

    # If we get here, the input is invalid
    raise ValueError(
        f"Cannot parse input: '{input_str}'. "
        "Expected formats: single value (500), range (100:50:500), "
        "or comma-separated list (100, 200, 300)"
    )


def _parse_colon_range(range_str):
    """
    Parse a colon-separated range: start:step:end or start:end (default step=1)
    Returns: list of float values
    """
    range_str = range_str.strip()
    parts = [p.strip() for p in range_str.split(':')]

    if len(parts) == 2:
        # start:end format (default step = 1 or auto-detect)
        start = float(parts[0])
        end = float(parts[1])
        # Auto-detect reasonable step
        span = abs(end - start)
        if span >= 1000:
            step = 100
        elif span >= 100:
            step = 10
        elif span >= 10:
            step = 1
        else:
            step = 0.1
        return _generate_range(start, end, step)

    elif len(parts) == 3:
        # start:step:end format
        start = float(parts[0])
        step = float(parts[1])
        end = float(parts[2])
        if step == 0:
            raise ValueError("Step cannot be zero")
        return _generate_range(start, end, step)

    else:
        raise ValueError(
            f"Invalid range format: '{range_str}'. "
            "Use 'start:step:end' or 'start:end'"
        )


def _generate_range(start, end, step):
    """Generate a range of values from start to end with given step."""
    if step == 0:
        raise ValueError("Step cannot be zero")

    values = []
    current = start

    if step > 0:
        while current <= end + 1e-9:  # Small epsilon for float comparison
            values.append(float(current))
            current += step
    else:
        while current >= end - 1e-9:
            values.append(float(current))
            current += step

    if not values:
        raise ValueError(
            f"Range produces no values: start={start}, step={step}, end={end}"
        )

    return values


def validate_batch_size(values, max_size=1000):
    """
    Validate batch size and truncate if necessary.
    Returns: (validated_values, warning_message)
    """
    if len(values) > max_size:
        warning = (
            f"Warning: Input contains {len(values)} points (max {max_size}). "
            f"Using first {max_size} points."
        )
        return values[:max_size], warning
    return values, None


# ============================================================
# Input Validation Helpers
# ============================================================

def safe_float(value, default=0.0):
    """Safely convert value to float, returning default on error."""
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0):
    """Safely convert value to int, returning default on error."""
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


def format_number(value, decimals=2):
    """Format a number with given decimal places, removing trailing zeros."""
    if value is None:
        return "N/A"
    try:
        f = f"{value:.{decimals}f}"
        # Remove trailing zeros
        f = f.rstrip('0').rstrip('.') if '.' in f else f
        return f
    except (ValueError, TypeError):
        return str(value)


def format_db(value):
    """Format a dB value with 1 decimal place."""
    return format_number(value, 1)


def format_rate(value):
    """Format a rate value in Mbps with appropriate precision."""
    if value is None:
        return "N/A"
    if value >= 1000:
        return f"{value/1000:.2f} Gbps"
    elif value >= 1:
        return f"{value:.2f} Mbps"
    else:
        return f"{value*1000:.2f} kbps"


def format_distance(value):
    """Format a distance value with appropriate units."""
    if value is None:
        return "N/A"
    if value >= 1000:
        return f"{value/1000:.2f} km"
    else:
        return f"{value:.1f} m"


def clamp(value, min_val, max_val):
    """Clamp value to [min_val, max_val] range."""
    return max(min_val, min(max_val, value))


# ============================================================
# Frequency and Band Helpers
# ============================================================

def get_band_frequency_ghz(band_name, direction="Downlink"):
    """Get the center frequency of a band in GHz."""
    from config import NR_BANDS

    band = NR_BANDS.get(band_name)
    if not band:
        return 3.5  # default

    if band["duplex"] == "FDD":
        if direction == "Downlink":
            return (band["dl_low"] + band["dl_high"]) / 2000.0
        else:
            return (band["ul_low"] + band["ul_high"]) / 2000.0
    else:
        return (band["dl_low"] + band["dl_high"]) / 2000.0


def get_valid_tdd_configs(band_name):
    """Get valid TDD configurations for a given band."""
    from config import NR_BANDS, TDD_SLOT_CONFIGS

    band = NR_BANDS.get(band_name)
    if not band:
        return list(TDD_SLOT_CONFIGS.keys())

    duplex = band["duplex"]

    if duplex == "FDD":
        return ["FDD (1:1)"]
    elif duplex == "SUL":
        # SUL only has uplink
        return ["SUL Only"]
    else:
        # TDD - return all TDD configs
        return [k for k in TDD_SLOT_CONFIGS.keys()]


def is_tdd_band(band_name):
    """Check if a band is TDD."""
    from config import NR_BANDS
    band = NR_BANDS.get(band_name)
    return band and band["duplex"] == "TDD"


def is_fdd_band(band_name):
    """Check if a band is FDD."""
    from config import NR_BANDS
    band = NR_BANDS.get(band_name)
    return band and band["duplex"] == "FDD"


# ============================================================
# File Export Helpers
# ============================================================

def export_results_to_csv(results, filepath, config_params=None):
    """
    Export calculation results to CSV file, with embedded configuration parameters.
    config_params: optional dict of input parameters to include at top of file.
    """
    import csv

    if not results:
        return False

    try:
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)

            # ===== Write configuration header =====
            writer.writerow(["# =========================================="])
            writer.writerow(["# 5G NR Link Budget Calculator - Results Export"])
            writer.writerow(["# =========================================="])
            writer.writerow([])

            if config_params:
                writer.writerow(["# --- Configuration Parameters ---"])
                # Group parameters logically
                groups = {
                    "System": ["direction", "band", "bandwidth", "scs", "tdd_config"],
                    "Channel": ["channel_model", "h_bs", "h_ue"],
                    "RF": ["tx_power", "ue_tx_power", "tx_ant_gain", "rx_ant_gain",
                           "ue_tx_ant_gain", "ue_rx_ant_gain", "cable_loss"],
                    "Losses": ["body_loss", "penetration_loss", "noise_figure_dl",
                               "noise_figure_ul", "interference_margin",
                               "shadow_fading_margin", "ho_gain_sf"],
                    "MIMO": ["mimo_streams_dl", "mimo_streams_ul"],
                    "Uplink": ["ul_rb_strategy", "ul_rb_count", "beta_factor"],
                }
                for group_name, keys in groups.items():
                    group_items = []
                    for k in keys:
                        if k in config_params and config_params[k] is not None:
                            val = config_params[k]
                            if val != "" and val != 0:
                                group_items.append(f"{k}={val}")
                    if group_items:
                        writer.writerow([f"# [{group_name}]"] + group_items)
                writer.writerow([])

            # ===== Write results data =====
            # Collect all unique keys (excluding internal sweep data)
            all_keys = set()
            for r in results:
                if isinstance(r, dict) and "error" not in r:
                    for k in r.keys():
                        if k != "ul_sweep" and not k.startswith("_"):
                            all_keys.add(k)

            # Prioritize important keys first
            priority_keys = [
                "distance_m", "calculated_distance_m", "throughput_mbps",
                "verify_throughput_mbps", "path_loss_db", "rx_power_dbm",
                "sinr_db", "mcs_index", "modulation", "spectral_efficiency",
                "required_se", "ul_n_rb", "ul_power_per_rb_dbm",
                "ul_beta", "target_rate_mbps", "mapl_db",
            ]

            fieldnames = []
            for k in priority_keys:
                if k in all_keys:
                    fieldnames.append(k)
            for k in sorted(all_keys):
                if k not in fieldnames:
                    fieldnames.append(k)

            writer.writerow(["# --- Results ---"])
            data_writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            data_writer.writeheader()
            for r in results:
                if isinstance(r, dict) and "error" not in r:
                    data_writer.writerow(r)

        return True
    except Exception as e:
        print(f"Export error: {e}")
        import traceback
        traceback.print_exc()
        return False
