#!/usr/bin/env python3
"""Generate a corrected WaterFlowMonitor.kicad_sch with proper pin coordinates.

Key insight: KiCad schematic Y-axis is inverted from symbol coordinates.
  sch_y = component_y - symbol_y
"""

import uuid

SCH_UUID = "a1b2c3d4-5e6f-7890-abcd-ef1234567890"

def new_uuid():
    return str(uuid.uuid4())

# Read existing file to extract lib_symbols
with open('/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch', 'r') as f:
    existing = f.read()

lib_start = existing.find('(lib_symbols')
depth = 0
lib_end = None
for i in range(lib_start, len(existing)):
    if existing[i] == '(':
        depth += 1
    elif existing[i] == ')':
        depth -= 1
        if depth == 0:
            lib_end = i + 1
            break
lib_symbols = existing[lib_start:lib_end]

# ============================================================================
# Pin position helper
# ============================================================================
def pin_pos(comp_x, comp_y, pin_dx, pin_dy):
    """Calculate pin connection point in schematic coordinates."""
    return (round(comp_x + pin_dx, 2), round(comp_y - pin_dy, 2))

# ============================================================================
# Component positions
# ============================================================================
U1 = (127.0, 101.6)     # ESP32-C3-0.42OLED
J1 = (63.5, 96.52)      # KF2EDG-3P (water flow sensor)
K1 = (190.5, 101.6)     # RelayModule-1CH
J2 = (241.3, 101.6)     # KF2EDG-3P (relay output)
S1 = (63.5, 149.86)     # WaterLeakElectrode
R1 = (88.9, 137.16)     # R 10K (rotation 90)
J3 = (190.5, 149.86)    # KF2EDG-2P (UART)
R2 = (149.86, 137.16)   # R 10K (rotation 90)

# ============================================================================
# Pin positions (calculated with Y inversion)
# ============================================================================

# U1 pins
u1 = {}
u1["1"]  = pin_pos(*U1, -12.7,  8.89)  # 5V
u1["2"]  = pin_pos(*U1, -12.7,  6.35)  # GPO0
u1["3"]  = pin_pos(*U1, -12.7,  3.81)  # GPO1
u1["4"]  = pin_pos(*U1, -12.7,  1.27)  # GPO2
u1["5"]  = pin_pos(*U1, -12.7, -1.27)  # GPO3
u1["6"]  = pin_pos(*U1, -12.7, -3.81)  # GPO4
u1["7"]  = pin_pos(*U1, -12.7, -6.35)  # GPO5/SDA
u1["8"]  = pin_pos(*U1, -12.7, -8.89)  # GPO6/SCL
u1["9"]  = pin_pos(*U1,  12.7,  8.89)  # 3V3
u1["10"] = pin_pos(*U1,  12.7,  6.35)  # GPO10/RX
u1["11"] = pin_pos(*U1,  12.7,  3.81)  # GPO20/TX
u1["12"] = pin_pos(*U1,  12.7,  1.27)  # GPO21
u1["13"] = pin_pos(*U1,  12.7, -1.27)  # GND
u1["14"] = pin_pos(*U1,  12.7, -3.81)  # GPO9/BOOT
u1["15"] = pin_pos(*U1,  12.7, -6.35)  # GPO8
u1["16"] = pin_pos(*U1,  12.7, -8.89)  # GND

# J1 pins (KF2EDG-3P)
j1 = {}
j1["1"] = pin_pos(*J1, -5.08,  2.54)  # VCC
j1["2"] = pin_pos(*J1, -5.08,  0)     # SIG
j1["3"] = pin_pos(*J1, -5.08, -2.54)  # GND

# K1 pins (RelayModule-1CH)
k1 = {}
k1["1"] = pin_pos(*K1, -10.16,  5.08)  # IN
k1["2"] = pin_pos(*K1, -10.16,  0)     # VCC
k1["3"] = pin_pos(*K1, -10.16, -5.08)  # GND
k1["4"] = pin_pos(*K1,  10.16,  5.08)  # COM
k1["5"] = pin_pos(*K1,  10.16,  0)     # NO
k1["6"] = pin_pos(*K1,  10.16, -5.08)  # NC

# J2 pins (KF2EDG-3P)
j2 = {}
j2["1"] = pin_pos(*J2, -5.08,  2.54)  # VCC
j2["2"] = pin_pos(*J2, -5.08,  0)     # SIG
j2["3"] = pin_pos(*J2, -5.08, -2.54)  # GND

# S1 pins (WaterLeakElectrode)
s1 = {}
s1["1"] = pin_pos(*S1, -5.08,  0)     # A
s1["2"] = pin_pos(*S1, -5.08, -2.54)  # B

# R1 pins (Device:R at rotation 90)
# At rot 90: pin1 originally at (-5.08, 0, 0) → becomes (0, 5.08) in sch space
# pin2 originally at (5.08, 0, 180) → becomes (0, -5.08) in sch space
r1_pin1 = (R1[0], round(R1[1] + 5.08, 2))  # top → +3V3
r1_pin2 = (R1[0], round(R1[1] - 5.08, 2))  # bottom → LEAK_SIG

# R2 pins
r2_pin1 = (R2[0], round(R2[1] + 5.08, 2))  # top → +3V3
r2_pin2 = (R2[0], round(R2[1] - 5.08, 2))  # bottom → BOOT_PULLUP

# J3 pins (KF2EDG-2P)
j3 = {}
j3["1"] = pin_pos(*J3, -5.08,  0)     # RX
j3["2"] = pin_pos(*J3, -5.08, -2.54)  # TX

# ============================================================================
# Helper functions for generating S-expression elements
# ============================================================================

def fmt(x):
    """Format coordinate, removing unnecessary decimals."""
    if x == int(x):
        return str(int(x))
    s = f"{x:.2f}"
    # Remove trailing zeros after decimal but keep at least one
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s

def wire(x1, y1, x2, y2):
    """Generate a wire element."""
    return f'''\t(wire
\t\t(pts
\t\t\t(xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)})
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type solid)
\t\t)
\t\t(uuid "{new_uuid()}")
\t)'''

def label(name, x, y, justify="left"):
    """Generate a label element."""
    j = f"\n\t\t\t(justify {justify} bottom)" if justify else ""
    return f'''\t(label "{name}"
\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t){j}
\t\t)
\t\t(uuid "{new_uuid()}")
\t)'''

def power_port(lib_id, value, ref, x, y):
    """Generate a power port symbol instance."""
    return f'''\t(symbol
\t\t(lib_id "{lib_id}")
\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{new_uuid()}")
\t\t(property "Reference" "{ref}"
\t\t\t(at {fmt(x*2)} {fmt((y-5.08)*2)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t))
\t\t)
\t\t(property "Value" "{value}"
\t\t\t(at {fmt(x*2)} {fmt((y-2.54)*2)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t))
\t\t)
\t\t(property "Footprint" ""
\t\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Datasheet" "~"
\t\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(pin "1"
\t\t\t(uuid "{new_uuid()}")
\t\t)
\t\t(instances
\t\t\t(project "WaterFlowMonitor"
\t\t\t\t(path "/{SCH_UUID}"
\t\t\t\t\t(reference "{ref}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''

def no_connect(x, y):
    """Generate a no-connect flag."""
    return f'''\t(no_connect
\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t(uuid "{new_uuid()}")
\t)'''

def junction(x, y):
    """Generate a junction point."""
    return f'''\t(junction
\t\t(at {fmt(x)} {fmt(y)})
\t\t(diameter 1.016)
\t\t(color 0 0 0 0)
\t\t(uuid "{new_uuid()}")
\t)'''

# ============================================================================
# Design the wiring
# ============================================================================

# Wire extension length from pin
WIRE_EXT = 5.08  # standard extension

wires = []
labels_list = []
power_ports_list = []
junctions = []
no_connects = []

pwr_count = 0
def next_pwr():
    global pwr_count
    pwr_count += 1
    return f"#PWR{pwr_count:02d}"

# --- U1 Left side connections ---

# Pin 1 (5V) → +5V
wire_end_x = u1["1"][0] - WIRE_EXT
wires.append(wire(u1["1"][0], u1["1"][1], wire_end_x, u1["1"][1]))
power_ports_list.append(power_port("power:+5V", "+5V", next_pwr(), wire_end_x, u1["1"][1]))

# Pin 2 (GPO0) → no connect
wire_end_x = u1["2"][0] - WIRE_EXT
wires.append(wire(u1["2"][0], u1["2"][1], wire_end_x, u1["2"][1]))
no_connects.append(no_connect(wire_end_x, u1["2"][1]))

# Pin 3 (GPO1) → FLOW_SIG
wire_end_x = u1["3"][0] - WIRE_EXT
wires.append(wire(u1["3"][0], u1["3"][1], wire_end_x, u1["3"][1]))
labels_list.append(label("FLOW_SIG", wire_end_x, u1["3"][1], "right"))

# Pin 4 (GPO2) → RELAY_CTL
wire_end_x = u1["4"][0] - WIRE_EXT
wires.append(wire(u1["4"][0], u1["4"][1], wire_end_x, u1["4"][1]))
labels_list.append(label("RELAY_CTL", wire_end_x, u1["4"][1], "right"))

# Pin 5 (GPO3) → no connect (reserved)
wire_end_x = u1["5"][0] - WIRE_EXT
wires.append(wire(u1["5"][0], u1["5"][1], wire_end_x, u1["5"][1]))
no_connects.append(no_connect(wire_end_x, u1["5"][1]))

# Pin 6 (GPO4) → LEAK_SIG
wire_end_x = u1["6"][0] - WIRE_EXT
wires.append(wire(u1["6"][0], u1["6"][1], wire_end_x, u1["6"][1]))
labels_list.append(label("LEAK_SIG", wire_end_x, u1["6"][1], "right"))

# Pin 7 (GPO5/SDA) → no connect (internal OLED I2C)
wire_end_x = u1["7"][0] - WIRE_EXT
wires.append(wire(u1["7"][0], u1["7"][1], wire_end_x, u1["7"][1]))
no_connects.append(no_connect(wire_end_x, u1["7"][1]))

# Pin 8 (GPO6/SCL) → no connect (internal OLED I2C)
wire_end_x = u1["8"][0] - WIRE_EXT
wires.append(wire(u1["8"][0], u1["8"][1], wire_end_x, u1["8"][1]))
no_connects.append(no_connect(wire_end_x, u1["8"][1]))

# --- U1 Right side connections ---

# Pin 9 (3V3) → +3V3
wire_end_x = u1["9"][0] + WIRE_EXT
wires.append(wire(u1["9"][0], u1["9"][1], wire_end_x, u1["9"][1]))
power_ports_list.append(power_port("power:+3V3", "+3V3", next_pwr(), wire_end_x, u1["9"][1]))

# Pin 10 (GPO10/RX) → UART_RX
wire_end_x = u1["10"][0] + WIRE_EXT
wires.append(wire(u1["10"][0], u1["10"][1], wire_end_x, u1["10"][1]))
labels_list.append(label("UART_RX", wire_end_x, u1["10"][1], "left"))

# Pin 11 (GPO20/TX) → UART_TX
wire_end_x = u1["11"][0] + WIRE_EXT
wires.append(wire(u1["11"][0], u1["11"][1], wire_end_x, u1["11"][1]))
labels_list.append(label("UART_TX", wire_end_x, u1["11"][1], "left"))

# Pin 12 (GPO21) → no connect
wire_end_x = u1["12"][0] + WIRE_EXT
wires.append(wire(u1["12"][0], u1["12"][1], wire_end_x, u1["12"][1]))
no_connects.append(no_connect(wire_end_x, u1["12"][1]))

# Pin 13 (GND) → GND
wire_end_x = u1["13"][0] + WIRE_EXT
wires.append(wire(u1["13"][0], u1["13"][1], wire_end_x, u1["13"][1]))
power_ports_list.append(power_port("power:GND", "GND", next_pwr(), wire_end_x, u1["13"][1]))

# Pin 14 (GPO9/BOOT) → BOOT_PULLUP (via R2 pull-up to +3V3)
wire_end_x = u1["14"][0] + WIRE_EXT
wires.append(wire(u1["14"][0], u1["14"][1], wire_end_x, u1["14"][1]))
labels_list.append(label("BOOT_PULLUP", wire_end_x, u1["14"][1], "left"))

# Pin 15 (GPO8) → no connect
wire_end_x = u1["15"][0] + WIRE_EXT
wires.append(wire(u1["15"][0], u1["15"][1], wire_end_x, u1["15"][1]))
no_connects.append(no_connect(wire_end_x, u1["15"][1]))

# Pin 16 (GND) → GND
wire_end_x = u1["16"][0] + WIRE_EXT
wires.append(wire(u1["16"][0], u1["16"][1], wire_end_x, u1["16"][1]))
power_ports_list.append(power_port("power:GND", "GND", next_pwr(), wire_end_x, u1["16"][1]))

# --- J1 (Water Flow Sensor) connections ---

# Pin 1 (VCC) → +5V
wire_end_x = j1["1"][0] - WIRE_EXT
wires.append(wire(j1["1"][0], j1["1"][1], wire_end_x, j1["1"][1]))
power_ports_list.append(power_port("power:+5V", "+5V", next_pwr(), wire_end_x, j1["1"][1]))

# Pin 2 (SIG) → FLOW_SIG
wire_end_x = j1["2"][0] - WIRE_EXT
wires.append(wire(j1["2"][0], j1["2"][1], wire_end_x, j1["2"][1]))
labels_list.append(label("FLOW_SIG", wire_end_x, j1["2"][1], "right"))

# Pin 3 (GND) → GND
wire_end_x = j1["3"][0] - WIRE_EXT
wires.append(wire(j1["3"][0], j1["3"][1], wire_end_x, j1["3"][1]))
power_ports_list.append(power_port("power:GND", "GND", next_pwr(), wire_end_x, j1["3"][1]))

# --- K1 (Relay) connections ---

# Pin 1 (IN) → RELAY_CTL
wire_end_x = k1["1"][0] - WIRE_EXT
wires.append(wire(k1["1"][0], k1["1"][1], wire_end_x, k1["1"][1]))
labels_list.append(label("RELAY_CTL", wire_end_x, k1["1"][1], "right"))

# Pin 2 (VCC) → +5V
wire_end_x = k1["2"][0] - WIRE_EXT
wires.append(wire(k1["2"][0], k1["2"][1], wire_end_x, k1["2"][1]))
power_ports_list.append(power_port("power:+5V", "+5V", next_pwr(), wire_end_x, k1["2"][1]))

# Pin 3 (GND) → GND
wire_end_x = k1["3"][0] - WIRE_EXT
wires.append(wire(k1["3"][0], k1["3"][1], wire_end_x, k1["3"][1]))
power_ports_list.append(power_port("power:GND", "GND", next_pwr(), wire_end_x, k1["3"][1]))

# Pin 4 (COM) → RELAY_COM
wire_end_x = k1["4"][0] + WIRE_EXT
wires.append(wire(k1["4"][0], k1["4"][1], wire_end_x, k1["4"][1]))
labels_list.append(label("RELAY_COM", wire_end_x, k1["4"][1], "left"))

# Pin 5 (NO) → RELAY_NO
wire_end_x = k1["5"][0] + WIRE_EXT
wires.append(wire(k1["5"][0], k1["5"][1], wire_end_x, k1["5"][1]))
labels_list.append(label("RELAY_NO", wire_end_x, k1["5"][1], "left"))

# Pin 6 (NC) → RELAY_NC
wire_end_x = k1["6"][0] + WIRE_EXT
wires.append(wire(k1["6"][0], k1["6"][1], wire_end_x, k1["6"][1]))
labels_list.append(label("RELAY_NC", wire_end_x, k1["6"][1], "left"))

# --- J2 (Relay Output) connections ---

# Pin 1 (VCC) → RELAY_COM
wire_end_x = j2["1"][0] - WIRE_EXT
wires.append(wire(j2["1"][0], j2["1"][1], wire_end_x, j2["1"][1]))
labels_list.append(label("RELAY_COM", wire_end_x, j2["1"][1], "right"))

# Pin 2 (SIG) → RELAY_NO
wire_end_x = j2["2"][0] - WIRE_EXT
wires.append(wire(j2["2"][0], j2["2"][1], wire_end_x, j2["2"][1]))
labels_list.append(label("RELAY_NO", wire_end_x, j2["2"][1], "right"))

# Pin 3 (GND) → RELAY_NC
wire_end_x = j2["3"][0] - WIRE_EXT
wires.append(wire(j2["3"][0], j2["3"][1], wire_end_x, j2["3"][1]))
labels_list.append(label("RELAY_NC", wire_end_x, j2["3"][1], "right"))

# --- S1 (Water Leak Electrode) connections ---

# Pin 1 (A) → wire to junction, then R1 bottom + LEAK_SIG label
# S1 pin A → junction point
junc_x = s1["1"][0] - WIRE_EXT
wires.append(wire(s1["1"][0], s1["1"][1], junc_x, s1["1"][1]))
junctions.append(junction(junc_x, s1["1"][1]))

# Junction → R1 bottom (pin2)
wires.append(wire(junc_x, s1["1"][1], r1_pin2[0], r1_pin2[1]))
# Wire from junction up to R1 bottom
wires.append(wire(r1_pin2[0], r1_pin2[1], r1_pin2[0], s1["1"][1]))

# R1 top (pin1) → +3V3
wires.append(wire(r1_pin1[0], r1_pin1[1], r1_pin1[0], r1_pin1[1] + 5.08))
power_ports_list.append(power_port("power:+3V3", "+3V3", next_pwr(), r1_pin1[0], r1_pin1[1] + 5.08))

# Junction → LEAK_SIG label
labels_list.append(label("LEAK_SIG", junc_x, s1["1"][1], "right"))

# S1 Pin 2 (B) → GND
wire_end_x = s1["2"][0] - WIRE_EXT
wires.append(wire(s1["2"][0], s1["2"][1], wire_end_x, s1["2"][1]))
power_ports_list.append(power_port("power:GND", "GND", next_pwr(), wire_end_x, s1["2"][1]))

# --- R2 (BOOT pull-up) connections ---

# R2 top (pin1) → +3V3
wires.append(wire(r2_pin1[0], r2_pin1[1], r2_pin1[0], r2_pin1[1] + 5.08))
power_ports_list.append(power_port("power:+3V3", "+3V3", next_pwr(), r2_pin1[0], r2_pin1[1] + 5.08))

# R2 bottom (pin2) → BOOT_PULLUP label
labels_list.append(label("BOOT_PULLUP", r2_pin2[0], r2_pin2[1], "left"))

# Wire from R2 bottom to a point for the label
wires.append(wire(r2_pin2[0], r2_pin2[1], r2_pin2[0] - 5.08, r2_pin2[1]))

# --- J3 (UART) connections ---

# Pin 1 (RX) → UART_RX
wire_end_x = j3["1"][0] - WIRE_EXT
wires.append(wire(j3["1"][0], j3["1"][1], wire_end_x, j3["1"][1]))
labels_list.append(label("UART_RX", wire_end_x, j3["1"][1], "right"))

# Pin 2 (TX) → UART_TX
wire_end_x = j3["2"][0] - WIRE_EXT
wires.append(wire(j3["2"][0], j3["2"][1], wire_end_x, j3["2"][1]))
labels_list.append(label("UART_TX", wire_end_x, j3["2"][1], "right"))

# ============================================================================
# Component instances (reuse UUIDs from existing file where possible)
# ============================================================================

def component(lib_id, ref, value, footprint, x, y, rotation, pin_uuids):
    """Generate a component symbol instance."""
    pins_str = ""
    for pnum, puuid in pin_uuids:
        pins_str += f'''\t\t(pin "{pnum}"
\t\t\t(uuid "{puuid}")
\t\t)
'''
    rot_str = f"\n\t\t(convert_to_kicadzone no)" if rotation != 0 else ""
    return f'''\t(symbol
\t\t(lib_id "{lib_id}")
\t\t(at {fmt(x)} {fmt(y)} {rotation})
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{new_uuid()}")
\t\t(property "Reference" "{ref}"
\t\t\t(at {fmt(x*2)} {fmt(y*2)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t))
\t\t)
\t\t(property "Value" "{value}"
\t\t\t(at {fmt(x*2)} {fmt(y*2)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t))
\t\t)
\t\t(property "Footprint" "{footprint}"
\t\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Datasheet" "~"
\t\t\t(at {fmt(x)} {fmt(y)} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
{pins_str}\t\t(instances
\t\t\t(project "WaterFlowMonitor"
\t\t\t\t(path "/{SCH_UUID}"
\t\t\t\t\t(reference "{ref}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''

# Generate pin UUIDs for each component
def make_pin_uuids(pin_count):
    return [(str(i+1), new_uuid()) for i in range(pin_count)]

components = []
components.append(component("WaterFlow:ESP32-C3-0.42OLED", "U1", "ESP32-C3-0.42OLED",
    "WaterFlow:ESP32-C3-0.42OLED", *U1, 0, make_pin_uuids(16)))
components.append(component("WaterFlow:KF2EDG-3P", "J1", "KF2EDG-3P",
    "WaterFlow:KF2EDG-3P", *J1, 0, make_pin_uuids(3)))
components.append(component("WaterFlow:RelayModule-1CH", "K1", "RelayModule-1CH",
    "WaterFlow:RelayModule-1CH", *K1, 0, make_pin_uuids(6)))
components.append(component("WaterFlow:KF2EDG-3P", "J2", "KF2EDG-3P",
    "WaterFlow:KF2EDG-3P", *J2, 0, make_pin_uuids(3)))
components.append(component("WaterFlow:WaterLeakElectrode", "S1", "WaterLeakElectrode",
    "WaterFlow:WaterLeakElectrode", *S1, 0, make_pin_uuids(2)))
components.append(component("Device:R", "R1", "10K",
    "Resistor_SMD:R_0805_2012Metric", *R1, 90, make_pin_uuids(2)))
components.append(component("WaterFlow:KF2EDG-2P", "J3", "KF2EDG-2P",
    "WaterFlow:KF2EDG-2P", *J3, 0, make_pin_uuids(2)))
components.append(component("Device:R", "R2", "10K",
    "Resistor_SMD:R_0805_2012Metric", *R2, 90, make_pin_uuids(2)))

# ============================================================================
# Assemble the complete schematic
# ============================================================================

sch = f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{SCH_UUID}")
\t(paper "A4")
\t(title_block
\t\t(title "WaterFlowMonitor")
\t)
\t{lib_symbols}
'''

# Junctions
for j in junctions:
    sch += j + "\n"

# Wires
for w in wires:
    sch += w + "\n"

# Labels
for l in labels_list:
    sch += l + "\n"

# No-connect flags
for nc in no_connects:
    sch += nc + "\n"

# Components
for c in components:
    sch += c + "\n"

# Power ports
for p in power_ports_list:
    sch += p + "\n"

# Sheet instances and closing
sch += f'''\t(sheet_instances
\t\t(path "/"
\t\t\t(page "1")
\t\t)
\t)
\t(embedded_fonts no)
)
'''

# Write output
with open('/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch', 'w') as f:
    f.write(sch)

print(f"Schematic written successfully!")
print(f"Wires: {len(wires)}")
print(f"Labels: {len(labels_list)}")
print(f"Power ports: {len(power_ports_list)}")
print(f"Junctions: {len(junctions)}")
print(f"No-connects: {len(no_connects)}")
print(f"Components: {len(components)}")

# Verify paren balance
depth = 0
for ch in sch:
    if ch == '(':
        depth += 1
    elif ch == ')':
        depth -= 1
print(f"Paren balance: {depth} (should be 0)")
