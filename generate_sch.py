#!/usr/bin/env python3
"""Generate complete KiCad schematic for Water Flow Monitor project."""

import uuid
import os

def gen_uuid():
    return str(uuid.uuid4())

# Project UUID (fixed root)
SCH_UUID = "e6596a86-7a4d-4c82-b889-2f5e9e8a0d01"

# Component positions (in mm, KiCad schematic uses 0.1mm = 1 mil internally in some versions)
# Using inch-based coordinates for KiCad (1 unit = 0.254mm = 10mil in schematic)
# Actually KiCad schematic uses mm directly in version 20240108

# Let me use a coordinate system in mm
# A4 landscape: ~277mm x 190mm usable area
# Place ESP32 at center

class SchWriter:
    def __init__(self):
        self.lines = []
        self.symbol_libs = set()
        self.power_symbols = {}
        
    def add_line(self, line):
        self.lines.append(line)
        
    def write_power_symbol(self, ref, value, x, y, orientation=0):
        """Write a power symbol (GND, +5V, +3V3)."""
        uid = gen_uuid()
        lib_name = "power"
        
        if value == "GND":
            lib_id = "power:GND"
        elif value == "+5V":
            lib_id = "power:+5V"
        elif value == "+3V3":
            lib_id = "power:+3V3"
        else:
            lib_id = f"power:{value}"
        
        # Power symbols point down (GND) or up (+V)
        # rotation: 0=right, 900=up, 1800=left, 2700=down
        
        self.add_line(f'  (symbol (lib_id "{lib_id}") (at {x} {y} {orientation})')
        self.add_line(f'    (in_bom yes) (on_board yes) (dnp no)')
        self.add_line(f'    (uuid {uid})')
        self.add_line(f'    (property "Reference" "{ref}" (at 0 {3.81 if orientation == 0 else -3.81} 0)')
        self.add_line(f'      (effects (font (size 1.27 1.27)) hide)')
        self.add_line(f'    )')
        self.add_line(f'    (property "Value" "{value}" (at 0 {3.556 if value.startswith("+") else -3.81} 0)')
        self.add_line(f'      (effects (font (size 1.27 1.27)))')
        self.add_line(f'    )')
        self.add_line(f'    (property "Footprint" "" (at 0 0 0)')
        self.add_line(f'      (effects (font (size 1.27 1.27)) hide)')
        self.add_line(f'    )')
        self.add_line(f'    (property "Datasheet" "" (at 0 0 0)')
        self.add_line(f'      (effects (font (size 1.27 1.27)) hide)')
        self.add_line(f'    )')
        
        # Pin - for power symbols, the pin connects at position
        pin_uid = gen_uuid()
        if value == "GND":
            # GND pin points up (connects to wire above)
            self.add_line(f'    (pin "1" (uuid {pin_uid}))')
        else:
            # VCC pins point down (connect to wire below)
            self.add_line(f'    (pin "1" (uuid {pin_uid}))')
        self.add_line(f'    (instances')
        self.add_line(f'      (project "WaterFlowMonitor"')
        self.add_line(f'        (path "/{SCH_UUID}"')
        self.add_line(f'          (reference "{ref}") (unit 1) (value "{value}")')
        self.add_line(f'        )')
        self.add_line(f'      )')
        self.add_line(f'    )')
        self.add_line(f'  )')
        
        self.power_symbols[ref] = (x, y, uid)
        return uid


def generate_schematic():
    w = SchWriter()
    
    # Header
    w.add_line('(kicad_sch')
    w.add_line('  (version 20240108)')
    w.add_line('  (generator "eeschema")')
    w.add_line(f'  (uuid {SCH_UUID})')
    w.add_line('  (paper "A4")')
    w.add_line('  (title_block')
    w.add_line('    (title "Water Flow Monitor")')
    w.add_line('    (date "2026-05-05")')
    w.add_line('    (rev "1.0")')
    w.add_line('    (company "Casey")')
    w.add_line('  )')
    
    # ============ LIB_SYMBOLS ============
    w.add_line('  (lib_symbols')
    
    # ESP32-C3-0.42OLED
    esp32_uid = gen_uuid()
    w.add_line('    (symbol "WaterFlow:ESP32-C3-0.42OLED"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {esp32_uid})')
    w.add_line('      (property "Reference" "U" (at 0 1.27 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "ESP32-C3-0.42OLED" (at 0 -1.27 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "WaterFlow:ESP32-C3-0.42OLED" (at 0 -3.81 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "Datasheet" "https://github.com/01Space/ESP32-C3-0.42OLED" (at 0 -6.35 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "ki_description" "ESP32-C3 0.42in OLED Development Board (01Space C3F4H4), USB-C, 16-pin 2.54mm pitch" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "ESP32-C3-0.42OLED_0_1"')
    w.add_line('        (rectangle (start -10.16 16.51) (end 10.16 -16.51)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type background)))')
    w.add_line('      )')
    w.add_line('      (symbol "ESP32-C3-0.42OLED_1_1"')
    
    # Left side pins (input side)
    pins_left = [
        (1, "5V", "power_in", 15.24),
        (2, "GPO0", "bidirectional", 12.7),
        (3, "GPO1", "bidirectional", 10.16),
        (4, "GPO2", "bidirectional", 7.62),
        (5, "GPO3", "bidirectional", 5.08),
        (6, "GPO4", "bidirectional", 2.54),
        (7, "GPO5/SDA", "bidirectional", 0),
        (8, "GPO6/SCL", "bidirectional", -2.54),
    ]
    for num, name, etype, ypos in pins_left:
        name_escaped = name.replace("/", "{slash}")
        w.add_line(f'        (pin {etype} line (at -12.7 {ypos} 0) (length 2.54)')
        w.add_line(f'          (name "{name_escaped}" (effects (font (size 1.27 1.27))))')
        w.add_line(f'          (number "{num}" (effects (font (size 1.27 1.27)))))')
    
    # Right side pins
    pins_right = [
        (9, "3V3", "power_in", 15.24),
        (10, "GPO10/RX", "bidirectional", 12.7),
        (11, "GPO20/TX", "bidirectional", 10.16),
        (12, "GPO21", "bidirectional", 7.62),
        (13, "GND", "power_in", 5.08),
        (14, "GPO9/BOOT", "bidirectional", 2.54),
        (15, "GPO8", "bidirectional", 0),
        (16, "GND", "power_in", -2.54),
    ]
    for num, name, etype, ypos in pins_right:
        name_escaped = name.replace("/", "{slash}")
        w.add_line(f'        (pin {etype} line (at 12.7 {ypos} 180) (length 2.54)')
        w.add_line(f'          (name "{name_escaped}" (effects (font (size 1.27 1.27))))')
        w.add_line(f'          (number "{num}" (effects (font (size 1.27 1.27)))))')
    
    w.add_line('      )')
    w.add_line('    )')
    
    # KF2EDG-3P
    w.add_line('    (symbol "WaterFlow:KF2EDG-3P"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {gen_uuid()})')
    w.add_line('      (property "Reference" "J" (at 0 5.08 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "KF2EDG-3P" (at 0 -5.08 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "Datasheet" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "ki_description" "KF2EDG 3-pin screw terminal block, 2.54mm pitch" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "KF2EDG-3P_1_1"')
    w.add_line('        (rectangle (start -2.54 3.81) (end 2.54 -3.81)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type background)))')
    w.add_line('        (pin passive line (at -5.08 2.54 0) (length 2.54)')
    w.add_line('          (name "1" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "1" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at -5.08 0 0) (length 2.54)')
    w.add_line('          (name "2" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "2" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at -5.08 -2.54 0) (length 2.54)')
    w.add_line('          (name "3" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "3" (effects (font (size 1.27 1.27)))))')
    w.add_line('      )')
    w.add_line('    )')
    
    # KF2EDG-2P
    w.add_line('    (symbol "WaterFlow:KF2EDG-2P"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {gen_uuid()})')
    w.add_line('      (property "Reference" "J" (at 0 3.81 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "KF2EDG-2P" (at 0 -3.81 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "Datasheet" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "ki_description" "KF2EDG 2-pin screw terminal block, 2.54mm pitch" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "KF2EDG-2P_1_1"')
    w.add_line('        (rectangle (start -2.54 2.54) (end 2.54 -2.54)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type background)))')
    w.add_line('        (pin passive line (at -5.08 1.27 0) (length 2.54)')
    w.add_line('          (name "1" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "1" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at -5.08 -1.27 0) (length 2.54)')
    w.add_line('          (name "2" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "2" (effects (font (size 1.27 1.27)))))')
    w.add_line('      )')
    w.add_line('    )')
    
    # RelayModule-1CH
    w.add_line('    (symbol "WaterFlow:RelayModule-1CH"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {gen_uuid()})')
    w.add_line('      (property "Reference" "K" (at 0 6.35 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "RelayModule-1CH" (at 0 -6.35 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "Datasheet" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "ki_description" "Single-channel relay module, DC 3.3-5V control" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "RelayModule-1CH_1_1"')
    w.add_line('        (rectangle (start -5.08 5.08) (end 5.08 -5.08)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type background)))')
    w.add_line('        (pin input line (at -7.62 3.81 0) (length 2.54)')
    w.add_line('          (name "IN" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "1" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin power_in line (at -7.62 1.27 0) (length 2.54)')
    w.add_line('          (name "VCC" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "2" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin power_in line (at -7.62 -1.27 0) (length 2.54)')
    w.add_line('          (name "GND" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "3" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at 7.62 3.81 180) (length 2.54)')
    w.add_line('          (name "COM" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "4" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at 7.62 1.27 180) (length 2.54)')
    w.add_line('          (name "NO" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "5" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at 7.62 -1.27 180) (length 2.54)')
    w.add_line('          (name "NC" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "6" (effects (font (size 1.27 1.27)))))')
    w.add_line('      )')
    w.add_line('    )')
    
    # WaterLeakElectrode
    w.add_line('    (symbol "WaterFlow:WaterLeakElectrode"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {gen_uuid()})')
    w.add_line('      (property "Reference" "S" (at 0 3.81 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "WaterLeakElectrode" (at 0 -3.81 0)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "Datasheet" "" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (property "ki_description" "Stainless steel water leak detection electrode" (at 0 0 0)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "WaterLeakElectrode_1_1"')
    w.add_line('        (circle (center 0 0) (radius 1.27)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type none)))')
    w.add_line('        (pin passive line (at -3.81 1.27 0) (length 2.54)')
    w.add_line('          (name "A" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "1" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at -3.81 -1.27 0) (length 2.54)')
    w.add_line('          (name "B" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "2" (effects (font (size 1.27 1.27)))))')
    w.add_line('      )')
    w.add_line('    )')
    
    # Device:R
    w.add_line('    (symbol "Device:R"')
    w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'      (uuid {gen_uuid()})')
    w.add_line('      (property "Reference" "R" (at 2.032 0 90)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Value" "R" (at 0 0 90)')
    w.add_line('        (effects (font (size 1.27 1.27))))')
    w.add_line('      (property "Footprint" "" (at -1.778 0 90)')
    w.add_line('        (effects (font (size 1.27 1.27)) hide))')
    w.add_line('      (symbol "R_1_1"')
    w.add_line('        (rectangle (start -1.016 -2.54) (end 1.016 2.54)')
    w.add_line('          (stroke (width 0.254) (type default)) (fill (type none)))')
    w.add_line('        (pin passive line (at 0 3.81 270) (length 1.27)')
    w.add_line('          (name "" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "1" (effects (font (size 1.27 1.27)))))')
    w.add_line('        (pin passive line (at 0 -3.81 90) (length 1.27)')
    w.add_line('          (name "" (effects (font (size 1.27 1.27))))')
    w.add_line('          (number "2" (effects (font (size 1.27 1.27)))))')
    w.add_line('      )')
    w.add_line('    )')
    
    # Power symbols
    for pwr in ["power:+5V", "power:+3V3", "power:GND"]:
        pwr_name = pwr.split(":")[1]
        w.add_line(f'    (symbol "{pwr}"')
        w.add_line('      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)')
        w.add_line(f'      (uuid {gen_uuid()})')
        w.add_line('      (property "Reference" "#PWR" (at 0 -3.81 0)')
        w.add_line('        (effects (font (size 1.27 1.27)) hide))')
        w.add_line(f'      (property "Value" "{pwr_name}" (at 0 3.556 0)')
        w.add_line('        (effects (font (size 1.27 1.27))))')
        w.add_line('      (property "Footprint" "" (at 0 0 0)')
        w.add_line('        (effects (font (size 1.27 1.27)) hide))')
        w.add_line('      (property "Datasheet" "" (at 0 0 0)')
        w.add_line('        (effects (font (size 1.27 1.27)) hide))')
        w.add_line(f'      (symbol "{pwr_name}_1_1"')
        w.add_line(f'        (pin power_in line (at 0 0 90) (length 0) hide')
        w.add_line(f'          (name "{pwr_name}" (effects (font (size 1.27 1.27))))')
        w.add_line(f'          (number "1" (effects (font (size 1.27 1.27)))))')
        if pwr_name.startswith("+"):
            w.add_line('        (polyline (pts (xy -0.762 1.27) (xy 0 2.54))')
            w.add_line('          (stroke (width 0) (type default)) (fill (type none)))')
            w.add_line('        (polyline (pts (xy 0 0) (xy 0 2.54))')
            w.add_line('          (stroke (width 0) (type default)) (fill (type none)))')
            w.add_line('        (polyline (pts (xy 0 2.54) (xy 0.762 1.27))')
            w.add_line('          (stroke (width 0) (type default)) (fill (type none)))')
        else:
            w.add_line('        (polyline (pts (xy -1.27 0) (xy 0 -1.27) (xy 1.27 0))')
            w.add_line('          (stroke (width 0) (type default)) (fill (type none)))')
            w.add_line('        (polyline (pts (xy 0 0) (xy 0 -1.27))')
            w.add_line('          (stroke (width 0) (type default)) (fill (type none)))')
        w.add_line('      )')
        w.add_line('    )')
    
    w.add_line('  )')
    
    # ============ SCHEMATIC CONTENT ============
    # We'll place components and use labels (net labels) for connections
    # This is cleaner than drawing all wires and is the standard KiCad approach
    
    # Layout plan (coordinates in mm):
    # U1 (ESP32) at (120, 100)
    # J1 (Water flow terminal 3P) at (45, 95)
    # K1 (Relay) at (195, 100)
    # J2 (Relay output 3P) at (250, 100)
    # S1 (Leak electrode) at (45, 155)
    # R1 (Pull-up 10K) at (85, 140)
    # J3 (UART header 2P) at (195, 155)
    # Power symbols near each component
    
    # ---- U1: ESP32-C3-0.42OLED ----
    u1_uuid = gen_uuid()
    u1_x, u1_y = 120, 100
    w.add_line(f'  (symbol (lib_id "WaterFlow:ESP32-C3-0.42OLED") (at {u1_x} {u1_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {u1_uuid})')
    w.add_line(f'    (property "Reference" "U1" (at 0 20.32 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "ESP32-C3-0.42OLED" (at 0 -20.32 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Footprint" "WaterFlow:ESP32-C3-0.42OLED" (at 0 0 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line(f'    (property "Datasheet" "https://github.com/01Space/ESP32-C3-0.42OLED" (at 0 0 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    
    # Pin UUIDs for U1
    u1_pins = {}
    for i in range(1, 17):
        u1_pins[i] = gen_uuid()
    
    for i in range(1, 17):
        w.add_line(f'    (pin "{i}" (uuid {u1_pins[i]}))')
    
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "U1") (unit 1) (value "ESP32-C3-0.42OLED")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # U1 pin absolute positions:
    # Left pins at x=u1_x-12.7, offset from u1_y
    # Pin 1 (5V): x=107.3, y=u1_y+15.24=115.24
    # Pin 2 (GPO0): x=107.3, y=112.7
    # Pin 3 (GPO1): x=107.3, y=110.16
    # Pin 4 (GPO2): x=107.3, y=107.62
    # Pin 5 (GPO3): x=107.3, y=105.08
    # Pin 6 (GPO4): x=107.3, y=102.54
    # Pin 7 (GPO5/SDA): x=107.3, y=100
    # Pin 8 (GPO6/SCL): x=107.3, y=97.46
    # Right pins at x=u1_x+12.7=132.7
    # Pin 9 (3V3): x=132.7, y=115.24
    # Pin 10 (GPO10/RX): x=132.7, y=112.7
    # Pin 11 (GPO20/TX): x=132.7, y=110.16
    # Pin 12 (GPO21): x=132.7, y=107.62
    # Pin 13 (GND): x=132.7, y=105.08
    # Pin 14 (GPO9/BOOT): x=132.7, y=102.54
    # Pin 15 (GPO8): x=132.7, y=100
    # Pin 16 (GND): x=132.7, y=97.46
    
    # ---- J1: Water Flow Sensor Terminal (KF2EDG-3P) ----
    j1_uuid = gen_uuid()
    j1_x, j1_y = 50, 100
    w.add_line(f'  (symbol (lib_id "WaterFlow:KF2EDG-3P") (at {j1_x} {j1_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {j1_uuid})')
    w.add_line(f'    (property "Reference" "J1" (at 0 5.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "KF2EDG-3P" (at 0 -5.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    j1_p1, j1_p2, j1_p3 = gen_uuid(), gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {j1_p1}))')
    w.add_line(f'    (pin "2" (uuid {j1_p2}))')
    w.add_line(f'    (pin "3" (uuid {j1_p3}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "J1") (unit 1) (value "KF2EDG-3P")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # J1 pin positions: left side at x=j1_x-5.08=44.92
    # Pin 1 (VCC): x=44.92, y=j1_y+2.54=102.54
    # Pin 2 (SIG): x=44.92, y=j1_y+0=100
    # Pin 3 (GND): x=44.92, y=j1_y-2.54=97.46
    
    # ---- K1: Relay Module ----
    k1_uuid = gen_uuid()
    k1_x, k1_y = 190, 100
    w.add_line(f'  (symbol (lib_id "WaterFlow:RelayModule-1CH") (at {k1_x} {k1_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {k1_uuid})')
    w.add_line(f'    (property "Reference" "K1" (at 0 6.35 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "RelayModule-1CH" (at 0 -6.35 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    k1_pins = [gen_uuid() for _ in range(6)]
    for i, puid in enumerate(k1_pins, 1):
        w.add_line(f'    (pin "{i}" (uuid {puid}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "K1") (unit 1) (value "RelayModule-1CH")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # K1 pins: left at x=k1_x-7.62=182.38, right at x=k1_x+7.62=197.62
    # Pin 1 (IN): x=182.38, y=k1_y+3.81=103.81
    # Pin 2 (VCC): x=182.38, y=k1_y+1.27=101.27
    # Pin 3 (GND): x=182.38, y=k1_y-1.27=98.73
    # Pin 4 (COM): x=197.62, y=k1_y+3.81=103.81
    # Pin 5 (NO): x=197.62, y=k1_y+1.27=101.27
    # Pin 6 (NC): x=197.62, y=k1_y-1.27=98.73
    
    # ---- J2: Relay Output Terminal (KF2EDG-3P) ----
    j2_uuid = gen_uuid()
    j2_x, j2_y = 240, 100
    w.add_line(f'  (symbol (lib_id "WaterFlow:KF2EDG-3P") (at {j2_x} {j2_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {j2_uuid})')
    w.add_line(f'    (property "Reference" "J2" (at 0 5.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "KF2EDG-3P" (at 0 -5.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    j2_p1, j2_p2, j2_p3 = gen_uuid(), gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {j2_p1}))')
    w.add_line(f'    (pin "2" (uuid {j2_p2}))')
    w.add_line(f'    (pin "3" (uuid {j2_p3}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "J2") (unit 1) (value "KF2EDG-3P")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # ---- S1: Water Leak Electrode ----
    s1_uuid = gen_uuid()
    s1_x, s1_y = 50, 155
    w.add_line(f'  (symbol (lib_id "WaterFlow:WaterLeakElectrode") (at {s1_x} {s1_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {s1_uuid})')
    w.add_line(f'    (property "Reference" "S1" (at 0 3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "WaterLeakElectrode" (at 0 -3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    s1_p1, s1_p2 = gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {s1_p1}))')
    w.add_line(f'    (pin "2" (uuid {s1_p2}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "S1") (unit 1) (value "WaterLeakElectrode")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # S1 pins: left at x=s1_x-3.81=46.19
    # Pin A: x=46.19, y=s1_y+1.27=156.27
    # Pin B: x=46.19, y=s1_y-1.27=153.73
    
    # ---- R1: Pull-up Resistor 10K for leak electrode ----
    r1_uuid = gen_uuid()
    r1_x, r1_y = 90, 140
    w.add_line(f'  (symbol (lib_id "Device:R") (at {r1_x} {r1_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {r1_uuid})')
    w.add_line(f'    (property "Reference" "R1" (at 2.032 0 90)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "10K" (at 0 0 90)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    r1_p1, r1_p2 = gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {r1_p1}))')
    w.add_line(f'    (pin "2" (uuid {r1_p2}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "R1") (unit 1) (value "10K")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # R1: pin 1 at top (x=r1_x, y=r1_y-3.81=136.19), pin 2 at bottom (x=r1_x, y=r1_y+3.81=143.81)
    
    # ---- J3: UART Debug Header (KF2EDG-2P) ----
    j3_uuid = gen_uuid()
    j3_x, j3_y = 190, 155
    w.add_line(f'  (symbol (lib_id "WaterFlow:KF2EDG-2P") (at {j3_x} {j3_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {j3_uuid})')
    w.add_line(f'    (property "Reference" "J3" (at 0 3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "KF2EDG-2P" (at 0 -3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    j3_p1, j3_p2 = gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {j3_p1}))')
    w.add_line(f'    (pin "2" (uuid {j3_p2}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "J3") (unit 1) (value "KF2EDG-2P")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # ---- R2: Pull-up for GPO9/BOOT (optional, 10K to 3V3) ----
    r2_uuid = gen_uuid()
    r2_x, r2_y = 150, 140
    w.add_line(f'  (symbol (lib_id "Device:R") (at {r2_x} {r2_y} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {r2_uuid})')
    w.add_line(f'    (property "Reference" "R2" (at 2.032 0 90)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (property "Value" "10K" (at 0 0 90)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    r2_p1, r2_p2 = gen_uuid(), gen_uuid()
    w.add_line(f'    (pin "1" (uuid {r2_p1}))')
    w.add_line(f'    (pin "2" (uuid {r2_p2}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "R2") (unit 1) (value "10K")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # ============ WIRES ============
    # Use net labels for cleaner connections (standard KiCad practice)
    
    # ---- Net Labels ----
    # We'll use local labels on key nets
    
    # Water flow sensor signal: GPO1 (U1 pin 3) → J1 pin 2
    # U1 pin 3 position: x=107.3, y=110.16
    # J1 pin 2 position: x=44.92, y=100
    # Wire from U1 pin 3 left to a point, then to J1 pin 2
    
    # Actually, let me use net labels which is much cleaner
    # Label positions near each pin endpoint
    
    def add_label(name, x, y, orientation=0):
        uid = gen_uuid()
        w.add_line(f'  (text "{name}" (at {x} {y} {orientation})')
        w.add_line(f'    (effects (font (size 1.27 1.27)) (thickness 0.254)))')
        w.add_line(f'    (uuid {uid})')
        w.add_line(f'  )')
    
    def add_wire(x1, y1, x2, y2):
        uid = gen_uuid()
        w.add_line(f'  (wire (pts (xy {x1} {y1}) (xy {x2} {y2})))')
        w.add_line(f'    (stroke (width 0) (type default)))')
        w.add_line(f'    (uuid {uid})')
        w.add_line(f'  )')
    
    def add_net_label(name, x, y, orientation=0):
        """Add a net label at a specific position."""
        uid = gen_uuid()
        w.add_line(f'  (label "{name}" (at {x} {y} {orientation})')
        w.add_line(f'    (effects (font (size 1.27 1.27)) (thickness 0.254)))')
        w.add_line(f'    (uuid {uid})')
        w.add_line(f'  )')
    
    # ============ POWER SYMBOLS ============
    # +5V near U1 pin 1
    pwr_5v_1 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:+5V") (at 107.3 115.24 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {pwr_5v_1})')
    w.add_line('    (property "Reference" "#PWR01" (at 107.3 119.05 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "+5V" (at 107.3 111.684 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR01") (unit 1) (value "+5V")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # +3V3 near U1 pin 9
    pwr_3v3_1 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:+3V3") (at 132.7 115.24 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {pwr_3v3_1})')
    w.add_line('    (property "Reference" "#PWR02" (at 132.7 119.05 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "+3V3" (at 132.7 111.684 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR02") (unit 1) (value "+3V3")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # GND near U1 pin 13
    gnd_1 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:GND") (at 132.7 105.08 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {gnd_1})')
    w.add_line('    (property "Reference" "#PWR03" (at 132.7 111.43 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "GND" (at 132.7 108.89 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR03") (unit 1) (value "GND")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # +5V near J1 pin 1 (water flow sensor VCC)
    pwr_5v_2 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:+5V") (at 44.92 102.54 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {pwr_5v_2})')
    w.add_line('    (property "Reference" "#PWR04" (at 44.92 106.35 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "+5V" (at 44.92 98.984 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR04") (unit 1) (value "+5V")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # GND near J1 pin 3 (water flow sensor GND)
    gnd_2 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:GND") (at 44.92 97.46 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {gnd_2})')
    w.add_line('    (property "Reference" "#PWR05" (at 44.92 103.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "GND" (at 44.92 101.27 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR05") (unit 1) (value "GND")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # +5V near K1 pin 2 (relay VCC)
    pwr_5v_3 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:+5V") (at 182.38 101.27 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {pwr_5v_3})')
    w.add_line('    (property "Reference" "#PWR06" (at 182.38 105.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "+5V" (at 182.38 97.714 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR06") (unit 1) (value "+5V")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # GND near K1 pin 3 (relay GND)
    gnd_3 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:GND") (at 182.38 98.73 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {gnd_3})')
    w.add_line('    (property "Reference" "#PWR07" (at 182.38 105.08 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "GND" (at 182.38 102.54 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR07") (unit 1) (value "GND")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # +3V3 near R1 top (pull-up for leak sensor)
    pwr_3v3_2 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:+3V3") (at {r1_x} {r1_y - 3.81 - 2.54} 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {pwr_3v3_2})')
    w.add_line('    (property "Reference" "#PWR08" (at 0 3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "+3V3" (at 0 3.556 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR08") (unit 1) (value "+3V3")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # GND near S1 pin B
    gnd_4 = gen_uuid()
    w.add_line(f'  (symbol (lib_id "power:GND") (at 46.19 153.73 0)')
    w.add_line('    (in_bom yes) (on_board yes) (dnp no)')
    w.add_line(f'    (uuid {gnd_4})')
    w.add_line('    (property "Reference" "#PWR09" (at 0 -6.35 0)')
    w.add_line('      (effects (font (size 1.27 1.27)) hide))')
    w.add_line('    (property "Value" "GND" (at 0 -3.81 0)')
    w.add_line('      (effects (font (size 1.27 1.27))))')
    w.add_line(f'    (pin "1" (uuid {gen_uuid()}))')
    w.add_line('    (instances')
    w.add_line('      (project "WaterFlowMonitor"')
    w.add_line(f'        (path "/{SCH_UUID}"')
    w.add_line('          (reference "#PWR09") (unit 1) (value "GND")')
    w.add_line('        )')
    w.add_line('      )')
    w.add_line('    )')
    w.add_line('  )')
    
    # ============ NET LABELS ============
    # Signal nets with labels for clean connections
    
    # FLOW_SIG: GPO1 (U1 pin 3) ↔ J1 pin 2
    add_net_label("FLOW_SIG", 100, 110.16, 180)  # near U1 pin 3, left side
    add_net_label("FLOW_SIG", 50, 100, 0)         # near J1 pin 2, right side
    
    # RELAY_CTL: GPO2 (U1 pin 4) ↔ K1 pin 1
    add_net_label("RELAY_CTL", 100, 107.62, 180)  # near U1 pin 4
    add_net_label("RELAY_CTL", 175, 103.81, 0)    # near K1 pin 1
    
    # LEAK_SIG: GPO4 (U1 pin 6) ↔ S1 pin A + R1 bottom
    add_net_label("LEAK_SIG", 100, 102.54, 180)   # near U1 pin 6
    add_net_label("LEAK_SIG", 55, 156.27, 0)      # near S1 pin A
    add_net_label("LEAK_SIG", 90, 143.81, 0)      # near R1 bottom
    
    # UART_RX: GPO10/RX ↔ J3 pin 1
    add_net_label("UART_RX", 140, 112.7, 0)       # near U1 pin 10
    add_net_label("UART_RX", 185, 156.27, 0)      # near J3 pin 1
    
    # UART_TX: GPO20/TX ↔ J3 pin 2
    add_net_label("UART_TX", 140, 110.16, 0)      # near U1 pin 11
    add_net_label("UART_TX", 185, 153.73, 0)      # near J3 pin 2
    
    # ============ WIRES ============
    # Short wires from component pins to label points
    
    # U1 left pin stubs (short wires from pin endpoints outward)
    add_wire(107.3, 115.24, 105, 115.24)   # Pin 1 (5V)
    add_wire(107.3, 112.7, 105, 112.7)     # Pin 2 (GPO0 - unused)
    add_wire(107.3, 110.16, 100, 110.16)   # Pin 3 (GPO1) → FLOW_SIG
    add_wire(107.3, 107.62, 100, 107.62)   # Pin 4 (GPO2) → RELAY_CTL
    add_wire(107.3, 105.08, 105, 105.08)   # Pin 5 (GPO3 - unused)
    add_wire(107.3, 102.54, 100, 102.54)   # Pin 6 (GPO4) → LEAK_SIG
    add_wire(107.3, 100, 105, 100)          # Pin 7 (GPO5/SDA - OLED)
    add_wire(107.3, 97.46, 105, 97.46)     # Pin 8 (GPO6/SCL - OLED)
    
    # U1 right pin stubs
    add_wire(132.7, 115.24, 135, 115.24)   # Pin 9 (3V3)
    add_wire(132.7, 112.7, 140, 112.7)     # Pin 10 (GPO10/RX) → UART_RX
    add_wire(132.7, 110.16, 140, 110.16)   # Pin 11 (GPO20/TX) → UART_TX
    add_wire(132.7, 107.62, 135, 107.62)   # Pin 12 (GPO21 - unused)
    add_wire(132.7, 105.08, 135, 105.08)   # Pin 13 (GND)
    add_wire(132.7, 102.54, 135, 102.54)   # Pin 14 (GPO9/BOOT)
    add_wire(132.7, 100, 135, 100)          # Pin 15 (GPO8 - unused)
    add_wire(132.7, 97.46, 135, 97.46)     # Pin 16 (GND)
    
    # J1 wires (water flow terminal)
    add_wire(44.92, 102.54, 42, 102.54)    # Pin 1 → +5V
    add_wire(44.92, 100, 50, 100)          # Pin 2 → FLOW_SIG
    add_wire(44.92, 97.46, 42, 97.46)      # Pin 3 → GND
    
    # K1 wires (relay)
    add_wire(182.38, 103.81, 175, 103.81)  # Pin 1 (IN) → RELAY_CTL
    add_wire(182.38, 101.27, 180, 101.27)  # Pin 2 (VCC) → +5V
    add_wire(182.38, 98.73, 180, 98.73)    # Pin 3 (GND) → GND
    # Relay output wires to J2
    add_wire(197.62, 103.81, 235, 103.81)  # Pin 4 (COM) → J2
    add_wire(197.62, 101.27, 235, 101.27)  # Pin 5 (NO) → J2
    add_wire(197.62, 98.73, 235, 98.73)    # Pin 6 (NC) → J2
    
    # J2 wires (relay output terminal) - connect from K1 outputs
    # J2 pin positions: left at x=j2_x-5.08=234.92
    # These wires already go to the right area
    
    # S1 wires (leak electrode)
    add_wire(46.19, 156.27, 55, 156.27)    # Pin A → LEAK_SIG
    add_wire(46.19, 153.73, 42, 153.73)    # Pin B → GND
    
    # R1 wires (pull-up resistor for leak sensor)
    add_wire(r1_x, r1_y - 3.81, r1_x, r1_y - 3.81 - 2.54)  # Pin 1 → +3V3
    add_wire(r1_x, r1_y + 3.81, r1_x, 143.81)               # Pin 2 → LEAK_SIG
    
    # R2 wires (BOOT pull-up)
    add_wire(r2_x, r2_y - 3.81, r2_x, r2_y - 3.81 - 2.54)  # Pin 1 → +3V3
    add_wire(r2_x, r2_y + 3.81, r2_x, r2_y + 3.81 + 2.54)  # Pin 2 → GPO9
    
    # J3 wires (UART header)
    add_wire(185, 156.27, 185, 156.27)     # Pin 1 → UART_RX
    add_wire(185, 153.73, 185, 153.73)     # Pin 2 → UART_TX
    
    # ============ TEXT ANNOTATIONS ============
    # Add helpful text annotations
    w.add_line(f'  (text "Water Flow Sensor" (at 50 90 0)')
    w.add_line('    (effects (font (size 1.5 1.5)) (justify left)))')
    w.add_line(f'    (uuid {gen_uuid()})')
    w.add_line(f'  )')
    
    w.add_line(f'  (text "Relay Output" (at 240 90 0)')
    w.add_line('    (effects (font (size 1.5 1.5)) (justify left)))')
    w.add_line(f'    (uuid {gen_uuid()})')
    w.add_line(f'  )')
    
    w.add_line(f'  (text "Leak Sensor" (at 50 148 0)')
    w.add_line('    (effects (font (size 1.5 1.5)) (justify left)))')
    w.add_line(f'    (uuid {gen_uuid()})')
    w.add_line(f'  )')
    
    w.add_line(f'  (text "UART Debug" (at 190 148 0)')
    w.add_line('    (effects (font (size 1.5 1.5)) (justify left)))')
    w.add_line(f'    (uuid {gen_uuid()})')
    w.add_line(f'  )')
    
    w.add_line(f'  (text "OLED I2C (internal)" (at 105 97 0)')
    w.add_line('    (effects (font (size 1 1)) (justify left)))')
    w.add_line(f'    (uuid {gen_uuid()})')
    w.add_line(f'  )')
    
    # ============ SYMBOL_INSTANCES ============
    w.add_line('  (symbol_instances')
    w.add_line(f'    (path "/{SCH_UUID}/{u1_uuid}"')
    w.add_line('      (reference "U1") (unit 1) (value "ESP32-C3-0.42OLED"))')
    w.add_line(f'    (path "/{SCH_UUID}/{j1_uuid}"')
    w.add_line('      (reference "J1") (unit 1) (value "KF2EDG-3P"))')
    w.add_line(f'    (path "/{SCH_UUID}/{k1_uuid}"')
    w.add_line('      (reference "K1") (unit 1) (value "RelayModule-1CH"))')
    w.add_line(f'    (path "/{SCH_UUID}/{j2_uuid}"')
    w.add_line('      (reference "J2") (unit 1) (value "KF2EDG-3P"))')
    w.add_line(f'    (path "/{SCH_UUID}/{s1_uuid}"')
    w.add_line('      (reference "S1") (unit 1) (value "WaterLeakElectrode"))')
    w.add_line(f'    (path "/{SCH_UUID}/{r1_uuid}"')
    w.add_line('      (reference "R1") (unit 1) (value "10K"))')
    w.add_line(f'    (path "/{SCH_UUID}/{j3_uuid}"')
    w.add_line('      (reference "J3") (unit 1) (value "KF2EDG-2P"))')
    w.add_line(f'    (path "/{SCH_UUID}/{r2_uuid}"')
    w.add_line('      (reference "R2") (unit 1) (value "10K"))')
    w.add_line('  )')
    
    # Footer
    w.add_line(')')
    
    return '\n'.join(w.lines)


if __name__ == '__main__':
    sch_content = generate_schematic()
    output_path = '/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(sch_content)
    print(f'Schematic written to {output_path}')
    print(f'File size: {os.path.getsize(output_path)} bytes')
