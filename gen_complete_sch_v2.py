#!/usr/bin/env python3
"""
Generate a 100% correct KiCad 10 schematic for ESP32 Water Flow Monitor.
v2: Fix power connections, use labels instead of through-component wires.

Key principles:
- Use global labels for ALL net connections (no long wires)
- Power symbols placed AT wire endpoints
- No-connect flags on unused pins
- No wires passing through component pins
"""

import os
import uuid
import re

PROJECT_DIR = "/Users/perry/Desktop/WaterFlowMonitor"
SCH_FILE = os.path.join(PROJECT_DIR, "WaterFlowMonitor.kicad_sch")
PRO_FILE = os.path.join(PROJECT_DIR, "WaterFlowMonitor.kicad_pro")
SYM_FILE = os.path.join(PROJECT_DIR, "WaterFlow.kicad_sym")
PRETTY_DIR = os.path.join(PROJECT_DIR, "WaterFlow.pretty")
PROJECT_UUID = "a1b2c3d4-5e6f-7890-abcd-ef1234567890"

def gen_uuid():
    return str(uuid.uuid4())

# ========== EXTRACT SYMBOL DEFINITIONS ==========
def extract_symbol(filepath, sym_name):
    with open(filepath, 'r') as f:
        content = f.read()
    start = content.find(f'(symbol "{sym_name}"')
    if start < 0:
        raise ValueError(f"Symbol '{sym_name}' not found in {filepath}")
    depth = 0
    i = start
    while i < len(content):
        if content[i] == '(':
            depth += 1
        elif content[i] == ')':
            depth -= 1
            if depth == 0:
                break
        i += 1
    return content[start:i+1]

print("Extracting symbols...")
device_r = extract_symbol("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Device.kicad_sym", "R")
power_gnd = extract_symbol("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym", "GND")
power_5v = extract_symbol("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym", "+5V")
power_3v3 = extract_symbol("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym", "+3V3")
power_pwr_flag = extract_symbol("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym", "PWR_FLAG")
wf_esp32 = extract_symbol(SYM_FILE, "ESP32-C3-0.42OLED")
wf_kf2edg_2p = extract_symbol(SYM_FILE, "KF2EDG-2P")
wf_kf2edg_3p = extract_symbol(SYM_FILE, "KF2EDG-3P")
wf_relay = extract_symbol(SYM_FILE, "RelayModule-1CH")
wf_leak = extract_symbol(SYM_FILE, "WaterLeakElectrode")

def make_embedded_symbol(lib_prefix, sym_text):
    name_start = sym_text.find('(symbol "') + len('(symbol "')
    name_end = sym_text.index('"', name_start)
    result = '(symbol "' + lib_prefix + sym_text[name_end:]
    return result

# ========== COMPONENT PIN POSITIONS ==========
# Formula: absolute pin = (symbol_x + pin_x, symbol_y - pin_y)
# Using external library pin definitions

# U1: ESP32-C3-0.42OLED at (139.7, 111.76)
U1 = (139.7, 111.76)
U1_LX = 127.0   # 139.7 - 12.7
U1_RX = 152.4   # 139.7 + 12.7
# Left pins (symbol y → absolute y = 111.76 - y)
U1_P = {
    '5V':    (U1_LX, 96.52),    # pin1, sy=15.24
    'GPO0':  (U1_LX, 99.06),    # pin2, sy=12.7
    'GPO1':  (U1_LX, 101.6),    # pin3, sy=10.16
    'GPO2':  (U1_LX, 104.14),   # pin4, sy=7.62
    'GPO3':  (U1_LX, 106.68),   # pin5, sy=5.08
    'GPO4':  (U1_LX, 109.22),   # pin6, sy=2.54
    'SDA':   (U1_LX, 111.76),   # pin7, sy=0
    'SCL':   (U1_LX, 114.3),    # pin8, sy=-2.54
}
U1_PR = {
    '3V3':   (U1_RX, 96.52),    # pin9
    'RX':    (U1_RX, 99.06),    # pin10
    'TX':    (U1_RX, 101.6),    # pin11
    'GPO21': (U1_RX, 104.14),   # pin12
    'GND':   (U1_RX, 106.68),   # pin13
    'BOOT':  (U1_RX, 109.22),   # pin14
    'GPO8':  (U1_RX, 111.76),   # pin15
    'GND2':  (U1_RX, 114.3),    # pin16
}

# J1: KF2EDG-3P (Water Flow Sensor) at (76.2, 101.6)
J1 = (76.2, 101.6)
J1_PX = 71.12  # 76.2 - 5.08
J1_P = {
    'VCC': (J1_PX, 99.06),   # pin1, sy=2.54
    'SIG': (J1_PX, 101.6),   # pin2, sy=0
    'GND': (J1_PX, 104.14),  # pin3, sy=-2.54
}

# K1: RelayModule-1CH at (203.2, 101.6)
K1 = (203.2, 101.6)
K1_LX = 195.58
K1_RX = 210.82
K1_PL = {
    'IN':  (K1_LX, 97.79),   # pin1, sy=3.81
    'VCC': (K1_LX, 100.33),  # pin2, sy=1.27
    'GND': (K1_LX, 102.87),  # pin3, sy=-1.27
}
K1_PR = {
    'COM': (K1_RX, 97.79),   # pin4
    'NO':  (K1_RX, 100.33),  # pin5
    'NC':  (K1_RX, 102.87),  # pin6
}

# J2: KF2EDG-3P (UART) at (254, 101.6)
J2 = (254, 101.6)
J2_PX = 248.92
J2_P = {
    '1': (J2_PX, 99.06),
    '2': (J2_PX, 101.6),
    '3': (J2_PX, 104.14),
}

# S1: WaterLeakElectrode at (76.2, 139.7)
S1 = (76.2, 139.7)
S1_PX = 72.39
S1_P = {
    'A': (S1_PX, 138.43),  # pin1, sy=1.27
    'B': (S1_PX, 140.97),  # pin2, sy=-1.27
}

# J3: KF2EDG-2P (Relay Output) at (228.6, 139.7)
J3 = (228.6, 139.7)
J3_PX = 223.52
J3_P = {
    '1': (J3_PX, 138.43),
    '2': (J3_PX, 140.97),
}

# R1: 10K pull-up for GPO2/Relay at (116.84, 121.92)
# Device:R: pin1 at (0, 3.81), pin2 at (0, -3.81)
# Absolute: pin1 = (116.84, 121.92+3.81) = (116.84, 125.73)
#           pin2 = (116.84, 121.92-3.81) = (116.84, 118.11)
R1 = (116.84, 121.92)
R1_P1 = (116.84, 125.73)   # pin1 (bottom in symbol, but higher y) → +3V3
R1_P2 = (116.84, 118.11)   # pin2 (top in symbol, but lower y) → RELAY_SIG

# R2: 10K pull-up for GPO4/Leak at (116.84, 139.7)
# Absolute: pin1 = (116.84, 139.7+3.81) = (116.84, 143.51)
#           pin2 = (116.84, 139.7-3.81) = (116.84, 135.89)
R2 = (116.84, 139.7)
R2_P1 = (116.84, 143.51)   # pin1 → +3V3
R2_P2 = (116.84, 135.89)   # pin2 → LEAK_SIG

# ========== GENERATE SCHEMATIC ELEMENTS ==========

def W(x1, y1, x2, y2):
    """Wire - H or V only, rounded coords."""
    x1, y1, x2, y2 = round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)
    assert x1 == x2 or y1 == y2, f"Diagonal: ({x1},{y1})->({x2},{y2})"
    return f"""\t(wire
\t\t(pts
\t\t\t(xy {x1} {y1})
\t\t\t(xy {x2} {y2})
\t\t)
\t)"""

def J(x, y):
    """Junction point."""
    return f"""\t(junction
\t\t(at {x} {y})
\t\t(diameter 0)
\t\t(color 0 0 0 0)
\t)"""

def GL(name, x, y, rot=0):
    """Global label. rot: 0=right, 90=up, 180=left, 270=down."""
    return f"""\t(global_label "{name}"
\t\t(shape input)
\t\t(at {x} {y} {rot})
\t\t(fields_autoplaced yes)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t)
\t\t(uuid "{gen_uuid()}")
\t\t(property "Intersheets" ""
\t\t\t(at 0 0 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t)"""

def NC(x, y):
    """No-connect flag at position."""
    return f"""\t(no_connect
\t\t(at {x} {y})
\t\t(uuid "{gen_uuid()}")
\t)"""

# ========== BUILD ALL ELEMENTS ==========
wires = []
labels = []
junctions = []
no_connects = []

# --- STRATEGY: Short stub wires from each pin to a label ---
# No long wires that could pass through component pins.
# Power symbols placed directly at label positions with wire connection.

# Helper: add a label at a pin with a short stub wire
def pin_label(pin_pos, label_name, label_rot, stub_len=5.08, stub_dir='left'):
    """Add stub wire from pin + global label at end of stub."""
    px, py = pin_pos
    if stub_dir == 'left':
        lx, ly = px - stub_len, py
    elif stub_dir == 'right':
        lx, ly = px + stub_len, py
    elif stub_dir == 'up':
        lx, ly = px, py - stub_len
    elif stub_dir == 'down':
        lx, ly = px, py + stub_len
    else:
        raise ValueError(f"Unknown stub_dir: {stub_dir}")
    wires.append(W(px, py, lx, ly))
    labels.append(GL(label_name, lx, ly, label_rot))

# ---- U1 Left Side Pins ----
# 5V: wire left, +5V label
pin_label(U1_P['5V'], "+5V", 180, stub_dir='left')
# GPO0: unused → no-connect
no_connects.append(NC(U1_P['GPO0'][0], U1_P['GPO0'][1]))
# GPO1: wire left, FLOW_SIG label
pin_label(U1_P['GPO1'], "FLOW_SIG", 180, stub_dir='left')
# GPO2: wire left, RELAY_SIG label
pin_label(U1_P['GPO2'], "RELAY_SIG", 180, stub_dir='left')
# GPO3: wire left, GPO3_RESERVED label (single use, will get warning, that's OK)
pin_label(U1_P['GPO3'], "GPO3", 180, stub_dir='left')
# GPO4: wire left, LEAK_SIG label
pin_label(U1_P['GPO4'], "LEAK_SIG", 180, stub_dir='left')
# GPO5/SDA: wire left, I2C_SDA label (onboard OLED)
pin_label(U1_P['SDA'], "I2C_SDA", 180, stub_dir='left')
# GPO6/SCL: wire left, I2C_SCL label (onboard OLED)
pin_label(U1_P['SCL'], "I2C_SCL", 180, stub_dir='left')

# ---- U1 Right Side Pins ----
# 3V3: wire right, +3V3 label
pin_label(U1_PR['3V3'], "+3V3", 0, stub_dir='right')
# GPO10/RX: wire right, UART_RX label
pin_label(U1_PR['RX'], "UART_RX", 0, stub_dir='right')
# GPO20/TX: wire right, UART_TX label
pin_label(U1_PR['TX'], "UART_TX", 0, stub_dir='right')
# GPO21: unused → no-connect
no_connects.append(NC(U1_PR['GPO21'][0], U1_PR['GPO21'][1]))
# GND: wire right, GND label
pin_label(U1_PR['GND'], "GND", 0, stub_dir='right')
# GPO9/BOOT: no-connect (avoid using)
no_connects.append(NC(U1_PR['BOOT'][0], U1_PR['BOOT'][1]))
# GPO8: unused → no-connect
no_connects.append(NC(U1_PR['GPO8'][0], U1_PR['GPO8'][1]))
# GND2: wire right, GND label
pin_label(U1_PR['GND2'], "GND", 0, stub_dir='right')

# ---- J1 (Water Flow Sensor) ----
# VCC: wire left, +5V label
pin_label(J1_P['VCC'], "+5V", 180, stub_dir='left')
# SIG: wire left, FLOW_SIG label
pin_label(J1_P['SIG'], "FLOW_SIG", 180, stub_dir='left')
# GND: wire left, GND label
pin_label(J1_P['GND'], "GND", 180, stub_dir='left')

# ---- K1 (Relay Module) ----
# IN: wire left, RELAY_SIG label
pin_label(K1_PL['IN'], "RELAY_SIG", 180, stub_dir='left')
# VCC: wire left, +5V label
pin_label(K1_PL['VCC'], "+5V", 180, stub_dir='left')
# GND: wire left, GND label
pin_label(K1_PL['GND'], "GND", 180, stub_dir='left')
# COM: wire right, RELAY_COM label
pin_label(K1_PR['COM'], "RELAY_COM", 0, stub_dir='right')
# NO: wire right, RELAY_NO label
pin_label(K1_PR['NO'], "RELAY_NO", 0, stub_dir='right')
# NC: no-connect (normally closed, unused)
no_connects.append(NC(K1_PR['NC'][0], K1_PR['NC'][1]))

# ---- J2 (UART Connector) ----
# Pin 1: wire right, UART_RX label
pin_label(J2_P['1'], "UART_RX", 0, stub_dir='right')
# Pin 2: wire right, GND label
pin_label(J2_P['2'], "GND", 0, stub_dir='right')
# Pin 3: wire right, UART_TX label
pin_label(J2_P['3'], "UART_TX", 0, stub_dir='right')

# ---- S1 (Water Leak Electrode) ----
# A: wire left, LEAK_SIG label
pin_label(S1_P['A'], "LEAK_SIG", 180, stub_dir='left')
# B: wire left, GND label
pin_label(S1_P['B'], "GND", 180, stub_dir='left')

# ---- J3 (Relay Output) ----
# Pin 1: wire right, RELAY_COM label
pin_label(J3_P['1'], "RELAY_COM", 0, stub_dir='right')
# Pin 2: wire right, RELAY_NO label
pin_label(J3_P['2'], "RELAY_NO", 0, stub_dir='right')

# ---- R1 (10K pull-up for Relay/GPO2) ----
# R1_P1 = (116.84, 125.73) → pin1 → +3V3 (wire up to label, shorter)
wires.append(W(R1_P1[0], R1_P1[1], R1_P1[0], R1_P1[1] - 2.54))
labels.append(GL("+3V3", R1_P1[0], R1_P1[1] - 2.54, 90))
# R1_P2 = (116.84, 118.11) → pin2 → RELAY_SIG (wire down to label, shorter)
wires.append(W(R1_P2[0], R1_P2[1], R1_P2[0], R1_P2[1] + 2.54))
labels.append(GL("RELAY_SIG", R1_P2[0], R1_P2[1] + 2.54, 270))

# ---- R2 (10K pull-up for Leak/GPO4) ----
# R2_P1 = (116.84, 143.51) → pin1 → +3V3 (wire up to label, shorter)
wires.append(W(R2_P1[0], R2_P1[1], R2_P1[0], R2_P1[1] - 2.54))
labels.append(GL("+3V3", R2_P1[0], R2_P1[1] - 2.54, 90))
# R2_P2 = (116.84, 135.89) → pin2 → LEAK_SIG (wire down to label, shorter)
wires.append(W(R2_P2[0], R2_P2[1], R2_P2[0], R2_P2[1] + 2.54))
labels.append(GL("LEAK_SIG", R2_P2[0], R2_P2[1] + 2.54, 270))

# ---- PWR_FLAG symbols ----
# PWR_FLAG pin is at (0,0), connection at symbol position
# Wire goes FROM PWR_FLAG position TO a label position
# Label must be at the WIRE END (not at the PWR_FLAG position)

# +5V PWR_FLAG: at (101.6, 88.9), wire down to label
pwr_flag_5v_pos = (101.6, 88.9)
pwr_flag_5v_label_y = pwr_flag_5v_pos[1] + 5.08  # 93.98
wires.append(W(pwr_flag_5v_pos[0], pwr_flag_5v_pos[1], pwr_flag_5v_pos[0], pwr_flag_5v_label_y))
labels.append(GL("+5V", pwr_flag_5v_pos[0], pwr_flag_5v_label_y, 90))

# +3V3 PWR_FLAG: at (165.1, 88.9), wire down to label
pwr_flag_3v3_pos = (165.1, 88.9)
pwr_flag_3v3_label_y = pwr_flag_3v3_pos[1] + 5.08  # 93.98
wires.append(W(pwr_flag_3v3_pos[0], pwr_flag_3v3_pos[1], pwr_flag_3v3_pos[0], pwr_flag_3v3_label_y))
labels.append(GL("+3V3", pwr_flag_3v3_pos[0], pwr_flag_3v3_label_y, 90))

# GND PWR_FLAG: at (165.1, 127), wire down to label
pwr_flag_gnd_pos = (165.1, 127)
pwr_flag_gnd_label_y = pwr_flag_gnd_pos[1] + 5.08  # 132.08
wires.append(W(pwr_flag_gnd_pos[0], pwr_flag_gnd_pos[1], pwr_flag_gnd_pos[0], pwr_flag_gnd_label_y))
labels.append(GL("GND", pwr_flag_gnd_pos[0], pwr_flag_gnd_label_y, 270))

# ========== COMPONENT INSTANCES ==========
def make_comp(lib_id, at_x, at_y, ref, value, n_pins, footprint="", rotation=0, extra_props=None):
    uid = gen_uuid()
    pin_entries = ""
    for i in range(n_pins):
        pin_entries += f"""\t\t(pin "{i+1}"
\t\t\t(uuid "{gen_uuid()}")
\t\t)
"""
    extra = ""
    if extra_props:
        for k, v in extra_props.items():
            extra += f"""\t\t(property "{k}" "{v}"
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(hide yes)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
"""
    return f"""\t(symbol
\t\t(lib_id "{lib_id}")
\t\t(at {at_x} {at_y} {rotation})
\t\t(unit 1)
\t\t(body_style 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(in_pos_files yes)
\t\t(dnp no)
\t\t(uuid "{uid}")
\t\t(property "Reference" "{ref}"
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Value" "{value}"
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Footprint" "{footprint}"
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(hide yes)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Datasheet" ""
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(hide yes)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
{extra}{pin_entries}\t\t(instances
\t\t\t(project "WaterFlowMonitor"
\t\t\t\t(path "/{PROJECT_UUID}"
\t\t\t\t\t(reference "{ref}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)"""

def make_power_comp(lib_id, ref, at_x, at_y):
    uid = gen_uuid()
    value = lib_id.split(":")[1] if ":" in lib_id else lib_id
    return f"""\t(symbol
\t\t(lib_id "{lib_id}")
\t\t(at {at_x} {at_y} 0)
\t\t(unit 1)
\t\t(body_style 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(in_pos_files yes)
\t\t(dnp no)
\t\t(uuid "{uid}")
\t\t(property "Reference" "{ref}"
\t\t\t(at 0 0 0)
\t\t\t(hide yes)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Value" "{value}"
\t\t\t(at 0 0 0)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Footprint" ""
\t\t\t(at 0 0 0)
\t\t\t(hide yes)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Datasheet" ""
\t\t\t(at 0 0 0)
\t\t\t(hide yes)
\t\t\t(show_name no)
\t\t\t(do_not_autoplace no)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(pin "1"
\t\t\t(uuid "{gen_uuid()}")
\t\t)
\t\t(instances
\t\t\t(project "WaterFlowMonitor"
\t\t\t\t(path "/{PROJECT_UUID}"
\t\t\t\t\t(reference "{ref}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)"""

components = []
pwr_idx = 1

# Main components
components.append(make_comp("WaterFlow:ESP32-C3-0.42OLED", U1[0], U1[1], "U1", "ESP32-C3-0.42OLED", 16, "WaterFlow:ESP32-C3-0.42OLED"))
components.append(make_comp("WaterFlow:KF2EDG-3P", J1[0], J1[1], "J1", "WaterFlow_Sensor", 3, "WaterFlow:KF2EDG-3P"))
components.append(make_comp("WaterFlow:RelayModule-1CH", K1[0], K1[1], "K1", "RelayModule-1CH", 6, "WaterFlow:RelayModule-1CH"))
components.append(make_comp("WaterFlow:KF2EDG-3P", J2[0], J2[1], "J2", "UART_Connector", 3, "WaterFlow:KF2EDG-3P"))
components.append(make_comp("WaterFlow:WaterLeakElectrode", S1[0], S1[1], "S1", "WaterLeakElectrode", 2, "WaterFlow:WaterLeakElectrode"))
components.append(make_comp("WaterFlow:KF2EDG-2P", J3[0], J3[1], "J3", "Relay_Output", 2, "WaterFlow:KF2EDG-2P"))
components.append(make_comp("Device:R", R1[0], R1[1], "R1", "10K", 2, "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", extra_props={"ki_fp_filters": "R_*"}))
components.append(make_comp("Device:R", R2[0], R2[1], "R2", "10K", 2, "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", extra_props={"ki_fp_filters": "R_*"}))

# PWR_FLAGs (at the unique positions we defined)
components.append(make_power_comp("power:PWR_FLAG", f"#FLG01", pwr_flag_5v_pos[0], pwr_flag_5v_pos[1]))
components.append(make_power_comp("power:PWR_FLAG", f"#FLG02", pwr_flag_3v3_pos[0], pwr_flag_3v3_pos[1]))
components.append(make_power_comp("power:PWR_FLAG", f"#FLG03", pwr_flag_gnd_pos[0], pwr_flag_gnd_pos[1]))

# ========== ASSEMBLE SCHEMATIC ==========
print("Assembling schematic...")

# Build lib_symbols
embedded_syms = [
    make_embedded_symbol("Device:R", device_r),
    make_embedded_symbol("power:GND", power_gnd),
    make_embedded_symbol("power:+5V", power_5v),
    make_embedded_symbol("power:+3V3", power_3v3),
    make_embedded_symbol("power:PWR_FLAG", power_pwr_flag),
    make_embedded_symbol("WaterFlow:ESP32-C3-0.42OLED", wf_esp32),
    make_embedded_symbol("WaterFlow:KF2EDG-2P", wf_kf2edg_2p),
    make_embedded_symbol("WaterFlow:KF2EDG-3P", wf_kf2edg_3p),
    make_embedded_symbol("WaterFlow:RelayModule-1CH", wf_relay),
    make_embedded_symbol("WaterFlow:WaterLeakElectrode", wf_leak),
]

lib_section = "\t(lib_symbols\n"
for sym in embedded_syms:
    lines = sym.split("\n")
    for line in lines:
        if line.strip():
            lib_section += "\t" + line + "\n"
lib_section += "\t)\n"

# Assemble
sch = f"""(kicad_sch
\t(version 20260306)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "{PROJECT_UUID}")
\t(paper "A4")
\t(title_block
\t\t(title "WaterFlowMonitor")
\t)
{lib_section}
"""

for w in wires:
    sch += w + "\n"
for l in labels:
    sch += l + "\n"
for j in junctions:
    sch += j + "\n"
for nc in no_connects:
    sch += nc + "\n"
for c in components:
    sch += c + "\n"

sch += f"""\t(sheet_instances
\t\t(path "/"
\t\t\t(page "1")
\t\t)
\t)
\t(embedded_fonts no)
)
"""

# Fix any merged closing parens (KiCad 10 requirement)
while "))" in sch:
    sch = sch.replace("))", ")\n)")

# Write
print(f"Writing {SCH_FILE}...")
with open(SCH_FILE, 'w') as f:
    f.write(sch)
print(f"Written: {len(sch)} bytes, {sch.count(chr(10))} lines")

# ========== LIB TABLE FILES ==========
sym_lib = """(sym_lib_table
\t(version 7)
\t(lib
\t\t(name "WaterFlow")
\t\t(type "KiCad")
\t\t(uri "${KIPRJMOD}/WaterFlow.kicad_sym")
\t\t(options "")
\t\t(descr "WaterFlow Monitor custom symbols")
\t)
)
"""
with open(os.path.join(PROJECT_DIR, "sym-lib-table"), 'w') as f:
    f.write(sym_lib)

fp_lib = """(fp_lib_table
\t(version 7)
\t(lib
\t\t(name "WaterFlow")
\t\t(type "KiCad")
\t\t(uri "${KIPRJMOD}/WaterFlow.pretty")
\t\t(options "")
\t\t(descr "WaterFlow Monitor custom footprints")
\t)
\t(lib
\t\t(name "Resistor_THT")
\t\t(type "KiCad")
\t\t(uri "${KICAD10_FOOTPRINT_DIR}/Resistor_THT.pretty")
\t\t(options "")
\t\t(descr "Through-hole resistors")
\t)
)
"""
with open(os.path.join(PROJECT_DIR, "fp-lib-table"), 'w') as f:
    f.write(fp_lib)

# ========== FOOTPRINT FILES ==========
os.makedirs(PRETTY_DIR, exist_ok=True)

def make_th_footprint(name, ref, n_pins, pitch=2.54):
    width = max((n_pins - 1) * pitch + 4, 6)
    pads = ""
    for i in range(n_pins):
        x = round((i - (n_pins - 1) / 2) * pitch, 2)
        pads += f"""  (pad "{i+1}" thru_hole circle
    (at {x} 0)
    (size 1.8 1.8)
    (drill 1.0)
    (layers "*.Cu" "*.Mask")
    (remove_unused_layers no)
    (uuid "{gen_uuid()}")
  )
"""
    return f"""(footprint "WaterFlow:{name}"
\t(version 20240108)
\t(generator "pcbnew")
\t(generator_version "8")
\t(layer "F.Cu")
\t(descr "{name}")
\t(property "Reference" "{ref}"
\t\t(at 0 -3.5 0)
\t\t(layer "F.SilkS")
\t\t(uuid "{gen_uuid()}")
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1 1)
\t\t\t\t(thickness 0.15)
\t\t\t)
\t\t)
\t)
\t(property "Value" "{name}"
\t\t(at 0 3.5 0)
\t\t(layer "F.Fab")
\t\t(uuid "{gen_uuid()}")
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1 1)
\t\t\t\t(thickness 0.15)
\t\t\t)
\t\t)
\t)
\t(attr through_hole)
\t(fp_line
\t\t(start {-width/2} -2.5)
\t\t(end {width/2} -2.5)
\t\t(stroke
\t\t\t(width 0.12)
\t\t\t(type default)
\t\t)
\t\t(layer "F.SilkS")
\t\t(uuid "{gen_uuid()}")
\t)
\t(fp_line
\t\t(start {-width/2} 2.5)
\t\t(end {width/2} 2.5)
\t\t(stroke
\t\t\t(width 0.12)
\t\t\t(type default)
\t\t)
\t\t(layer "F.SilkS")
\t\t(uuid "{gen_uuid()}")
\t)
\t(fp_line
\t\t(start {-width/2} -2.5)
\t\t(end {-width/2} 2.5)
\t\t(stroke
\t\t\t(width 0.12)
\t\t\t(type default)
\t\t)
\t\t(layer "F.SilkS")
\t\t(uuid "{gen_uuid()}")
\t)
\t(fp_line
\t\t(start {width/2} -2.5)
\t\t(end {width/2} 2.5)
\t\t(stroke
\t\t\t(width 0.12)
\t\t\t(type default)
\t\t)
\t\t(layer "F.SilkS")
\t\t(uuid "{gen_uuid()}")
\t)
{pads})
"""

with open(os.path.join(PRETTY_DIR, "KF2EDG-2P.kicad_mod"), 'w') as f:
    f.write(make_th_footprint("KF2EDG-2P", "J", 2))
with open(os.path.join(PRETTY_DIR, "KF2EDG-3P.kicad_mod"), 'w') as f:
    f.write(make_th_footprint("KF2EDG-3P", "J", 3))
with open(os.path.join(PRETTY_DIR, "RelayModule-1CH.kicad_mod"), 'w') as f:
    f.write(make_th_footprint("RelayModule-1CH", "K", 6))
with open(os.path.join(PRETTY_DIR, "WaterLeakElectrode.kicad_mod"), 'w') as f:
    f.write(make_th_footprint("WaterLeakElectrode", "S", 2))

# Update project file
import json
with open(PRO_FILE, 'r') as f:
    pro_data = json.loads(f.read())
pro_data["libraries"] = {"pinned_footprint_libs": ["WaterFlow"], "pinned_symbol_libs": ["WaterFlow"]}
with open(PRO_FILE, 'w') as f:
    json.dump(pro_data, f, indent=2)

print("\n=== Generation complete! ===")
