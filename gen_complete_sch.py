#!/usr/bin/env python3
"""
Generate a 100% correct KiCad 10 schematic for ESP32 Water Flow Monitor.

Output files:
- WaterFlowMonitor.kicad_sch  (schematic with correct wiring)
- sym-lib-table               (symbol library references)
- fp-lib-table                (footprint library references)
- WaterFlow.pretty/*.kicad_mod (missing footprint files)

Key rules:
- KiCad 10: every ')' must be on its own line (no merged '))')
- KiCad 10: .kicad_sch version = 20260306
- No diagonal wires (only H + V segments)
- All embedded lib_symbols match external library definitions exactly
"""

import os
import uuid
import re

# ========== CONFIGURATION ==========
PROJECT_DIR = "/Users/perry/Desktop/WaterFlowMonitor"
SCH_FILE = os.path.join(PROJECT_DIR, "WaterFlowMonitor.kicad_sch")
PRO_FILE = os.path.join(PROJECT_DIR, "WaterFlowMonitor.kicad_pro")
SYM_FILE = os.path.join(PROJECT_DIR, "WaterFlow.kicad_sym")
PRETTY_DIR = os.path.join(PROJECT_DIR, "WaterFlow.pretty")
PROJECT_UUID = "a1b2c3d4-5e6f-7890-abcd-ef1234567890"

# ========== HELPER FUNCTIONS ==========
def gen_uuid():
    return str(uuid.uuid4())

def fmt_coord(x, y):
    """Format coordinate pair for KiCad S-expression."""
    return f"(xy {x} {y})"

def pin_pos(symbol_x, symbol_y, pin_x, pin_y, rotation=0):
    """
    Calculate absolute pin connection point in schematic coordinates.
    For rotation 0: absolute = (symbol_x + pin_x, symbol_y - pin_y)
    """
    if rotation == 0:
        return (symbol_x + pin_x, symbol_y - pin_y)
    elif rotation == 90:
        return (symbol_x - pin_y, symbol_y - pin_x)
    elif rotation == 180:
        return (symbol_x - pin_x, symbol_y + pin_y)
    elif rotation == 270:
        return (symbol_x + pin_y, symbol_y + pin_x)
    return (symbol_x + pin_x, symbol_y - pin_y)

# ========== EXTRACT SYMBOL DEFINITIONS FROM LIBRARIES ==========
def extract_symbol(filepath, sym_name):
    """Extract a complete symbol definition from a .kicad_sym file."""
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

# Extract all needed symbols
print("Extracting symbol definitions...")
device_r = extract_symbol(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/Device.kicad_sym",
    "R"
)
power_gnd = extract_symbol(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym",
    "GND"
)
power_5v = extract_symbol(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym",
    "+5V"
)
power_3v3 = extract_symbol(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym",
    "+3V3"
)
power_pwr_flag = extract_symbol(
    "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/power.kicad_sym",
    "PWR_FLAG"
)

wf_esp32 = extract_symbol(SYM_FILE, "ESP32-C3-0.42OLED")
wf_kf2edg_2p = extract_symbol(SYM_FILE, "KF2EDG-2P")
wf_kf2edg_3p = extract_symbol(SYM_FILE, "KF2EDG-3P")
wf_relay = extract_symbol(SYM_FILE, "RelayModule-1CH")
wf_leak = extract_symbol(SYM_FILE, "WaterLeakElectrode")

# ========== COMPONENT PLACEMENT ==========
# Using external library pin definitions:
#   ESP32: pin length=2.54, left pins at (-12.7, y), right pins at (12.7, y)
#   KF2EDG-3P: pin length=2.54, pins at (-5.08, y)
#   KF2EDG-2P: pin length=2.54, pins at (-5.08, y)
#   RelayModule: pin length=2.54, left at (-7.62, y), right at (7.62, y)
#   WaterLeakElectrode: pin length=2.54, pins at (-3.81, y)
#   Device:R: pin length=1.27, pin1 at (0, 3.81), pin2 at (0, -3.81)
#   power symbols: pin at (0, 0), length=0

# U1: ESP32-C3-0.42OLED at (139.7, 111.76)
U1_X, U1_Y = 139.7, 111.76
# Left pin endpoints (x = 139.7 - 12.7 = 127):
U1_LEFT_X = U1_X - 12.7  # = 127.0
# Pin y-values in symbol (from .kicad_sym):
U1_PINS = {
    '5V':       (U1_LEFT_X, U1_Y - 15.24),   # pin1, (127, 96.52)
    'GPO0':     (U1_LEFT_X, U1_Y - 12.7),     # pin2, (127, 99.06)
    'GPO1':     (U1_LEFT_X, U1_Y - 10.16),    # pin3, (127, 101.6)
    'GPO2':     (U1_LEFT_X, U1_Y - 7.62),     # pin4, (127, 104.14)
    'GPO3':     (U1_LEFT_X, U1_Y - 5.08),     # pin5, (127, 106.68)
    'GPO4':     (U1_LEFT_X, U1_Y - 2.54),     # pin6, (127, 109.22)
    'GPO5/SDA': (U1_LEFT_X, U1_Y - 0),        # pin7, (127, 111.76)
    'GPO6/SCL': (U1_LEFT_X, U1_Y + 2.54),     # pin8, (127, 114.3)
}
# Right pin endpoints (x = 139.7 + 12.7 = 152.4):
U1_RIGHT_X = U1_X + 12.7  # = 152.4
U1_PINS_R = {
    '3V3':      (U1_RIGHT_X, U1_Y - 15.24),   # pin9,  (152.4, 96.52)
    'GPO10/RX': (U1_RIGHT_X, U1_Y - 12.7),    # pin10, (152.4, 99.06)
    'GPO20/TX': (U1_RIGHT_X, U1_Y - 10.16),   # pin11, (152.4, 101.6)
    'GPO21':    (U1_RIGHT_X, U1_Y - 7.62),     # pin12, (152.4, 104.14)
    'GND':      (U1_RIGHT_X, U1_Y - 5.08),     # pin13, (152.4, 106.68)
    'GPO9/BOOT':(U1_RIGHT_X, U1_Y - 2.54),    # pin14, (152.4, 109.22)
    'GPO8':     (U1_RIGHT_X, U1_Y - 0),        # pin15, (152.4, 111.76)
    'GND2':     (U1_RIGHT_X, U1_Y + 2.54),     # pin16, (152.4, 114.3)
}

# J1: KF2EDG-3P (Water Flow Sensor) at (76.2, 101.6)
J1_X, J1_Y = 76.2, 101.6
J1_PIN_X = J1_X - 5.08  # = 71.12
J1_PINS = {
    'VCC': (J1_PIN_X, J1_Y - 2.54),   # pin1, (71.12, 99.06)
    'SIG': (J1_PIN_X, J1_Y - 0),      # pin2, (71.12, 101.6)
    'GND': (J1_PIN_X, J1_Y + 2.54),   # pin3, (71.12, 104.14)
}

# K1: RelayModule-1CH at (203.2, 101.6)
K1_X, K1_Y = 203.2, 101.6
K1_LEFT_X = K1_X - 7.62   # = 195.58
K1_RIGHT_X = K1_X + 7.62  # = 210.82
K1_PINS_L = {
    'IN':  (K1_LEFT_X, K1_Y - 3.81),   # pin1, (195.58, 97.79)
    'VCC': (K1_LEFT_X, K1_Y - 1.27),   # pin2, (195.58, 100.33)
    'GND': (K1_LEFT_X, K1_Y + 1.27),   # pin3, (195.58, 102.87)
}
K1_PINS_R = {
    'COM': (K1_RIGHT_X, K1_Y - 3.81),  # pin4, (210.82, 97.79)
    'NO':  (K1_RIGHT_X, K1_Y - 1.27),  # pin5, (210.82, 100.33)
    'NC':  (K1_RIGHT_X, K1_Y + 1.27),  # pin6, (210.82, 102.87)
}

# J2: KF2EDG-3P (UART) at (254, 101.6)
J2_X, J2_Y = 254, 101.6
J2_PIN_X = J2_X - 5.08  # = 248.92
J2_PINS = {
    '1': (J2_PIN_X, J2_Y - 2.54),   # pin1, (248.92, 99.06)
    '2': (J2_PIN_X, J2_Y - 0),      # pin2, (248.92, 101.6)
    '3': (J2_PIN_X, J2_Y + 2.54),   # pin3, (248.92, 104.14)
}

# S1: WaterLeakElectrode at (76.2, 139.7)
S1_X, S1_Y = 76.2, 139.7
S1_PIN_X = S1_X - 3.81  # = 72.39
S1_PINS = {
    'A': (S1_PIN_X, S1_Y - 1.27),  # pin1, (72.39, 138.43)
    'B': (S1_PIN_X, S1_Y + 1.27),  # pin2, (72.39, 140.97)
}

# J3: KF2EDG-2P (Relay Output) at (228.6, 139.7)
J3_X, J3_Y = 228.6, 139.7
J3_PIN_X = J3_X - 5.08  # = 223.52
J3_PINS = {
    '1': (J3_PIN_X, J3_Y - 1.27),  # pin1, (223.52, 138.43)
    '2': (J3_PIN_X, J3_Y + 1.27),  # pin2, (223.52, 140.97)
}

# R1: 10K pull-up for GPO2/Relay at (116.84, 121.92)
# Device:R pin1 at (0, 3.81) → top, pin2 at (0, -3.81) → bottom
R1_X, R1_Y = 116.84, 121.92
R1_P1 = (R1_X, R1_Y - 3.81)   # pin1 top: (116.84, 118.11) → +3V3
R1_P2 = (R1_X, R1_Y + 3.81)   # pin2 bottom: (116.84, 125.73) → GPO2/RELAY_SIG

# R2: 10K pull-up for GPO4/Leak at (116.84, 139.7)
R2_X, R2_Y = 116.84, 139.7
R2_P1 = (R2_X, R2_Y - 3.81)   # pin1 top: (116.84, 135.89) → +3V3
R2_P2 = (R2_X, R2_Y + 3.81)   # pin2 bottom: (116.84, 143.51) → GPO4/LEAK_SIG

# ========== GENERATE WIRES ==========
# All wires must be horizontal (same y) or vertical (same x), never diagonal.

def wire(x1, y1, x2, y2):
    """Generate a wire segment. Only H or V allowed."""
    # Round to 2 decimal places to avoid floating point issues
    x1, y1, x2, y2 = round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)
    assert x1 == x2 or y1 == y2, f"Diagonal wire: ({x1},{y1})->({x2},{y2})"
    # Order: smaller coordinates first for consistency
    if x1 > x2 or (x1 == x2 and y1 > y2):
        x1, y1, x2, y2 = x2, y2, x1, y1
    return f"""	(wire
		(pts
			{fmt_coord(x1, y1)}
			{fmt_coord(x2, y2)}
		)
	)"""

def junction(x, y):
    return f"""	(junction
		(at {x} {y})
		(diameter 0)
		(color 0 0 0 0)
	)"""

def global_label(name, x, y, rotation=0):
    """Generate a global label (used for net connections)."""
    # rotation: 0=right, 90=up, 180=left, 270=down
    # In KiCad, labels have: at, effects, properties, uuid
    effects = '(effects (font (size 1.27 1.27)))'
    return f"""	(global_label "{name}"
		(shape input)
		(at {x} {y} {rotation})
		(fields_autoplaced yes)
		{effects}
		(uuid "{gen_uuid()}")
		(property "Intersheets" ""
			(at 0 0 0)
			(effects
				(font
					(size 1.27 1.27)
				)
				(hide yes)
			)
		)
	)"""

# Wire list
wires = []
labels = []
junctions = []

# --- Power: +5V ---
# U1 5V pin at (127, 96.52) → wire left, then +5V label
wires.append(wire(U1_PINS['5V'][0], U1_PINS['5V'][1], 121.92, 96.52))
labels.append(global_label("+5V", 121.92, 96.52, 180))  # pointing left

# J1 VCC at (71.12, 99.06) → wire left, then +5V label
wires.append(wire(J1_PINS['VCC'][0], J1_PINS['VCC'][1], 66.04, 99.06))
labels.append(global_label("+5V", 66.04, 99.06, 180))

# K1 VCC at (195.58, 100.33) → wire left, then +5V label
wires.append(wire(K1_PINS_L['VCC'][0], K1_PINS_L['VCC'][1], 190.5, 100.33))
labels.append(global_label("+5V", 190.5, 100.33, 180))

# --- Power: +3V3 ---
# U1 3V3 pin at (152.4, 96.52) → wire right, then +3V3 label
wires.append(wire(U1_PINS_R['3V3'][0], U1_PINS_R['3V3'][1], 157.48, 96.52))
labels.append(global_label("+3V3", 157.48, 96.52, 0))  # pointing right

# R1 pin1 (+3V3) at (116.84, 118.11) → wire up, then +3V3 label
wires.append(wire(R1_P1[0], R1_P1[1], 116.84, 114.3))
labels.append(global_label("+3V3", 116.84, 114.3, 90))  # pointing up

# R2 pin1 (+3V3) at (116.84, 135.89) → wire up, then +3V3 label
wires.append(wire(R2_P1[0], R2_P1[1], 116.84, 132.08))
labels.append(global_label("+3V3", 116.84, 132.08, 90))

# --- Power: GND ---
# U1 GND (pin13) at (152.4, 106.68) → wire right, then GND label
wires.append(wire(U1_PINS_R['GND'][0], U1_PINS_R['GND'][1], 157.48, 106.68))
labels.append(global_label("GND", 157.48, 106.68, 0))

# U1 GND2 (pin16) at (152.4, 114.3) → wire right, then GND label
wires.append(wire(U1_PINS_R['GND2'][0], U1_PINS_R['GND2'][1], 157.48, 114.3))
labels.append(global_label("GND", 157.48, 114.3, 0))

# J1 GND at (71.12, 104.14) → wire left, then GND label
wires.append(wire(J1_PINS['GND'][0], J1_PINS['GND'][1], 66.04, 104.14))
labels.append(global_label("GND", 66.04, 104.14, 180))

# K1 GND at (195.58, 102.87) → wire left, then GND label
wires.append(wire(K1_PINS_L['GND'][0], K1_PINS_L['GND'][1], 190.5, 102.87))
labels.append(global_label("GND", 190.5, 102.87, 180))

# S1 B (GND) at (72.39, 140.97) → wire left, then GND label
wires.append(wire(S1_PINS['B'][0], S1_PINS['B'][1], 66.04, 140.97))
labels.append(global_label("GND", 66.04, 140.97, 180))

# J2 pin2 (GND) at (248.92, 101.6) → wire right, then GND label
wires.append(wire(J2_PINS['2'][0], J2_PINS['2'][1], 254, 101.6))
labels.append(global_label("GND", 254, 101.6, 0))

# --- Signal: FLOW_SIG ---
# U1 GPO1 at (127, 101.6) → wire left, then FLOW_SIG label
wires.append(wire(U1_PINS['GPO1'][0], U1_PINS['GPO1'][1], 121.92, 101.6))
labels.append(global_label("FLOW_SIG", 121.92, 101.6, 180))

# J1 SIG at (71.12, 101.6) → wire left, then FLOW_SIG label
wires.append(wire(J1_PINS['SIG'][0], J1_PINS['SIG'][1], 66.04, 101.6))
labels.append(global_label("FLOW_SIG", 66.04, 101.6, 180))

# --- Signal: RELAY_SIG ---
# U1 GPO2 at (127, 104.14) → wire left + down to R1 pin2 area
# R1 pin2 at (116.84, 125.73) → need to route from U1 GPO2 to R1 pin2 to K1 IN
# Strategy: U1 GPO2 → wire left to x=116.84, then wire down to R1 pin2 y
wires.append(wire(U1_PINS['GPO2'][0], U1_PINS['GPO2'][1], 116.84, 104.14))
wires.append(wire(116.84, 104.14, 116.84, 125.73))  # vertical down to R1 pin2
junctions.append(junction(116.84, 125.73))  # junction at R1 pin2

# R1 pin2 → RELAY_SIG label (at the junction point)
# Also need to connect to K1 IN
# Route from junction at (116.84, 125.73) → right to K1 IN
# K1 IN at (195.58, 97.79)
# Need to go: (116.84, 125.73) → right to some x → up to y=97.79 → right to 195.58
# Better: use a label at the junction and another at K1 IN
labels.append(global_label("RELAY_SIG", 116.84, 125.73, 0))

# K1 IN at (195.58, 97.79) → wire left, then RELAY_SIG label
wires.append(wire(K1_PINS_L['IN'][0], K1_PINS_L['IN'][1], 190.5, 97.79))
labels.append(global_label("RELAY_SIG", 190.5, 97.79, 180))

# --- Signal: LEAK_SIG ---
# U1 GPO4 at (127, 109.22) → wire left + down to R2 pin2 area
# R2 pin2 at (116.84, 143.51)
wires.append(wire(U1_PINS['GPO4'][0], U1_PINS['GPO4'][1], 116.84, 109.22))
wires.append(wire(116.84, 109.22, 116.84, 143.51))  # vertical down to R2 pin2
junctions.append(junction(116.84, 143.51))

# R2 pin2 → LEAK_SIG label
labels.append(global_label("LEAK_SIG", 116.84, 143.51, 0))

# S1 A at (72.39, 138.43) → wire left, then LEAK_SIG label
wires.append(wire(S1_PINS['A'][0], S1_PINS['A'][1], 66.04, 138.43))
labels.append(global_label("LEAK_SIG", 66.04, 138.43, 180))

# --- Signal: UART_RX ---
# U1 GPO10/RX at (152.4, 99.06) → wire right, then UART_RX label
wires.append(wire(U1_PINS_R['GPO10/RX'][0], U1_PINS_R['GPO10/RX'][1], 157.48, 99.06))
labels.append(global_label("UART_RX", 157.48, 99.06, 0))

# J2 pin1 (RX) at (248.92, 99.06) → wire right, then UART_RX label
wires.append(wire(J2_PINS['1'][0], J2_PINS['1'][1], 254, 99.06))
labels.append(global_label("UART_RX", 254, 99.06, 0))

# --- Signal: UART_TX ---
# U1 GPO20/TX at (152.4, 101.6) → wire right, then UART_TX label
wires.append(wire(U1_PINS_R['GPO20/TX'][0], U1_PINS_R['GPO20/TX'][1], 157.48, 101.6))
labels.append(global_label("UART_TX", 157.48, 101.6, 0))

# J2 pin3 (TX) at (248.92, 104.14) → wire right, then UART_TX label
wires.append(wire(J2_PINS['3'][0], J2_PINS['3'][1], 254, 104.14))
labels.append(global_label("UART_TX", 254, 104.14, 0))

# --- Signal: RELAY_COM ---
# K1 COM at (210.82, 97.79) → wire right, then RELAY_COM label
wires.append(wire(K1_PINS_R['COM'][0], K1_PINS_R['COM'][1], 215.9, 97.79))
labels.append(global_label("RELAY_COM", 215.9, 97.79, 0))

# J3 pin1 at (223.52, 138.43) → wire left, then RELAY_COM label
wires.append(wire(J3_PINS['1'][0], J3_PINS['1'][1], 218.44, 138.43))
labels.append(global_label("RELAY_COM", 218.44, 138.43, 180))

# --- Signal: RELAY_NO ---
# K1 NO at (210.82, 100.33) → wire right, then RELAY_NO label
wires.append(wire(K1_PINS_R['NO'][0], K1_PINS_R['NO'][1], 215.9, 100.33))
labels.append(global_label("RELAY_NO", 215.9, 100.33, 0))

# J3 pin2 at (223.52, 140.97) → wire left, then RELAY_NO label
wires.append(wire(J3_PINS['2'][0], J3_PINS['2'][1], 218.44, 140.97))
labels.append(global_label("RELAY_NO", 218.44, 140.97, 180))

# --- Unused pins: add labels to mark as no-connect or reserved ---
# U1 GPO0 at (127, 99.06) → no connect (unused)
# U1 GPO3 at (127, 106.68) → reserved
# U1 GPO5/SDA at (127, 111.76) → I2C SDA (onboard OLED)
# U1 GPO6/SCL at (127, 114.3) → I2C SCL (onboard OLED)
# U1 GPO21 at (152.4, 104.14) → unused
# U1 GPO9/BOOT at (152.4, 109.22) → avoid
# U1 GPO8 at (152.4, 111.76) → unused
# K1 NC at (210.82, 102.87) → normally closed (unused)

# Leave unused pins with short stub wires and no-connect flags
# (In KiCad, unconnected pins without no-connect flag generate ERC warnings,
#  but we can add no-connect symbols or just leave them)
# For simplicity, we'll add short stub wires from unused pins

# U1 GPO3 → wire left, label as GPO3_RESERVED
wires.append(wire(U1_PINS['GPO3'][0], U1_PINS['GPO3'][1], 121.92, 106.68))
labels.append(global_label("GPO3_RESERVED", 121.92, 106.68, 180))

# J2 pin1 connects to UART_RX, pin2 to GND, pin3 to UART_TX
# Already handled above

# ========== GENERATE COMPONENT INSTANCES ==========
def make_symbol_instance(lib_id, at_x, at_y, rotation, ref, value, unit=1, 
                          footprint="", datasheet="", dnp="no", props=None):
    """Generate a symbol instance in the schematic."""
    uid = gen_uuid()
    props = props or {}
    
    # Standard properties
    prop_entries = ""
    prop_defs = {
        "Reference": (ref, 0),
        "Value": (value, 0),
    }
    
    # Reference property
    prop_entries += f"""		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
"""
    # Value property
    prop_entries += f"""		(property "Value" "{value}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
"""
    # Footprint property (hidden)
    prop_entries += f"""		(property "Footprint" "{footprint}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
"""
    # Datasheet property (hidden)
    prop_entries += f"""		(property "Datasheet" "{datasheet}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
"""
    
    # Extra properties
    for k, v in props.items():
        hide = "yes" if k.startswith("ki_") or k in ("Description",) else "no"
        prop_entries += f"""		(property "{k}" "{v}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
"""
    
    return f"""	(symbol
		(lib_id "{lib_id}")
		(at {at_x} {at_y} {rotation})
		(unit {unit})
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp {dnp})
		(uuid "{uid}")
{prop_entries}		(pin "1"
			(uuid "{gen_uuid()}")
		)
		(pin "2"
			(uuid "{gen_uuid()}")
		)
		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_esp32_instance(at_x, at_y):
    """Generate ESP32-C3-0.42OLED instance with all 16 pins."""
    uid = gen_uuid()
    pin_uuids = [gen_uuid() for _ in range(16)]
    
    pin_entries = ""
    for i, puid in enumerate(pin_uuids):
        pin_entries += f"""		(pin "{i+1}"
			(uuid "{puid}")
		)
"""
    
    return f"""	(symbol
		(lib_id "WaterFlow:ESP32-C3-0.42OLED")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "U1"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "ESP32-C3-0.42OLED"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" "WaterFlow:ESP32-C3-0.42OLED"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" "https://github.com/01Space/ESP32-C3-0.42OLED"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
{pin_entries}		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "U1")
					(unit 1)
				)
			)
		)
	)"""

def make_kf2edg_3p_instance(ref, at_x, at_y, value="KF2EDG-3P"):
    uid = gen_uuid()
    pin_uuids = [gen_uuid() for _ in range(3)]
    pin_entries = ""
    for i, puid in enumerate(pin_uuids):
        pin_entries += f"""		(pin "{i+1}"
			(uuid "{puid}")
		)
"""
    return f"""	(symbol
		(lib_id "WaterFlow:KF2EDG-3P")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "{value}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" "WaterFlow:KF2EDG-3P"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
{pin_entries}		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_kf2edg_2p_instance(ref, at_x, at_y, value="KF2EDG-2P"):
    uid = gen_uuid()
    pin_uuids = [gen_uuid() for _ in range(2)]
    pin_entries = ""
    for i, puid in enumerate(pin_uuids):
        pin_entries += f"""		(pin "{i+1}"
			(uuid "{puid}")
		)
"""
    return f"""	(symbol
		(lib_id "WaterFlow:KF2EDG-2P")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "{value}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" "WaterFlow:KF2EDG-2P"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
{pin_entries}		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_relay_instance(ref, at_x, at_y):
    uid = gen_uuid()
    pin_uuids = [gen_uuid() for _ in range(6)]
    pin_entries = ""
    for i, puid in enumerate(pin_uuids):
        pin_entries += f"""		(pin "{i+1}"
			(uuid "{puid}")
		)
"""
    return f"""	(symbol
		(lib_id "WaterFlow:RelayModule-1CH")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "RelayModule-1CH"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" "WaterFlow:RelayModule-1CH"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
{pin_entries}		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_leak_instance(ref, at_x, at_y):
    uid = gen_uuid()
    pin_uuids = [gen_uuid() for _ in range(2)]
    pin_entries = ""
    for i, puid in enumerate(pin_uuids):
        pin_entries += f"""		(pin "{i+1}"
			(uuid "{puid}")
		)
"""
    return f"""	(symbol
		(lib_id "WaterFlow:WaterLeakElectrode")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "WaterLeakElectrode"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" "WaterFlow:WaterLeakElectrode"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
{pin_entries}		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_resistor_instance(ref, at_x, at_y, value="10K"):
    uid = gen_uuid()
    return f"""	(symbol
		(lib_id "Device:R")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "{value}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(hide yes)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(pin "1"
			(uuid "{gen_uuid()}")
		)
		(pin "2"
			(uuid "{gen_uuid()}")
		)
		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

def make_power_instance(lib_id, ref, at_x, at_y):
    """Generate a power symbol instance (GND, +5V, +3V3, PWR_FLAG)."""
    uid = gen_uuid()
    # Extract the value from the lib_id (e.g., "power:GND" → "GND")
    value = lib_id.split(":")[1] if ":" in lib_id else lib_id
    return f"""	(symbol
		(lib_id "{lib_id}")
		(at {at_x} {at_y} 0)
		(unit 1)
		(body_style 1)
		(exclude_from_sim no)
		(in_bom yes)
		(on_board yes)
		(in_pos_files yes)
		(dnp no)
		(uuid "{uid}")
		(property "Reference" "{ref}"
			(at 0 0 0)
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "{value}"
			(at 0 0 0)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Footprint" ""
			(at 0 0 0)
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(pin "1"
			(uuid "{gen_uuid()}")
		)
		(instances
			(project "WaterFlowMonitor"
				(path "/{PROJECT_UUID}"
					(reference "{ref}")
					(unit 1)
				)
			)
		)
	)"""

# ========== PWR_FLAG INSTANCES ==========
# PWR_FLAG must be placed on each power source net to satisfy ERC
# +5V PWR_FLAG at (121.92, 91.44)
# +3V3 PWR_FLAG at (157.48, 91.44)
# GND PWR_FLAG at (157.48, 119.38)

pwr_flags = [
    make_power_instance("power:PWR_FLAG", "#FLG01", 121.92, 91.44),
    make_power_instance("power:PWR_FLAG", "#FLG02", 157.48, 91.44),
    make_power_instance("power:PWR_FLAG", "#FLG03", 157.48, 119.38),
]

# Wires for PWR_FLAGs
# +5V flag: wire from (121.92, 91.44) down to +5V label position
wires.append(wire(121.92, 91.44, 121.92, 96.52))
labels.append(global_label("+5V", 121.92, 91.44, 90))

# +3V3 flag: wire from (157.48, 91.44) down to +3V3 label
wires.append(wire(157.48, 91.44, 157.48, 96.52))
labels.append(global_label("+3V3", 157.48, 91.44, 90))

# GND flag: wire from (157.48, 119.38) down
wires.append(wire(157.48, 119.38, 157.48, 121.92))
labels.append(global_label("GND", 157.48, 121.92, 270))

# ========== REMOVE DUPLICATE LABELS ==========
# We have duplicate labels for the same net at different locations.
# This is correct in KiCad - multiple global_labels with the same name
# connect the same net. No need to remove them.

# ========== ASSEMBLE THE SCHEMATIC ==========
print("Assembling schematic...")

# Build lib_symbols section - embed exact copies from standard libraries
# to avoid lib_symbol_mismatch warnings
lib_symbols_content = f"""	(lib_symbols
		(symbol "Device:R"
{device_r[len('(symbol "R"'):][1:]}		)
		(symbol "power:GND"
{power_gnd[len('(symbol "GND"'):][1:]}		)
		(symbol "power:+5V"
{power_5v[len('(symbol "+5V"'):][1:]}		)
		(symbol "power:+3V3"
{power_3v3[len('(symbol "+3V3"'):][1:]}		)
		(symbol "power:PWR_FLAG"
{power_pwr_flag[len('(symbol "PWR_FLAG"'):][1:]}		)
		(symbol "WaterFlow:ESP32-C3-0.42OLED"
{wf_esp32[len('(symbol "ESP32-C3-0.42OLED"'):][1:]}		)
		(symbol "WaterFlow:KF2EDG-2P"
{wf_kf2edg_2p[len('(symbol "KF2EDG-2P"'):][1:]}		)
		(symbol "WaterFlow:KF2EDG-3P"
{wf_kf2edg_3p[len('(symbol "KF2EDG-3P"'):][1:]}		)
		(symbol "WaterFlow:RelayModule-1CH"
{wf_relay[len('(symbol "RelayModule-1CH"'):][1:]}		)
		(symbol "WaterFlow:WaterLeakElectrode"
{wf_leak[len('(symbol "WaterLeakElectrode"'):][1:]}		)
	)
"""

# Actually, let me take a different approach to lib_symbols.
# The embedded symbols need to be EXACT copies with the correct prefix.
# Let me just prepend the library prefix and strip the outer (symbol "name" ...) wrapper.

def make_embedded_symbol(lib_prefix, sym_text):
    """Convert a library symbol definition to an embedded symbol with lib_prefix."""
    # Find the name after (symbol "
    name_start = sym_text.find('(symbol "') + len('(symbol "')
    name_end = sym_text.index('"', name_start)
    
    # Replace: (symbol "OriginalName" → (symbol "lib_prefix:OriginalName"
    # sym_text[name_end] is the closing " after the original name
    result = '(symbol "' + lib_prefix + sym_text[name_end:]
    return result

# Build lib_symbols with correct prefixes
embedded_symbols = []
embedded_symbols.append(make_embedded_symbol("Device:R", device_r))
embedded_symbols.append(make_embedded_symbol("power:GND", power_gnd))
embedded_symbols.append(make_embedded_symbol("power:+5V", power_5v))
embedded_symbols.append(make_embedded_symbol("power:+3V3", power_3v3))
embedded_symbols.append(make_embedded_symbol("power:PWR_FLAG", power_pwr_flag))
embedded_symbols.append(make_embedded_symbol("WaterFlow:ESP32-C3-0.42OLED", wf_esp32))
embedded_symbols.append(make_embedded_symbol("WaterFlow:KF2EDG-2P", wf_kf2edg_2p))
embedded_symbols.append(make_embedded_symbol("WaterFlow:KF2EDG-3P", wf_kf2edg_3p))
embedded_symbols.append(make_embedded_symbol("WaterFlow:RelayModule-1CH", wf_relay))
embedded_symbols.append(make_embedded_symbol("WaterFlow:WaterLeakElectrode", wf_leak))

lib_symbols_section = "\t(lib_symbols\n"
for sym in embedded_symbols:
    # Indent each line with one tab
    lines = sym.split("\n")
    for line in lines:
        lib_symbols_section += "\t" + line + "\n"
lib_symbols_section += "\t)\n"

# Build component instances section
components = []
components.append(make_esp32_instance(U1_X, U1_Y))
components.append(make_kf2edg_3p_instance("J1", J1_X, J1_Y, "WaterFlow_Sensor"))
components.append(make_relay_instance("K1", K1_X, K1_Y))
components.append(make_kf2edg_3p_instance("J2", J2_X, J2_Y, "UART_Connector"))
components.append(make_leak_instance("S1", S1_X, S1_Y))
components.append(make_kf2edg_2p_instance("J3", J3_X, J3_Y, "Relay_Output"))
components.append(make_resistor_instance("R1", R1_X, R1_Y, "10K"))
components.append(make_resistor_instance("R2", R2_X, R2_Y, "10K"))

# Power symbols
pwr_idx = 1
# +5V symbols at J1 VCC label and K1 VCC label
components.append(make_power_instance("power:+5V", f"#PWR{pwr_idx:02d}", 66.04, 93.98))
pwr_idx += 1
# +3V3 symbols at R1 and R2 top
components.append(make_power_instance("power:+3V3", f"#PWR{pwr_idx:02d}", 116.84, 111.76))
pwr_idx += 1
components.append(make_power_instance("power:+3V3", f"#PWR{pwr_idx:02d}", 116.84, 129.54))
pwr_idx += 1
# GND symbols
components.append(make_power_instance("power:GND", f"#PWR{pwr_idx:02d}", 66.04, 106.68))
pwr_idx += 1
components.append(make_power_instance("power:GND", f"#PWR{pwr_idx:02d}", 190.5, 106.68))
pwr_idx += 1
components.append(make_power_instance("power:GND", f"#PWR{pwr_idx:02d}", 66.04, 144.78))
pwr_idx += 1
components.append(make_power_instance("power:GND", f"#PWR{pwr_idx:02d}", 254, 104.14))
pwr_idx += 1
# PWR_FLAGs
components.extend(pwr_flags)

# Build wires section
wires_section = ""
for w in wires:
    wires_section += w + "\n"

# Build labels section
labels_section = ""
for l in labels:
    labels_section += l + "\n"

# Build junctions section
junctions_section = ""
for j in junctions:
    junctions_section += j + "\n"

# Assemble the complete schematic file
# IMPORTANT: KiCad 10 requires every ')' on its own line!
# We need to verify this in the embedded symbols.

# Fix any merged closing parens in embedded symbols
def fix_merged_parens(text):
    """Replace any '))' with ')\n\t\t)' etc."""
    # This is a simple fix - replace )) at end of line or mid-line
    result = text.replace("))", ")\n)")
    # Repeat until no more
    while "))" in result:
        result = result.replace("))", ")\n)")
    return result

# Actually, the extracted symbols from the library should already be correctly formatted.
# Let's just verify and fix if needed.

# Assemble the schematic
sch_content = f"""(kicad_sch
	(version 20260306)
	(generator "eeschema")
	(generator_version "10.0")
	(uuid "{PROJECT_UUID}")
	(paper "A4")
	(title_block
		(title "WaterFlowMonitor")
	)
{lib_symbols_section}
{wires_section}
{labels_section}
{junctions_section}
"""

# Add component instances
for comp in components:
    sch_content += comp + "\n"

# Add sheet_instances and close
sch_content += f"""	(sheet_instances
		(path "/"
			(page "1")
		)
	)
	(embedded_fonts no)
)
"""

# Fix any merged closing parens (KiCad 10 requirement)
sch_content = fix_merged_parens(sch_content)

# Write the schematic file
print(f"Writing {SCH_FILE}...")
with open(SCH_FILE, 'w') as f:
    f.write(sch_content)

print(f"Schematic written: {len(sch_content)} bytes")

# ========== GENERATE LIB TABLE FILES ==========
print("Generating library table files...")

# sym-lib-table
sym_lib_table = """(sym_lib_table
	(version 7)
	(lib
		(name "WaterFlow")
		(type "KiCad")
		(uri "${KIPRJMOD}/WaterFlow.kicad_sym")
		(options "")
		(descr "WaterFlow Monitor custom symbols")
	)
)
"""
with open(os.path.join(PROJECT_DIR, "sym-lib-table"), 'w') as f:
    f.write(sym_lib_table)
print("Written sym-lib-table")

# fp-lib-table
fp_lib_table = """(fp_lib_table
	(version 7)
	(lib
		(name "WaterFlow")
		(type "KiCad")
		(uri "${KIPRJMOD}/WaterFlow.pretty")
		(options "")
		(descr "WaterFlow Monitor custom footprints")
	)
)
"""
with open(os.path.join(PROJECT_DIR, "fp-lib-table"), 'w') as f:
    f.write(fp_lib_table)
print("Written fp-lib-table")

# ========== GENERATE MISSING FOOTPRINT FILES ==========
print("Generating missing footprint files...")

os.makedirs(PRETTY_DIR, exist_ok=True)

def make_simple_footprint(name, ref, pins, pin_pitch=2.54, drill=1.0, pad_size=1.8):
    """
    Generate a simple through-hole footprint.
    pins: list of (pin_number, pin_name)
    """
    # Calculate outline based on number of pins
    n_pins = len(pins)
    width = max((n_pins - 1) * pin_pitch + 4, 6)
    height = 5
    
    pad_entries = ""
    for i, (num, name) in enumerate(pins):
        x = (i - (n_pins - 1) / 2) * pin_pitch
        pad_entries += f"""  (pad "{num}" thru_hole circle
    (at {x} 0)
    (size {pad_size} {pad_size})
    (drill {drill})
    (layers "*.Cu" "*.Mask")
    (remove_unused_layers no)
    (uuid "{gen_uuid()}")
  )
"""
    
    return f"""(footprint "WaterFlow:{name}"
	(version 20240108)
	(generator "pcbnew")
	(generator_version "8")
	(layer "F.Cu")
	(descr "{name} footprint")
	(property "Reference" "{ref}"
		(at 0 -3.5 0)
		(layer "F.SilkS")
		(uuid "{gen_uuid()}")
		(effects
			(font
				(size 1 1)
				(thickness 0.15)
			)
		)
	)
	(property "Value" "{name}"
		(at 0 3.5 0)
		(layer "F.Fab")
		(uuid "{gen_uuid()}")
		(effects
			(font
				(size 1 1)
				(thickness 0.15)
			)
		)
	)
	(attr through_hole)
	(fp_line
		(start {-width/2} -2.5)
		(end {width/2} -2.5)
		(stroke
			(width 0.12)
			(type default)
		)
		(layer "F.SilkS")
		(uuid "{gen_uuid()}")
	)
	(fp_line
		(start {-width/2} 2.5)
		(end {width/2} 2.5)
		(stroke
			(width 0.12)
			(type default)
		)
		(layer "F.SilkS")
		(uuid "{gen_uuid()}")
	)
	(fp_line
		(start {-width/2} -2.5)
		(end {-width/2} 2.5)
		(stroke
			(width 0.12)
			(type default)
		)
		(layer "F.SilkS")
		(uuid "{gen_uuid()}")
	)
	(fp_line
		(start {width/2} -2.5)
		(end {width/2} 2.5)
		(stroke
			(width 0.12)
			(type default)
		)
		(layer "F.SilkS")
		(uuid "{gen_uuid()}")
	)
{pad_entries})
"""

# KF2EDG-2P: 2-pin terminal block
kf2edg_2p = make_simple_footprint("KF2EDG-2P", "J", [("1", "1"), ("2", "2")])
with open(os.path.join(PRETTY_DIR, "KF2EDG-2P.kicad_mod"), 'w') as f:
    f.write(kf2edg_2p)
print("Written KF2EDG-2P.kicad_mod")

# KF2EDG-3P: 3-pin terminal block
kf2edg_3p = make_simple_footprint("KF2EDG-3P", "J", [("1", "1"), ("2", "2"), ("3", "3")])
with open(os.path.join(PRETTY_DIR, "KF2EDG-3P.kicad_mod"), 'w') as f:
    f.write(kf2edg_3p)
print("Written KF2EDG-3P.kicad_mod")

# RelayModule-1CH: 6-pin (3 input + 3 output)
relay_fp = make_simple_footprint("RelayModule-1CH", "K", 
    [("1", "IN"), ("2", "VCC"), ("3", "GND"), ("4", "COM"), ("5", "NO"), ("6", "NC")])
with open(os.path.join(PRETTY_DIR, "RelayModule-1CH.kicad_mod"), 'w') as f:
    f.write(relay_fp)
print("Written RelayModule-1CH.kicad_mod")

# WaterLeakElectrode: 2-pin
leak_fp = make_simple_footprint("WaterLeakElectrode", "S", [("1", "A"), ("2", "B")])
with open(os.path.join(PRETTY_DIR, "WaterLeakElectrode.kicad_mod"), 'w') as f:
    f.write(leak_fp)
print("Written WaterLeakElectrode.kicad_mod")

# ========== UPDATE PROJECT FILE ==========
# Update .kicad_pro to include library references
print("Updating project file...")
with open(PRO_FILE, 'r') as f:
    pro_content = f.read()

import json
pro_data = json.loads(pro_content)
pro_data["libraries"] = {
    "pinned_footprint_libs": ["WaterFlow"],
    "pinned_symbol_libs": ["WaterFlow"]
}
with open(PRO_FILE, 'w') as f:
    json.dump(pro_data, f, indent=2)
print("Updated .kicad_pro")

print("\n=== Generation complete! ===")
print(f"Files written:")
print(f"  {SCH_FILE}")
print(f"  {os.path.join(PROJECT_DIR, 'sym-lib-table')}")
print(f"  {os.path.join(PROJECT_DIR, 'fp-lib-table')}")
print(f"  {os.path.join(PRETTY_DIR, 'KF2EDG-2P.kicad_mod')}")
print(f"  {os.path.join(PRETTY_DIR, 'KF2EDG-3P.kicad_mod')}")
print(f"  {os.path.join(PRETTY_DIR, 'RelayModule-1CH.kicad_mod')}")
print(f"  {os.path.join(PRETTY_DIR, 'WaterLeakElectrode.kicad_mod')}")
