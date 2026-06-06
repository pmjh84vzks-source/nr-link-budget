"""
link_budget_calc.py - 5G NR Link Budget Core Calculation Engine
Implements 3GPP TR 38.901 path loss models and link budget calculations.
"""

import math
import numpy as np
from config import (
    NR_BANDS, TDD_SLOT_CONFIGS, CHANNEL_MODELS, MCS_TABLE,
    NR_BANDWIDTHS, DEFAULT_PARAMS
)

# ============================================================
# Physical Constants
# ============================================================

BOLTZMANN = 1.380649e-23  # J/K
SPEED_OF_LIGHT = 299792458  # m/s


# ============================================================
# 3GPP TR 38.901 Path Loss Models
# ============================================================

def calculate_3d_distance(d2d, h_bs, h_ue):
    """Calculate 3D distance from 2D distance and heights."""
    return math.sqrt(d2d**2 + (h_bs - h_ue)**2)


def calculate_breakpoint(fc_ghz, h_bs, h_ue):
    """Calculate breakpoint distance d_BP for UMa/UMi models."""
    fc_hz = fc_ghz * 1e9
    return 4 * h_bs * h_ue * fc_hz / SPEED_OF_LIGHT


def pathloss_uma(d, fc, h_bs, h_ue):
    """
    3GPP TR 38.901 UMa Path Loss Model.
    d: 2D distance in meters
    fc: frequency in GHz
    h_bs: BS height in meters
    h_ue: UE height in meters
    Returns: path loss in dB
    """
    d3d = calculate_3d_distance(d, h_bs, h_ue)
    d_bp = calculate_breakpoint(fc, h_bs, h_ue)

    # LOS path loss
    if d <= d_bp:
        pl_los = 28.0 + 22.0 * math.log10(d3d) + 20.0 * math.log10(fc)
    else:
        pl_los = (28.0 + 40.0 * math.log10(d3d) + 20.0 * math.log10(fc)
                  - 9.0 * math.log10(d_bp**2 + (h_bs - h_ue)**2))

    # NLOS path loss
    pl_nlos = (13.54 + 39.08 * math.log10(d3d) + 20.0 * math.log10(fc)
               - 0.6 * (h_ue - 1.5))

    # Take max of LOS and NLOS
    pl = max(pl_los, pl_nlos)
    return pl


def pathloss_umi(d, fc, h_bs, h_ue):
    """
    3GPP TR 38.901 UMi Path Loss Model.
    d: 2D distance in meters
    fc: frequency in GHz
    h_bs: BS height in meters
    h_ue: UE height in meters
    Returns: path loss in dB
    """
    d3d = calculate_3d_distance(d, h_bs, h_ue)
    d_bp = calculate_breakpoint(fc, h_bs, h_ue)

    # LOS path loss
    if d <= d_bp:
        pl_los = 32.4 + 21.0 * math.log10(d3d) + 20.0 * math.log10(fc)
    else:
        pl_los = (32.4 + 40.0 * math.log10(d3d) + 20.0 * math.log10(fc)
                  - 9.5 * math.log10(d_bp**2 + (h_bs - h_ue)**2))

    # NLOS path loss
    pl_nlos = (22.4 + 35.3 * math.log10(d3d) + 21.3 * math.log10(fc)
               - 0.3 * (h_ue - 1.5))

    # Take max of LOS and NLOS
    pl = max(pl_los, pl_nlos)
    return pl


def pathloss_rma(d, fc, h_bs, h_ue):
    """
    3GPP TR 38.901 RMa Path Loss Model.
    d: 2D distance in meters
    fc: frequency in GHz
    h_bs: BS height in meters
    h_ue: UE height in meters
    Returns: path loss in dB
    """
    d3d = calculate_3d_distance(d, h_bs, h_ue)
    h = 5.0  # average building height, default
    W = 20.0  # average street width, default

    # LOS breakpoint
    d_bp = (2 * math.pi * h_bs * h_ue * fc * 1e9 / SPEED_OF_LIGHT
            * math.exp(0.6))  # approximate

    # LOS path loss
    if d <= 10:
        pl_los = 0  # undefined for d < 10m
    elif d <= d_bp:
        pl_los = (20.0 * math.log10(40.0 * math.pi * d3d * fc / 3.0)
                  + min(0.03 * h**1.72, 10.0) * math.log10(d3d)
                  - min(0.044 * h**1.72, 14.77)
                  + 0.002 * math.log10(h) * d3d)
    else:
        pl_los_bp = (20.0 * math.log10(40.0 * math.pi * d_bp * fc / 3.0)
                     + min(0.03 * h**1.72, 10.0) * math.log10(d_bp)
                     - min(0.044 * h**1.72, 14.77)
                     + 0.002 * math.log10(h) * d_bp)
        pl_los = pl_los_bp + 40.0 * math.log10(d3d / d_bp)

    # NLOS path loss
    if d <= 10:
        pl_nlos = 0
    else:
        pl_nlos = (161.04 - 7.1 * math.log10(W) + 7.5 * math.log10(h)
                   - (24.37 - 3.7 * ((h / h_bs)**2)) * math.log10(h_bs)
                   + (43.42 - 3.1 * math.log10(h_bs)) * (math.log10(d3d) - 3.0)
                   + 20.0 * math.log10(fc)
                   - (3.2 * (math.log10(11.75 * h_ue))**2 - 4.97))

    if pl_los == 0:
        return pl_nlos
    if pl_nlos == 0:
        return pl_los

    # Take max
    pl = max(pl_los, pl_nlos)
    return pl


def pathloss_inh(d, fc, h_bs, h_ue):
    """
    3GPP TR 38.901 InH Path Loss Model.
    d: 2D distance in meters
    fc: frequency in GHz
    h_bs: BS height in meters
    h_ue: UE height in meters
    Returns: path loss in dB
    """
    d3d = calculate_3d_distance(d, h_bs, h_ue)
    d_bp = 4.0  # m, breakpoint for InH

    # LOS path loss
    if d <= d_bp:
        pl_los = 32.4 + 17.3 * math.log10(d3d) + 20.0 * math.log10(fc)
    else:
        pl_los_bp = 32.4 + 17.3 * math.log10(d_bp) + 20.0 * math.log10(fc)
        pl_los = pl_los_bp + 40.0 * math.log10(d3d / d_bp)

    # NLOS path loss
    pl_nlos = 17.3 + 38.3 * math.log10(d3d) + 24.9 * math.log10(fc)

    # Take max
    pl = max(pl_los, pl_nlos)
    return pl


def evaluate_custom_formula(formula_str, d, fc, h_bs, h_ue):
    """
    Evaluate a custom path loss formula string.
    Available variables: d (m), fc (GHz), h_bs (m), h_ue (m)
    Available functions: log10, log, sqrt, exp, pow, pi, sin, cos, tan, abs
    """
    # Create safe namespace with only allowed functions
    safe_dict = {
        'log10': math.log10,
        'log': math.log,
        'ln': math.log,
        'sqrt': math.sqrt,
        'exp': math.exp,
        'pow': math.pow,
        'pi': math.pi,
        'sin': math.sin,
        'cos': math.cos,
        'tan': math.tan,
        'abs': abs,
        'd': d,
        'fc': fc,
        'h_bs': h_bs,
        'h_ue': h_ue,
    }

    try:
        result = eval(formula_str, {"__builtins__": {}}, safe_dict)
        return float(result)
    except Exception as e:
        raise ValueError(f"Invalid formula: {str(e)}")


def get_pathloss(channel_model_key, d, fc, h_bs, h_ue, custom_formula=None):
    """
    Get path loss for a given channel model.
    channel_model_key: 'UMa', 'UMi', 'RMa', 'InH', 'RMa_LOS', or 'Custom'
    """
    if channel_model_key == "UMa":
        return pathloss_uma(d, fc, h_bs, h_ue)
    elif channel_model_key == "UMi":
        return pathloss_umi(d, fc, h_bs, h_ue)
    elif channel_model_key == "RMa":
        return pathloss_rma(d, fc, h_bs, h_ue)
    elif channel_model_key == "InH":
        return pathloss_inh(d, fc, h_bs, h_ue)
    elif channel_model_key == "RMa_LOS":
        # Highway: use RMa but force LOS-like behavior
        # Use RMa LOS formula directly
        d3d = calculate_3d_distance(d, h_bs, h_ue)
        if d <= 10:
            return pathloss_rma(d, fc, h_bs, h_ue)
        h = 5.0
        W = 20.0
        pl = (20.0 * math.log10(40.0 * math.pi * d3d * fc / 3.0)
              + min(0.03 * h**1.72, 10.0) * math.log10(d3d)
              - min(0.044 * h**1.72, 14.77)
              + 0.002 * math.log10(h) * d3d)
        return pl
    elif channel_model_key == "Custom" and custom_formula:
        return evaluate_custom_formula(custom_formula, d, fc, h_bs, h_ue)
    else:
        raise ValueError(f"Unknown channel model: {channel_model_key}")


# ============================================================
# Link Budget Calculation
# ============================================================

def calculate_thermal_noise(bw_mhz, temperature_k=290):
    """Calculate thermal noise power in dBm."""
    bw_hz = bw_mhz * 1e6
    noise_power_w = BOLTZMANN * temperature_k * bw_hz
    noise_power_dbm = 10.0 * math.log10(noise_power_w * 1000.0)
    return noise_power_dbm


def calculate_sinr(rx_power_dbm, noise_figure_db, thermal_noise_dbm, interference_margin_db):
    """Calculate SINR in dB."""
    noise_floor = thermal_noise_dbm + noise_figure_db
    # SINR = Rx Power - (Noise Floor + Interference Margin)
    sinr = rx_power_dbm - noise_floor - interference_margin_db
    return sinr


def select_mcs(sinr_db):
    """
    Select MCS based on SINR using 3GPP TS 38.214 MCS table.
    Returns: (mcs_index, modulation, spectral_efficiency, sinr_required)
    """
    best_mcs = 0
    for mcs_idx in sorted(MCS_TABLE.keys()):
        mcs_info = MCS_TABLE[mcs_idx]
        if sinr_db >= mcs_info["sinr_req"]:
            best_mcs = mcs_idx
        else:
            break

    mcs = MCS_TABLE[best_mcs]
    return best_mcs, mcs["mod"], mcs["se"], mcs["sinr_req"]


def calculate_throughput(se, bw_mhz, mimo_streams, direction, tdd_config="FDD (1:1)"):
    """
    Calculate throughput in Mbps.
    se: spectral efficiency (bps/Hz)
    bw_mhz: bandwidth in MHz
    mimo_streams: number of MIMO layers
    direction: 'Downlink' or 'Uplink'
    tdd_config: TDD slot configuration name
    """
    # Raw peak rate = SE * BW * MIMO streams
    peak_rate = se * bw_mhz * mimo_streams  # Mbps

    # Apply TDD ratio
    if tdd_config in TDD_SLOT_CONFIGS:
        config = TDD_SLOT_CONFIGS[tdd_config]
        if direction == "Downlink":
            ratio = config["dl_ratio"]
        else:
            ratio = config["ul_ratio"]
    else:
        ratio = 0.5  # default

    # Apply ~75% overhead factor for control/signaling
    overhead_factor = 0.75

    throughput = peak_rate * ratio * overhead_factor
    return throughput


def scs_to_hz(scs_str):
    """Convert SCS string to Hz."""
    mapping = {"15kHz": 15000, "30kHz": 30000, "60kHz": 60000}
    return mapping.get(scs_str, 30000)


def estimate_mcs_from_se(se):
    """
    Estimate MCS index from spectral efficiency.
    Returns: (mcs_index, modulation)
    """
    best_mcs = 0
    best_mod = "QPSK"
    for mcs_idx in sorted(MCS_TABLE.keys()):
        mcs = MCS_TABLE[mcs_idx]
        if se >= mcs["se"]:
            best_mcs = mcs_idx
            best_mod = mcs["mod"]
        else:
            break
    return best_mcs, best_mod


def calculate_ul_per_rb(power_per_rb_dbm, tx_ant_gain_db, cable_loss_db,
                         path_loss_db, other_losses_db, rx_ant_gain_db,
                         noise_figure_db, scs_hz, interference_margin_db, beta):
    """
    Calculate per-RB SINR and SE for uplink using modified Shannon formula.
    Returns: (sinr_db, se)
    """
    # Per-RB received power
    rx_power_per_rb = (power_per_rb_dbm + tx_ant_gain_db
                       - cable_loss_db - path_loss_db
                       - other_losses_db + rx_ant_gain_db)

    # Per-RB thermal noise: -174 dBm/Hz + 10*log10(12*SCS) + NF
    rb_bw_hz = 12.0 * scs_hz
    noise_per_rb_dbm = -174.0 + 10.0 * math.log10(rb_bw_hz) + noise_figure_db

    # Per-RB SINR
    sinr_per_rb = rx_power_per_rb - noise_per_rb_dbm - interference_margin_db

    # Modified Shannon: SE = beta * log2(1 + SINR_linear)
    sinr_linear = 10.0 ** (sinr_per_rb / 10.0)
    se = beta * math.log2(1.0 + sinr_linear)

    # Cap SE at reasonable maximum (256QAM ~ 5.5 bps/Hz with MIMO)
    se = min(se, 8.0)

    return sinr_per_rb, se


def calculate_ul_throughput(se, n_rb, scs_hz, tdd_ratio, overhead_factor=0.75):
    """
    Calculate uplink throughput from per-RB SE and RB count.
    throughput = SE * N_RB * RB_bandwidth_Hz / 1e6 * overhead * TDD_ratio
    """
    rb_bw_mhz = (12.0 * scs_hz) / 1e6  # RB bandwidth in MHz
    throughput = se * n_rb * rb_bw_mhz * tdd_ratio * overhead_factor
    return throughput


def optimize_ul_rb(tx_power_dbm, tx_ant_gain_db, cable_loss_db,
                    path_loss_db, other_losses_db, rx_ant_gain_db,
                    noise_figure_db, scs_hz, interference_margin_db,
                    beta, n_rb_max, tdd_ratio, overhead_factor=0.75):
    """
    Dual-factor optimization: find optimal RB allocation for max throughput.
    More RBs -> lower power per RB -> lower SINR -> lower SE
    Fewer RBs -> higher power per RB -> higher SINR -> higher SE, but fewer RBs
    Returns: (optimal_n_rb, max_throughput, optimal_sinr, optimal_se)
    """
    best_n_rb = 1
    best_throughput = 0.0
    best_sinr = -999.0
    best_se = 0.0

    # Store sweep results for potential plotting
    sweep_results = []

    for n_rb in range(1, n_rb_max + 1):
        # Power per RB
        power_per_rb = tx_power_dbm - 10.0 * math.log10(n_rb)

        # Per-RB SINR and SE
        sinr, se = calculate_ul_per_rb(
            power_per_rb, tx_ant_gain_db, cable_loss_db,
            path_loss_db, other_losses_db, rx_ant_gain_db,
            noise_figure_db, scs_hz, interference_margin_db, beta
        )

        # Throughput
        tp = calculate_ul_throughput(se, n_rb, scs_hz, tdd_ratio, overhead_factor)

        sweep_results.append({
            "n_rb": n_rb,
            "power_per_rb": power_per_rb,
            "sinr": sinr,
            "se": se,
            "throughput": tp
        })

        if tp > best_throughput:
            best_throughput = tp
            best_n_rb = n_rb
            best_sinr = sinr
            best_se = se

    return best_n_rb, best_throughput, best_sinr, best_se, sweep_results


def calculate_link_budget(params):
    """
    Main link budget calculation function.

    params: dict with keys:
        - direction: 'Downlink' or 'Uplink'
        - band: band name (e.g., 'n78')
        - bandwidth: bandwidth in MHz
        - scs: subcarrier spacing (e.g., '30kHz')
        - channel_model: channel model key
        - h_bs: BS height (m)
        - h_ue: UE height (m)
        - tx_power: transmit power (dBm)
        - tx_ant_gain: tx antenna gain (dBi)
        - rx_ant_gain: rx antenna gain (dBi)
        - cable_loss: cable/feed loss (dB)
        - body_loss: body penetration loss (dB)
        - penetration_loss: building penetration loss (dB)
        - noise_figure: receiver noise figure (dB)
        - interference_margin: interference margin (dB)
        - shadow_fading_margin: shadow fading margin (dB)
        - ho_gain_sf: handover gain to shadow fading (dB)
        - mimo_streams: number of MIMO streams
        - distance: target distance (m) - for rate calculation
        - target_rate: target rate (Mbps) - for distance calculation
        - custom_pl_formula: custom path loss formula string (optional)
        - tdd_config: TDD slot configuration name
        - temperature: temperature in K (default 290)
        - ul_rb_strategy: 'Auto' or 'Fixed' (uplink only)
        - ul_rb_count: fixed RB count (uplink only, 0=auto)
        - beta_factor: spectral efficiency discount factor (default 0.8)

    Returns: dict with calculation results
    """
    direction = params.get("direction", "Downlink")
    band = params.get("band", "n78")
    bw_mhz = float(params.get("bandwidth", 100))
    scs = params.get("scs", "30kHz")
    channel_model_key = CHANNEL_MODELS[params.get("channel_model", "UMa (Urban Macro)")]["key"]
    h_bs = float(params.get("h_bs", 25))
    h_ue = float(params.get("h_ue", 1.5))
    tdd_config = params.get("tdd_config", "FDD (1:1)")
    temperature = float(params.get("temperature", 290))

    # Get band info
    band_info = NR_BANDS.get(band, NR_BANDS["n78"])
    if band_info["duplex"] == "FDD":
        if direction == "Downlink":
            fc = (band_info["dl_low"] + band_info["dl_high"]) / 2 / 1000.0  # GHz
        else:
            fc = (band_info["ul_low"] + band_info["ul_high"]) / 2 / 1000.0  # GHz
    else:
        fc = (band_info["dl_low"] + band_info["dl_high"]) / 2 / 1000.0  # GHz

    # Get channel model info
    ch_info = CHANNEL_MODELS.get(params.get("channel_model", "UMa (Urban Macro)"), {})

    # Set TX/RX parameters based on direction
    if direction == "Downlink":
        tx_power = float(params.get("tx_power", 46))
        tx_ant_gain = float(params.get("tx_ant_gain", 18))
        rx_ant_gain = float(params.get("rx_ant_gain", 0))
        noise_figure = float(params.get("noise_figure_dl", 7))
    else:  # Uplink
        tx_power = float(params.get("ue_tx_power", 23))
        tx_ant_gain = float(params.get("ue_tx_ant_gain", 0))
        rx_ant_gain = float(params.get("ue_rx_ant_gain", 18))
        noise_figure = float(params.get("noise_figure_ul", 5))

    cable_loss = float(params.get("cable_loss", 3))
    body_loss = float(params.get("body_loss", 0))
    penetration_loss = float(params.get("penetration_loss", 0))
    interference_margin = float(params.get("interference_margin", 3))
    shadow_fading_margin = float(params.get("shadow_fading_margin", 8))
    ho_gain_sf = float(params.get("ho_gain_sf", 0))
    mimo_streams = int(params.get("mimo_streams_dl" if direction == "Downlink" else "mimo_streams_ul", 4))
    custom_formula = params.get("custom_pl_formula", None)

    # Calculate thermal noise
    thermal_noise = calculate_thermal_noise(bw_mhz, temperature)

    # Effective isotropic radiated power
    eirp = tx_power + tx_ant_gain - cable_loss

    # Total loss (excluding path loss)
    other_losses = body_loss + penetration_loss

    # Shadow fading effective margin
    effective_sf_margin = max(0, shadow_fading_margin - ho_gain_sf)

    # Total fixed margin
    total_margin = other_losses + interference_margin + effective_sf_margin

    # Calculate max allowable path loss (MAPL)
    noise_floor = thermal_noise + noise_figure
    # MAPL = EIRP + Rx Gain - Margins - Noise Floor - Minimum SINR
    # We'll iterate to find the actual SINR

    # Get PRB count
    prb_count = NR_BANDWIDTHS.get(scs, {}).get(int(bw_mhz), 273)

    result = {
        "band": band,
        "direction": direction,
        "frequency_ghz": fc,
        "bandwidth_mhz": bw_mhz,
        "channel_model": params.get("channel_model", "UMa (Urban Macro)"),
        "eirp_dbm": eirp,
        "thermal_noise_dbm": thermal_noise,
        "noise_floor_dbm": noise_floor,
        "other_losses_db": other_losses,
        "interference_margin_db": interference_margin,
        "shadow_fading_margin_db": effective_sf_margin,
        "total_margin_db": total_margin,
        "prb_count": prb_count,
        "mimo_streams": mimo_streams,
        "tdd_config": tdd_config,
    }

    # === Mode 1: Calculate Rate from Distance ===
    distance = params.get("distance", None)
    if distance is not None:
        distance = float(distance)
        # Calculate path loss
        pl = get_pathloss(channel_model_key, distance, fc, h_bs, h_ue, custom_formula)

        if direction == "Uplink":
            # ===== UPLINK: Modified Shannon Model with RB Optimization =====
            scs_hz = scs_to_hz(scs)
            beta = float(params.get("beta_factor", 0.8))
            ul_rb_strategy = params.get("ul_rb_strategy", "Auto")
            ul_rb_fixed = int(params.get("ul_rb_count", 0))

            # TDD ratio
            if tdd_config in TDD_SLOT_CONFIGS:
                ul_ratio = TDD_SLOT_CONFIGS[tdd_config]["ul_ratio"]
            else:
                ul_ratio = 0.5

            if ul_rb_strategy == "Fixed" and ul_rb_fixed > 0:
                # Fixed RB allocation
                n_rb = min(ul_rb_fixed, prb_count)
                power_per_rb = tx_power - 10.0 * math.log10(n_rb)
                sinr, se = calculate_ul_per_rb(
                    power_per_rb, tx_ant_gain, cable_loss,
                    pl, other_losses, rx_ant_gain,
                    noise_figure, scs_hz, interference_margin, beta
                )
                throughput = calculate_ul_throughput(se, n_rb, scs_hz, ul_ratio)
                sweep_results = []
            else:
                # Auto: dual-factor RB optimization
                n_rb, throughput, sinr, se, sweep_results = optimize_ul_rb(
                    tx_power, tx_ant_gain, cable_loss,
                    pl, other_losses, rx_ant_gain,
                    noise_figure, scs_hz, interference_margin,
                    beta, prb_count, ul_ratio
                )
                power_per_rb = tx_power - 10.0 * math.log10(n_rb)

            # Estimate MCS from SE for display
            mcs_idx, modulation = estimate_mcs_from_se(se)

            # Total received power (sum of all RBs, for reference)
            rx_power_total = (power_per_rb + tx_ant_gain
                              - cable_loss - pl - other_losses + rx_ant_gain)

            result["distance_m"] = distance
            result["path_loss_db"] = pl
            result["rx_power_dbm"] = rx_power_total
            result["sinr_db"] = sinr
            result["mcs_index"] = mcs_idx
            result["modulation"] = modulation
            result["spectral_efficiency"] = se
            result["throughput_mbps"] = throughput
            result["ul_n_rb"] = n_rb
            result["ul_n_rb_max"] = prb_count
            result["ul_power_per_rb_dbm"] = power_per_rb
            result["ul_beta"] = beta
            result["ul_strategy"] = ul_rb_strategy
            result["ul_sweep"] = sweep_results

        else:
            # ===== DOWNLINK: Original MCS Table Method =====
            # Received power
            rx_power = eirp - pl - total_margin + rx_ant_gain

            # SINR
            sinr = calculate_sinr(rx_power, noise_figure, thermal_noise, interference_margin)

            # MCS selection
            mcs_idx, modulation, se, sinr_req = select_mcs(sinr)

            # Throughput
            throughput = calculate_throughput(se, bw_mhz, mimo_streams, direction, tdd_config)

            result["distance_m"] = distance
            result["path_loss_db"] = pl
            result["rx_power_dbm"] = rx_power
            result["sinr_db"] = sinr
            result["mcs_index"] = mcs_idx
            result["modulation"] = modulation
            result["spectral_efficiency"] = se
            result["throughput_mbps"] = throughput
            result["sinr_required_db"] = sinr_req

    # === Mode 2: Calculate Distance from Rate ===
    target_rate = params.get("target_rate", None)
    if target_rate is not None:
        target_rate = float(target_rate)

        if direction == "Uplink":
            # ===== UPLINK: Modified Shannon Model Reverse Calculation =====
            scs_hz = scs_to_hz(scs)
            beta = float(params.get("beta_factor", 0.8))

            # TDD ratio
            if tdd_config in TDD_SLOT_CONFIGS:
                ul_ratio = TDD_SLOT_CONFIGS[tdd_config]["ul_ratio"]
            else:
                ul_ratio = 0.5

            # Numerical search: find max distance where max throughput >= target_rate
            # Use bisection on distance
            def max_tp_at_distance(d_test):
                """Calculate max achievable throughput at a given distance."""
                try:
                    pl_test = get_pathloss(channel_model_key, d_test, fc, h_bs, h_ue, custom_formula)
                except:
                    return 0.0
                _, tp_test, _, _, _ = optimize_ul_rb(
                    tx_power, tx_ant_gain, cable_loss,
                    pl_test, other_losses, rx_ant_gain,
                    noise_figure, scs_hz, interference_margin,
                    beta, prb_count, ul_ratio
                )
                return tp_test

            # Search range
            d_lo, d_hi = 1.0, 20000.0  # 1m to 20km

            # Check if target is achievable at minimum distance
            if max_tp_at_distance(d_lo) < target_rate:
                # Even at 1m can't meet target
                distance_found = d_lo
                max_tp = max_tp_at_distance(d_lo)
            else:
                # Expand upper bound if needed
                while max_tp_at_distance(d_hi) >= target_rate and d_hi < 100000:
                    d_hi *= 2
                # Bisection
                for _ in range(50):
                    d_mid = (d_lo + d_hi) / 2.0
                    if max_tp_at_distance(d_mid) >= target_rate:
                        d_lo = d_mid
                    else:
                        d_hi = d_mid
                distance_found = d_lo
                max_tp = max_tp_at_distance(distance_found)

            # Verify with full calculation at found distance
            pl_verify = get_pathloss(channel_model_key, distance_found, fc, h_bs, h_ue, custom_formula)
            n_rb_v, tp_v, sinr_v, se_v, _ = optimize_ul_rb(
                tx_power, tx_ant_gain, cable_loss,
                pl_verify, other_losses, rx_ant_gain,
                noise_figure, scs_hz, interference_margin,
                beta, prb_count, ul_ratio
            )
            power_per_rb_v = tx_power - 10.0 * math.log10(n_rb_v)
            rx_power_v = (power_per_rb_v + tx_ant_gain
                          - cable_loss - pl_verify - other_losses + rx_ant_gain)
            mcs_v, mod_v = estimate_mcs_from_se(se_v)

            # MAPL (for reference)
            mapl = tx_power + tx_ant_gain - cable_loss + rx_ant_gain - total_margin - (
                -174.0 + 10.0 * math.log10(12.0 * scs_hz) + noise_figure + interference_margin
            )

            result["target_rate_mbps"] = target_rate
            result["calculated_distance_m"] = distance_found
            result["mapl_db"] = mapl
            result["verify_path_loss_db"] = pl_verify
            result["verify_rx_power_dbm"] = rx_power_v
            result["verify_sinr_db"] = sinr_v
            result["verify_throughput_mbps"] = tp_v
            result["required_se"] = se_v
            result["required_mcs"] = mcs_v
            result["required_modulation"] = mod_v
            result["ul_n_rb"] = n_rb_v
            result["ul_n_rb_max"] = prb_count
            result["ul_power_per_rb_dbm"] = power_per_rb_v
            result["ul_beta"] = beta

        else:
            # ===== DOWNLINK: Original MCS Table Method =====
            # Find required SE
            required_se = None
            best_mcs = 0
            for mcs_idx in sorted(MCS_TABLE.keys()):
                mcs = MCS_TABLE[mcs_idx]
                # Check throughput with this MCS
                tp = calculate_throughput(mcs["se"], bw_mhz, mimo_streams, direction, tdd_config)
                if tp >= target_rate:
                    required_se = mcs["se"]
                    best_mcs = mcs_idx
                    break

            if required_se is None:
                # Use highest MCS
                best_mcs = max(MCS_TABLE.keys())
                required_se = MCS_TABLE[best_mcs]["se"]

            # Required SINR for this MCS
            required_sinr = MCS_TABLE[best_mcs]["sinr_req"]

            # Required received power
            required_rx_power = noise_floor + interference_margin + required_sinr

            # Max allowable path loss
            mapl = eirp + rx_ant_gain - total_margin - required_rx_power

            # Find distance that gives this path loss
            # Use numerical search
            distance_found = find_distance_for_mapl(
                channel_model_key, mapl, fc, h_bs, h_ue, custom_formula
            )

            # Verify: calculate actual values at this distance
            pl_verify = get_pathloss(channel_model_key, distance_found, fc, h_bs, h_ue, custom_formula)
            rx_power_verify = eirp - pl_verify - total_margin + rx_ant_gain
            sinr_verify = calculate_sinr(rx_power_verify, noise_figure, thermal_noise, interference_margin)
            tp_verify = calculate_throughput(required_se, bw_mhz, mimo_streams, direction, tdd_config)

            result["target_rate_mbps"] = target_rate
            result["required_se"] = required_se
            result["required_mcs"] = best_mcs
            result["required_modulation"] = MCS_TABLE[best_mcs]["mod"]
            result["required_sinr_db"] = required_sinr
            result["required_rx_power_dbm"] = required_rx_power
            result["mapl_db"] = mapl
            result["calculated_distance_m"] = distance_found
            result["verify_path_loss_db"] = pl_verify
            result["verify_rx_power_dbm"] = rx_power_verify
            result["verify_sinr_db"] = sinr_verify
            result["verify_throughput_mbps"] = tp_verify

    return result


def find_distance_for_mapl(channel_model_key, target_mapl, fc, h_bs, h_ue,
                           custom_formula=None, d_min=1, d_max=50000):
    """
    Find distance that gives target MAPL using numerical search (bisection).
    """
    def pl_at_distance(d):
        return get_pathloss(channel_model_key, d, fc, h_bs, h_ue, custom_formula)

    # Check if target is achievable
    pl_min = pl_at_distance(d_min)
    pl_max = pl_at_distance(d_max)

    if target_mapl < pl_min:
        return d_min
    if target_mapl > pl_max:
        return d_max

    # Bisection search
    lo, hi = d_min, d_max
    for _ in range(50):  # 50 iterations for precision
        mid = (lo + hi) / 2.0
        pl_mid = pl_at_distance(mid)
        if pl_mid < target_mapl:
            lo = mid
        else:
            hi = mid

    return (lo + hi) / 2.0


def calculate_batch(params_list):
    """
    Calculate link budget for a batch of parameter sets.
    params_list: list of parameter dicts
    Returns: list of result dicts
    """
    results = []
    for params in params_list:
        try:
            result = calculate_link_budget(params)
            results.append(result)
        except Exception as e:
            results.append({"error": str(e), "params": params})
    return results


def generate_batch_params(base_params, sweep_param, sweep_values):
    """
    Generate parameter list for batch calculation by sweeping one parameter.
    base_params: base parameter dict
    sweep_param: parameter name to sweep
    sweep_values: list of values
    """
    params_list = []
    for val in sweep_values:
        p = base_params.copy()
        p[sweep_param] = val
        params_list.append(p)
    return params_list
