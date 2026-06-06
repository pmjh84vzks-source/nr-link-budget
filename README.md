# 5G NR Link Budget Calculator
## 旅行者の通信规划工具 (Genshin Impact Style)

![UI Preview](assets/ui_preview.png)

---

## 1. Project Structure

```
nr_link_budget/
|-- nr_link_budget.py          # Main application entry point
|-- config.py                   # NR band/channel model/MCS database
|-- link_budget_calc.py         # Core link budget calculation engine
|-- styles.py                   # Genshin Impact UI style definitions
|-- components.py               # Custom UI components (glass cards, gold buttons, etc.)
|-- plot_canvas.py              # Embedded matplotlib plotting
|-- utils.py                    # Utility functions (batch parsing, formatting, export)
|-- assets/
|   |-- paimon.png              # <-- Place your cropped Paimon image here!
|   |-- icon.ico                # Optional: application icon
|   |-- ui_preview.png          # UI layout reference
|-- README.md                   # This file
```

---

## 2. Setup Instructions

### Step 1: Place Your Paimon Image

Before running, you need to place your **cropped Paimon image** in the `assets/` folder:

1. Crop the original image to **remove the Chinese text on the right side**, keeping only Paimon
2. Save the cropped image as `assets/paimon.png`
3. The UI will automatically apply a **gradient fade mask** on the right edge so Paimon blends seamlessly into the ivory background

> **Recommended image specs:** PNG format with transparency, height around 100-200px. The code will automatically resize and apply the feathered mask.

### Step 2: Run the Application

```bash
# Navigate to the project folder
cd nr_link_budget

# Run the main application
python nr_link_budget.py
```

### Requirements

- Python 3.8+
- tkinter (usually included with Python on Windows)
- PIL/Pillow: `pip install Pillow`
- matplotlib: `pip install matplotlib`
- numpy: `pip install numpy`

---

## 3. Features

### 3.1 Supported NR Bands (Sub-6GHz)

| Band | Frequency | Duplex | Default BW |
|------|-----------|--------|------------|
| n1   | 2100 MHz  | FDD    | 20 MHz     |
| n3   | 1800 MHz  | FDD    | 20 MHz     |
| n5   | 850 MHz   | FDD    | 10 MHz     |
| n7   | 2600 MHz  | FDD    | 20 MHz     |
| n8   | 900 MHz   | FDD    | 10 MHz     |
| n20  | 800 MHz   | FDD    | 10 MHz     |
| n28  | 700 MHz   | FDD    | 20 MHz     |
| n34  | 2010 MHz  | TDD    | 15 MHz     |
| n38  | 2600 MHz  | TDD    | 20 MHz     |
| n39  | 1900 MHz  | TDD    | 20 MHz     |
| n40  | 2300 MHz  | TDD    | 20 MHz     |
| n41  | 2500 MHz  | TDD    | 20 MHz     |
| **n77** | **3.3-4.2 GHz** | **TDD** | **100 MHz** |
| **n78** | **3.3-3.8 GHz** | **TDD** | **100 MHz** |
| **n79** | **4.4-5.0 GHz** | **TDD** | **100 MHz** |

### 3.2 Channel Models (3GPP TR 38.901)

- **UMa** (Urban Macro) - BS above rooftop
- **UMi** (Urban Micro / Dense Urban) - Street canyon, BS below rooftop
- **RMa** (Rural Macro) - Rural wide area
- **InH** (Indoor Hotspot) - Indoor office
- **Highway (RMa LOS)** - Highway, predominantly LOS

### 3.3 TDD Slot Configurations

The following slot configurations are supported (automatically filtered by band type):

| Configuration | DL:UL Ratio | Period |
|---------------|-------------|--------|
| DDDSU (4:1)   | 0.79:0.21   | 10 slots |
| DDSU (3:1)    | 0.68:0.32   | 10 slots |
| DSU (2:1)     | 0.53:0.47   | 10 slots |
| DDDDDDSUU (7:2:1) | 0.82:0.18 | 10 slots |
| 2.5ms DDDSU   | 0.75:0.25   | 2.5ms |
| FDD (1:1)     | 0.50:0.50   | Full Duplex |

### 3.4 Calculation Modes

| Mode | Input | Output |
|------|-------|--------|
| **Distance -> Rate** | Distance (m) | Throughput (Mbps) |
| **Rate -> Distance** | Target Rate (Mbps) | Coverage Distance (m) |

### 3.5 Batch Input Syntax

Supports MATLAB-style colon-separated ranges:

```
Single value:          500
Range with step:       100:100:500    -> [100, 200, 300, 400, 500]
Small step:            100:50:500     -> [100, 150, 200, ... , 500]
Comma-separated:       100, 200, 300, 400, 500
Mixed:                 100:100:500, 600, 700
```

> **Max 1000 sample points.** Excess points will be truncated with a warning.

---

## 4. Custom Path Loss Formula

Enable **"Use Custom Path Loss Formula"** checkbox to input your own formula.

### Available Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `d`      | Distance    | meters |
| `fc`     | Frequency   | GHz |
| `h_bs`   | BS height   | meters |
| `h_ue`   | UE height   | meters |

### Available Functions

`log10()`, `log()`, `sqrt()`, `exp()`, `pow()`, `pi`, `sin()`, `cos()`, `abs()`

### Example Formulas

```python
# 3GPP UMa (default)
28.0 + 22.0*log10(d) + 20.0*log10(fc)

# Free Space Path Loss
32.45 + 20.0*log10(d) + 20.0*log10(fc)

# Cost-Hata (urban)
46.3 + 33.9*log10(fc) - 13.82*log10(h_bs) - (1.1*log10(fc)-0.7)*h_ue + (1.56*log10(fc)-0.8) + (44.9-6.55*log10(h_bs))*log10(d)
```

---

## 5. UI Controls Reference

| Control | Description |
|---------|-------------|
| **Direction Toggle** | Switch between Downlink (gNB->UE) and Uplink (UE->gNB) |
| **NR Band** | Select 3GPP NR operating band |
| **Bandwidth** | Channel bandwidth in MHz |
| **SCS** | Subcarrier spacing (15/30/60 kHz) |
| **TDD Config** | Slot configuration (hidden for FDD bands) |
| **Channel Model** | 3GPP TR 38.901 propagation scenario |
| **BS/UE Height** | Antenna heights in meters |
| **Custom Formula** | Enable and edit path loss formula |
| **Tx Power** | Transmit power (gNB for DL, UE for UL) in dBm |
| **Antenna Gains** | Tx/Rx antenna gains in dBi |
| **Cable Loss** | Feedline/cable loss in dB |
| **Body/Penetration Loss** | Additional losses in dB |
| **Noise Figure** | Receiver noise figure in dB |
| **Interference Margin** | Interference margin in dB |
| **Shadow Fading** | Log-normal shadow fading margin in dB |
| **HO Gain to SF** | Handover gain reducing SF margin |
| **MIMO Streams** | Number of spatial streams/layers |
| **Antenna Config** | gNB and UE Tx/Rx antenna counts |

---

## 6. Export Features

- **Export CSV**: Save all calculation results to a CSV file
- **Save Plot**: Save the current plot as PNG/JPG/PDF
- **Plot Annotations**: Toggle which parameters appear in the plot annotation box

---

## 7. Troubleshooting

### Issue: Paimon image not showing
**Solution**: Make sure `assets/paimon.png` exists. The code will show `[Paimon]` placeholder if the image is missing.

### Issue: "No module named 'tkinter'"
**Solution**: On Linux, install tkinter: `sudo apt-get install python3-tk`

### Issue: Batch input gives "could not convert string to float"
**Solution**: Use colon syntax `100:100:500` (not `100:500`). The format is `start:step:end`.

### Issue: Font looks wrong
**Solution**: The UI uses Microsoft YaHei UI by default. On systems without this font, it falls back to system default. You can edit `FONTS` in `styles.py` to use your preferred font.

---

## 8. Technical Specifications

### Path Loss Models (3GPP TR 38.901)

| Model | LOS Formula | NLOS Formula |
|-------|-------------|--------------|
| UMa | 28.0 + 22log10(d3D) + 20log10(fc) | 13.54 + 39.08log10(d3D) + 20log10(fc) - 0.6(hUE-1.5) |
| UMi | 32.4 + 21log10(d3D) + 20log10(fc) | 22.4 + 35.3log10(d3D) + 21.3log10(fc) - 0.3(hUE-1.5) |
| RMa | 20log10(40*pi*d3D*fc/3) + ... | 161.04 - 7.1log10(W) + ... |
| InH | 32.4 + 17.3log10(d3D) + 20log10(fc) | 17.3 + 38.3log10(d3D) + 24.9log10(fc) |

### Link Budget Formula

```
Rx Power = Tx Power + Tx Ant Gain - Cable Loss - Path Loss
           - Body Loss - Penetration Loss - Interference Margin
           - Shadow Fading Margin + Rx Ant Gain

SINR = Rx Power - (Thermal Noise + Noise Figure) - Interference Margin

Throughput = Spectral Efficiency * Bandwidth * MIMO Streams * TDD Ratio * 0.75
```

### MCS Table (3GPP TS 38.214)

Covers MCS indices 0-27 with modulation schemes from QPSK to 256QAM, with corresponding SINR requirements.

---

## 9. Changelog

### v2.0 (Current)
- Complete rewrite with Genshin Impact UI style
- Fixed batch input parsing (MATLAB-style `start:step:end`)
- Fixed recursion error in callback handlers
- Fixed f-string syntax issues
- Added unit labels to all input fields
- Added embedded matplotlib plots with parameter annotations
- Added custom path loss formula support
- Added bidirectional calculation (Distance->Rate and Rate->Distance)
- Added CSV export functionality

---

## 10. License

This tool is for educational and professional wireless communication planning purposes.

Genshin Impact is a trademark of HoYoverse (miHoYo). This is a fan-made tool with no official affiliation.
