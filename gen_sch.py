#!/usr/bin/env python3
"""Generate WaterFlowMonitor.kicad_sch for KiCad 10"""

import uuid

# Project UUID (deterministic for the project)
PROJ_UUID = "a1b2c3d4-5e6f-7890-abcd-ef1234567890"

def u():
    """Generate a random UUID string"""
    return str(uuid.uuid4())

def pin_entry(num, pin_uuid):
    """Generate a pin entry for a placed symbol"""
    return f'\t\t(pin "{num}"\n\t\t\t(uuid "{pin_uuid}")\n\t\t)'

def property_visible(name, value, at_x, at_y, angle=0, justify=None):
    """Generate a visible property (Reference, Value)"""
    effects_inner = '\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)'
    if justify:
        effects_inner += f'\n\t\t\t\t(justify {justify})'
    return (f'\t\t(property "{name}" "{value}"\n'
            f'\t\t\t(at {at_x} {at_y} {angle})\n'
            f'\t\t\t(effects{effects_inner})\n'
            f'\t\t)')

def property_hidden(name, value, at_x, at_y, angle=0):
    """Generate a hidden property (Footprint, Datasheet, Description)"""
    return (f'\t\t(property "{name}" "{value}"\n'
            f'\t\t\t(at {at_x} {at_y} {angle})\n'
            f'\t\t\t(effects\n'
            f'\t\t\t\t(font\n'
            f'\t\t\t\t\t(size 1.27 1.27)\n'
            f'\t\t\t\t)\n'
            f'\t\t\t\t(hide yes)\n'
            f'\t\t\t)\n'
            f'\t\t)')

# =====================================================================
# LIB SYMBOL DEFINITIONS
# =====================================================================

def lib_symbol_esp32():
    """ESP32-C3-0.42OLED - 16 pin MCU board"""
    lines = []
    lines.append('\t(symbol "WaterFlow:ESP32-C3-0.42OLED"')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 1.016)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    # Reference property
    lines.append(property_visible("Reference", "U", 0, 11.43, 0))
    # Value property
    lines.append(property_visible("Value", "ESP32-C3-0.42OLED", 0, -11.43, 0))
    # Hidden properties
    lines.append(property_hidden("Footprint", "WaterFlow:ESP32-C3-0.42OLED", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", "ESP32-C3 with 0.42 OLED MCU board", 0, 0))

    # Symbol unit 1_1
    lines.append('\t\t(symbol "ESP32-C3-0.42OLED_1_1"')

    # Body rectangle
    lines.append('\t\t\t(rectangle')
    lines.append('\t\t\t\t(start -7.62 10.16)')
    lines.append('\t\t\t\t(end 7.62 -10.16)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0.254)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type background)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # Left pins (angle 0 = extends right into body)
    left_pins = [
        (1, "5V"), (2, "GPO0"), (3, "GPO1"), (4, "GPO2"),
        (5, "GPO3"), (6, "GPO4"), (7, "GPO5{slash}SDA"), (8, "GPO6{slash}SCL")
    ]
    y_offsets = [8.89, 6.35, 3.81, 1.27, -1.27, -3.81, -6.35, -8.89]

    for (num, name), y in zip(left_pins, y_offsets):
        lines.append(f'\t\t\t(pin input line')
        lines.append(f'\t\t\t\t(at -12.7 {y} 0)')
        lines.append(f'\t\t\t\t(length 5.08)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    # Right pins (angle 180 = extends left into body)
    right_pins = [
        (9, "3V3"), (10, "GPO10{slash}RX"), (11, "GPO20{slash}TX"), (12, "GPO21"),
        (13, "GND"), (14, "GPO9{slash}BOOT"), (15, "GPO8"), (16, "GND")
    ]

    for (num, name), y in zip(right_pins, y_offsets):
        lines.append(f'\t\t\t(pin input line')
        lines.append(f'\t\t\t\t(at 12.7 {y} 180)')
        lines.append(f'\t\t\t\t(length 5.08)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_kf2edg_3p():
    """KF2EDG-3P - 3-pin terminal block"""
    lines = []
    lines.append('\t(symbol "WaterFlow:KF2EDG-3P"')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 1.016)')
    lines.append('\t\t\t(hide yes)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_visible("Reference", "J", 0, 5.08, 0))
    lines.append(property_visible("Value", "KF2EDG-3P", 0, -5.08, 0))
    lines.append(property_hidden("Footprint", "WaterFlow:KF2EDG-3P", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", "KF2EDG 3-pin terminal block", 0, 0))

    lines.append('\t\t(symbol "KF2EDG-3P_1_1"')

    # Body rectangle
    lines.append('\t\t\t(rectangle')
    lines.append('\t\t\t\t(start -1.27 3.81)')
    lines.append('\t\t\t\t(end 1.27 -3.81)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0.254)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type background)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # 3 pins on left side
    pin_names = ["VCC", "SIG", "GND"]
    pin_y = [2.54, 0, -2.54]
    for i, (name, y) in enumerate(zip(pin_names, pin_y)):
        num = i + 1
        lines.append(f'\t\t\t(pin passive line')
        lines.append(f'\t\t\t\t(at -5.08 {y} 0)')
        lines.append(f'\t\t\t\t(length 3.81)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_kf2edg_2p():
    """KF2EDG-2P - 2-pin terminal block"""
    lines = []
    lines.append('\t(symbol "WaterFlow:KF2EDG-2P"')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 1.016)')
    lines.append('\t\t\t(hide yes)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_visible("Reference", "J", 0, 2.54, 0))
    lines.append(property_visible("Value", "KF2EDG-2P", 0, -5.08, 0))
    lines.append(property_hidden("Footprint", "WaterFlow:KF2EDG-2P", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", "KF2EDG 2-pin terminal block", 0, 0))

    lines.append('\t\t(symbol "KF2EDG-2P_1_1"')

    lines.append('\t\t\t(rectangle')
    lines.append('\t\t\t\t(start -1.27 1.27)')
    lines.append('\t\t\t\t(end 1.27 -3.81)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0.254)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type background)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    pin_names = ["RX", "TX"]
    pin_y = [0, -2.54]
    for i, (name, y) in enumerate(zip(pin_names, pin_y)):
        num = i + 1
        lines.append(f'\t\t\t(pin passive line')
        lines.append(f'\t\t\t\t(at -5.08 {y} 0)')
        lines.append(f'\t\t\t\t(length 3.81)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_relay():
    """RelayModule-1CH - 6-pin relay module"""
    lines = []
    lines.append('\t(symbol "WaterFlow:RelayModule-1CH"')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 1.016)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_visible("Reference", "K", 0, 8.89, 0))
    lines.append(property_visible("Value", "RelayModule-1CH", 0, -8.89, 0))
    lines.append(property_hidden("Footprint", "WaterFlow:RelayModule-1CH", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", "1-channel relay module", 0, 0))

    lines.append('\t\t(symbol "RelayModule-1CH_1_1"')

    # Body rectangle
    lines.append('\t\t\t(rectangle')
    lines.append('\t\t\t\t(start -7.62 7.62)')
    lines.append('\t\t\t\t(end 7.62 -7.62)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0.254)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type background)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # Left pins (control side): IN, VCC, GND
    left_pins = [(1, "IN"), (2, "VCC"), (3, "GND")]
    left_y = [5.08, 0, -5.08]
    for (num, name), y in zip(left_pins, left_y):
        lines.append(f'\t\t\t(pin input line')
        lines.append(f'\t\t\t\t(at -10.16 {y} 0)')
        lines.append(f'\t\t\t\t(length 2.54)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    # Right pins (switch side): COM, NO, NC
    right_pins = [(4, "COM"), (5, "NO"), (6, "NC")]
    right_y = [5.08, 0, -5.08]
    for (num, name), y in zip(right_pins, right_y):
        lines.append(f'\t\t\t(pin passive line')
        lines.append(f'\t\t\t\t(at 10.16 {y} 180)')
        lines.append(f'\t\t\t\t(length 2.54)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_leak_electrode():
    """WaterLeakElectrode - 2-pin leak sensor"""
    lines = []
    lines.append('\t(symbol "WaterFlow:WaterLeakElectrode"')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 1.016)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_visible("Reference", "S", 0, 2.54, 0))
    lines.append(property_visible("Value", "WaterLeakElectrode", 0, -5.08, 0))
    lines.append(property_hidden("Footprint", "WaterFlow:WaterLeakElectrode", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", "Water leak detection electrode", 0, 0))

    lines.append('\t\t(symbol "WaterLeakElectrode_1_1"')

    # Body rectangle
    lines.append('\t\t\t(rectangle')
    lines.append('\t\t\t\t(start -1.27 1.27)')
    lines.append('\t\t\t\t(end 1.27 -3.81)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0.254)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type background)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # 2 pins on left
    pin_names = ["A", "B"]
    pin_y = [0, -2.54]
    for i, (name, y) in enumerate(zip(pin_names, pin_y)):
        num = i + 1
        lines.append(f'\t\t\t(pin passive line')
        lines.append(f'\t\t\t\t(at -5.08 {y} 0)')
        lines.append(f'\t\t\t\t(length 3.81)')
        lines.append(f'\t\t\t\t(name "{name}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t\t(number "{num}"')
        lines.append(f'\t\t\t\t\t(effects')
        lines.append(f'\t\t\t\t\t\t(font')
        lines.append(f'\t\t\t\t\t\t\t(size 1.27 1.27)')
        lines.append(f'\t\t\t\t\t\t)')
        lines.append(f'\t\t\t\t\t)')
        lines.append(f'\t\t\t\t)')
        lines.append(f'\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_R():
    """Device:R - Standard resistor"""
    lines = []
    lines.append('\t(symbol "Device:R"')
    lines.append('\t\t(pin_numbers')
    lines.append('\t\t\t(hide yes)')
    lines.append('\t\t)')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 0)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_visible("Reference", "R", 0, 1.27, 0))
    lines.append(property_visible("Value", "R", 0, -1.27, 0))
    lines.append(property_hidden("Footprint", "", 0, 0))
    lines.append(property_hidden("Datasheet", "~", 0, 0))
    lines.append(property_hidden("Description", "Resistor", 0, 0))
    lines.append(property_hidden("ki_keywords", "R res resistor", 0, 0))
    lines.append(property_hidden("ki_fp_filters", "R_*", 0, 0))

    lines.append('\t\t(symbol "R_1_1"')

    # Zigzag resistor body
    lines.append('\t\t\t(polyline')
    lines.append('\t\t\t\t(pts')
    lines.append('\t\t\t\t\t(xy -2.54 0) (xy -2.032 0.762) (xy -1.524 -0.762) (xy -1.016 0.762) (xy -0.508 -0.762) (xy 0 0.762) (xy 0.508 -0.762) (xy 1.016 0.762) (xy 1.524 -0.762) (xy 2.032 0.762) (xy 2.54 0)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(stroke')
    lines.append('\t\t\t\t\t(width 0)')
    lines.append('\t\t\t\t\t(type default)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(fill')
    lines.append('\t\t\t\t\t(type none)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # Pin 1 on left
    lines.append('\t\t\t(pin passive line')
    lines.append('\t\t\t\t(at -5.08 0 0)')
    lines.append('\t\t\t\t(length 2.54)')
    lines.append('\t\t\t\t(name "~"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(number "1"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    # Pin 2 on right
    lines.append('\t\t\t(pin passive line')
    lines.append('\t\t\t\t(at 5.08 0 180)')
    lines.append('\t\t\t\t(length 2.54)')
    lines.append('\t\t\t\t(name "~"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(number "2"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')

    lines.append('\t\t)')
    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


def lib_symbol_power(name, value, description):
    """Power symbol definition"""
    is_gnd = (value == "GND")
    pin_angle = 270 if is_gnd else 90

    lines = []
    lines.append(f'\t(symbol "power:{value}"')
    lines.append('\t\t(power)')
    lines.append('\t\t(pin_numbers')
    lines.append('\t\t\t(hide yes)')
    lines.append('\t\t)')
    lines.append('\t\t(pin_names')
    lines.append('\t\t\t(offset 0)')
    lines.append('\t\t\t(hide yes)')
    lines.append('\t\t)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')

    lines.append(property_hidden("Reference", "#PWR", 0, -3.81 if not is_gnd else -6.35, 0))
    lines.append(property_visible("Value", value, 0, 3.556 if not is_gnd else -3.81, 0))
    lines.append(property_hidden("Footprint", "", 0, 0))
    lines.append(property_hidden("Datasheet", "", 0, 0))
    lines.append(property_hidden("Description", description, 0, 0))
    lines.append(property_hidden("ki_keywords", "global power", 0, 0))

    if is_gnd:
        # GND symbol graphic
        lines.append('\t\t(symbol "GND_0_1"')
        lines.append('\t\t\t(polyline')
        lines.append('\t\t\t\t(pts')
        lines.append('\t\t\t\t\t(xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(stroke')
        lines.append('\t\t\t\t\t(width 0)')
        lines.append('\t\t\t\t\t(type default)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(fill')
        lines.append('\t\t\t\t\t(type none)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t)')
        lines.append('\t\t)')
    else:
        # V-style power symbol (+5V, +3V3)
        lines.append(f'\t\t(symbol "{value}_0_1"')
        lines.append('\t\t\t(polyline')
        lines.append('\t\t\t\t(pts')
        lines.append('\t\t\t\t\t(xy -0.762 1.27) (xy 0 2.54)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(stroke')
        lines.append('\t\t\t\t\t(width 0)')
        lines.append('\t\t\t\t\t(type default)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(fill')
        lines.append('\t\t\t\t\t(type none)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t)')
        lines.append('\t\t\t(polyline')
        lines.append('\t\t\t\t(pts')
        lines.append('\t\t\t\t\t(xy 0 2.54) (xy 0.762 1.27)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(stroke')
        lines.append('\t\t\t\t\t(width 0)')
        lines.append('\t\t\t\t\t(type default)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(fill')
        lines.append('\t\t\t\t\t(type none)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t)')
        lines.append('\t\t\t(polyline')
        lines.append('\t\t\t\t(pts')
        lines.append('\t\t\t\t\t(xy 0 0) (xy 0 2.54)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(stroke')
        lines.append('\t\t\t\t\t(width 0)')
        lines.append('\t\t\t\t\t(type default)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t\t(fill')
        lines.append('\t\t\t\t\t(type none)')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t)')
        lines.append('\t\t)')

    # Pin
    sym_unit_name = f"GND_1_1" if is_gnd else f"{value}_1_1"
    lines.append(f'\t\t(symbol "{sym_unit_name}"')
    lines.append('\t\t\t(pin power_in line')
    lines.append(f'\t\t\t\t(at 0 0 {pin_angle})')
    lines.append('\t\t\t\t(length 0)')
    lines.append('\t\t\t\t(name "~"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t\t(number "1"')
    lines.append('\t\t\t\t\t(effects')
    lines.append('\t\t\t\t\t\t(font')
    lines.append('\t\t\t\t\t\t\t(size 1.27 1.27)')
    lines.append('\t\t\t\t\t\t)')
    lines.append('\t\t\t\t\t)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')
    lines.append('\t\t)')

    lines.append('\t\t(embedded_fonts no)')
    lines.append('\t)')
    return '\n'.join(lines)


# =====================================================================
# PLACED SYMBOL GENERATION
# =====================================================================

def placed_symbol(lib_id, ref, value, at_x, at_y, angle=0, mirror=None,
                  footprint="", datasheet="~", description="",
                  pins=None, prop_offsets=None):
    """Generate a placed symbol instance"""
    lines = []
    lines.append('\t(symbol')

    # lib_id
    lines.append(f'\t\t(lib_id "{lib_id}")')
    lines.append(f'\t\t(at {at_x} {at_y} {angle})')

    if mirror:
        lines.append(f'\t\t(mirror {mirror})')

    lines.append('\t\t(unit 1)')
    lines.append('\t\t(exclude_from_sim no)')
    lines.append('\t\t(in_bom yes)')
    lines.append('\t\t(on_board yes)')
    lines.append('\t\t(dnp no)')

    sym_uuid = u()
    lines.append(f'\t\t(uuid "{sym_uuid}")')

    # Properties - Reference and Value
    # For rotated symbols, adjust property positions
    if prop_offsets:
        ref_x = at_x + prop_offsets[0]
        ref_y = at_y + prop_offsets[1]
        val_x = at_x + prop_offsets[2]
        val_y = at_y + prop_offsets[3]
        ref_angle = prop_offsets[4] if len(prop_offsets) > 4 else angle
        val_angle = prop_offsets[5] if len(prop_offsets) > 5 else angle
    else:
        ref_x = at_x
        ref_y = at_y
        val_x = at_x
        val_y = at_y
        ref_angle = angle
        val_angle = angle

    lines.append(property_visible("Reference", ref, ref_x, ref_y, ref_angle))
    lines.append(property_visible("Value", value, val_x, val_y, val_angle))
    lines.append(property_hidden("Footprint", footprint, at_x, at_y, angle))
    lines.append(property_hidden("Datasheet", datasheet, at_x, at_y, angle))
    if description:
        lines.append(property_hidden("Description", description, at_x, at_y, angle))

    # Pin entries
    if pins:
        for pin_num in pins:
            lines.append(pin_entry(pin_num, u()))

    # Instances
    lines.append('\t\t(instances')
    lines.append(f'\t\t\t(project "WaterFlowMonitor"')
    lines.append(f'\t\t\t\t(path "/{PROJ_UUID}"')
    lines.append(f'\t\t\t\t\t(reference "{ref}")')
    lines.append('\t\t\t\t\t(unit 1)')
    lines.append('\t\t\t\t)')
    lines.append('\t\t\t)')
    lines.append('\t\t)')

    lines.append('\t)')
    return '\n'.join(lines)


def wire(x1, y1, x2, y2):
    """Generate a wire entry"""
    return (f'\t(wire\n'
            f'\t\t(pts\n'
            f'\t\t\t(xy {x1} {y1}) (xy {x2} {y2})\n'
            f'\t\t)\n'
            f'\t\t(stroke\n'
            f'\t\t\t(width 0)\n'
            f'\t\t\t(type solid)\n'
            f'\t\t)\n'
            f'\t\t(uuid "{u()}")\n'
            f'\t)')


def label(name, x, y, angle=0, justify="left bottom"):
    """Generate a net label"""
    return (f'\t(label "{name}"\n'
            f'\t\t(at {x} {y} {angle})\n'
            f'\t\t(effects\n'
            f'\t\t\t(font\n'
            f'\t\t\t\t(size 1.27 1.27)\n'
            f'\t\t\t)\n'
            f'\t\t\t(justify {justify})\n'
            f'\t\t)\n'
            f'\t\t(uuid "{u()}")\n'
            f'\t)')


def junction(x, y):
    """Generate a junction point"""
    return (f'\t(junction\n'
            f'\t\t(at {x} {y})\n'
            f'\t\t(diameter 1.016)\n'
            f'\t\t(color 0 0 0 0)\n'
            f'\t\t(uuid "{u()}")\n'
            f'\t)')


# =====================================================================
# MAIN SCHEMATIC GENERATION
# =====================================================================

# Compute pin absolute positions for U1 at (127, 101.6)
U1_X, U1_Y = 127, 101.6
U1_y_offsets = [8.89, 6.35, 3.81, 1.27, -1.27, -3.81, -6.35, -8.89]

# Left pin connection points (at x = center - 12.7)
U1_left_pin_x = U1_X - 12.7  # 114.3
U1_left_pins = {}
left_names = ["5V", "GPO0", "GPO1", "GPO2", "GPO3", "GPO4", "GPO5/SDA", "GPO6/SCL"]
for i, (name, y_off) in enumerate(zip(left_names, U1_y_offsets)):
    U1_left_pins[i+1] = (U1_left_pin_x, U1_Y + y_off)

# Right pin connection points (at x = center + 12.7)
U1_right_pin_x = U1_X + 12.7  # 139.7
U1_right_pins = {}
right_names = ["3V3", "GPO10/RX", "GPO20/TX", "GPO21", "GND", "GPO9/BOOT", "GPO8", "GND"]
for i, (name, y_off) in enumerate(zip(right_names, U1_y_offsets)):
    U1_right_pins[i+9] = (U1_right_pin_x, U1_Y + y_off)

# J1 at (63.5, 96.52) - pins on left side at (-5.08, y, 0)
J1_X, J1_Y = 63.5, 96.52
J1_pin_x = J1_X - 5.08  # 58.42
J1_pins = {
    1: (J1_pin_x, J1_Y + 2.54),   # VCC at (58.42, 99.06)
    2: (J1_pin_x, J1_Y),           # SIG at (58.42, 96.52)
    3: (J1_pin_x, J1_Y - 2.54),   # GND at (58.42, 93.98)
}

# K1 at (190.5, 101.6) - left pins at (-10.16, y, 0), right pins at (10.16, y, 180)
K1_X, K1_Y = 190.5, 101.6
K1_left_pin_x = K1_X - 10.16  # 180.34
K1_right_pin_x = K1_X + 10.16  # 200.66
K1_left_pins = {
    1: (K1_left_pin_x, K1_Y + 5.08),   # IN
    2: (K1_left_pin_x, K1_Y),           # VCC
    3: (K1_left_pin_x, K1_Y - 5.08),   # GND
}
K1_right_pins = {
    4: (K1_right_pin_x, K1_Y + 5.08),   # COM
    5: (K1_right_pin_x, K1_Y),           # NO
    6: (K1_right_pin_x, K1_Y - 5.08),   # NC
}

# J2 at (241.3, 101.6) - 3-pin terminal, pins on left side
J2_X, J2_Y = 241.3, 101.6
J2_pin_x = J2_X - 5.08  # 236.22
J2_pins = {
    1: (J2_pin_x, J2_Y + 2.54),   # COM
    2: (J2_pin_x, J2_Y),           # NO
    3: (J2_pin_x, J2_Y - 2.54),   # NC
}

# S1 at (63.5, 149.86) - pins on left side
S1_X, S1_Y = 63.5, 149.86
S1_pin_x = S1_X - 5.08  # 58.42
S1_pins = {
    1: (S1_pin_x, S1_Y),           # A
    2: (S1_pin_x, S1_Y - 2.54),   # B
}

# R1 at (88.9, 137.16) - rotated 90 degrees (vertical)
# When rotated 90°, pin 1 (originally at -5.08, 0) becomes (0, -5.08) relative
# Pin 1 connection point: (88.9, 137.16 - 5.08) = (88.9, 132.08)
# Pin 2 connection point: (88.9, 137.16 + 5.08) = (88.9, 142.24)
R1_X, R1_Y = 88.9, 137.16
R1_p1 = (R1_X, R1_Y - 5.08)  # Top (pin 1)
R1_p2 = (R1_X, R1_Y + 5.08)  # Bottom (pin 2)

# J3 at (190.5, 149.86) - 2-pin terminal, pins on left side
J3_X, J3_Y = 190.5, 149.86
J3_pin_x = J3_X - 5.08  # 185.42
J3_pins = {
    1: (J3_pin_x, J3_Y),           # RX
    2: (J3_pin_x, J3_Y - 2.54),   # TX
}

# R2 at (149.86, 137.16) - rotated 90 degrees (vertical)
R2_X, R2_Y = 149.86, 137.16
R2_p1 = (R2_X, R2_Y - 5.08)  # Top (pin 1)
R2_p2 = (R2_X, R2_Y + 5.08)  # Bottom (pin 2)

# Wire stub length
STUB = 5.08

# Build the schematic
sch = []

# Header
sch.append('(kicad_sch')
sch.append('\t(version 20250114)')
sch.append('\t(generator "eeschema")')
sch.append(f'\t(generator_version "9.0")')
sch.append(f'\t(uuid "{PROJ_UUID}")')
sch.append('\t(paper "A4")')
sch.append('\t(title_block')
sch.append('\t\t(title "WaterFlowMonitor")')
sch.append('\t)')

# lib_symbols section
sch.append('\t(lib_symbols')
sch.append(lib_symbol_esp32())
sch.append(lib_symbol_kf2edg_3p())
sch.append(lib_symbol_kf2edg_2p())
sch.append(lib_symbol_relay())
sch.append(lib_symbol_leak_electrode())
sch.append(lib_symbol_R())
sch.append(lib_symbol_power("power:+5V", "+5V", 'Power symbol creates a global label with name "+5V"'))
sch.append(lib_symbol_power("power:+3V3", "+3V3", 'Power symbol creates a global label with name "+3V3"'))
sch.append(lib_symbol_power("power:GND", "GND", 'Power symbol creates a global label with name "GND" , ground'))
sch.append('\t)')

# =====================================================================
# WIRES AND JUNCTIONS
# =====================================================================

wires = []
labels_list = []
junctions = []

# --- U1 Left side wires ---
# Pin 1 (5V) - wire left to +5V power symbol
wires.append(wire(U1_left_pins[1][0], U1_left_pins[1][1],
                   U1_left_pins[1][0] - STUB, U1_left_pins[1][1]))

# Pin 2 (GPO0) - unused, short wire stub
wires.append(wire(U1_left_pins[2][0], U1_left_pins[2][1],
                   U1_left_pins[2][0] - STUB, U1_left_pins[2][1]))

# Pin 3 (GPO1) - FLOW_SIG label
wires.append(wire(U1_left_pins[3][0], U1_left_pins[3][1],
                   U1_left_pins[3][0] - STUB, U1_left_pins[3][1]))
labels_list.append(label("FLOW_SIG", U1_left_pins[3][0] - STUB, U1_left_pins[3][1], 0, "right bottom"))

# Pin 4 (GPO2) - RELAY_CTL label
wires.append(wire(U1_left_pins[4][0], U1_left_pins[4][1],
                   U1_left_pins[4][0] - STUB, U1_left_pins[4][1]))
labels_list.append(label("RELAY_CTL", U1_left_pins[4][0] - STUB, U1_left_pins[4][1], 0, "right bottom"))

# Pin 5 (GPO3) - unused
wires.append(wire(U1_left_pins[5][0], U1_left_pins[5][1],
                   U1_left_pins[5][0] - STUB, U1_left_pins[5][1]))

# Pin 6 (GPO4) - LEAK_SIG label
wires.append(wire(U1_left_pins[6][0], U1_left_pins[6][1],
                   U1_left_pins[6][0] - STUB, U1_left_pins[6][1]))
labels_list.append(label("LEAK_SIG", U1_left_pins[6][0] - STUB, U1_left_pins[6][1], 0, "right bottom"))

# Pin 7 (GPO5/SDA) - unused
wires.append(wire(U1_left_pins[7][0], U1_left_pins[7][1],
                   U1_left_pins[7][0] - STUB, U1_left_pins[7][1]))

# Pin 8 (GPO6/SCL) - unused
wires.append(wire(U1_left_pins[8][0], U1_left_pins[8][1],
                   U1_left_pins[8][0] - STUB, U1_left_pins[8][1]))

# --- U1 Right side wires ---
# Pin 9 (3V3) - wire right to +3V3 power symbol
wires.append(wire(U1_right_pins[9][0], U1_right_pins[9][1],
                   U1_right_pins[9][0] + STUB, U1_right_pins[9][1]))

# Pin 10 (GPO10/RX) - UART_RX label
wires.append(wire(U1_right_pins[10][0], U1_right_pins[10][1],
                   U1_right_pins[10][0] + STUB, U1_right_pins[10][1]))
labels_list.append(label("UART_RX", U1_right_pins[10][0] + STUB, U1_right_pins[10][1], 0, "left bottom"))

# Pin 11 (GPO20/TX) - UART_TX label
wires.append(wire(U1_right_pins[11][0], U1_right_pins[11][1],
                   U1_right_pins[11][0] + STUB, U1_right_pins[11][1]))
labels_list.append(label("UART_TX", U1_right_pins[11][0] + STUB, U1_right_pins[11][1], 0, "left bottom"))

# Pin 12 (GPO21) - unused
wires.append(wire(U1_right_pins[12][0], U1_right_pins[12][1],
                   U1_right_pins[12][0] + STUB, U1_right_pins[12][1]))

# Pin 13 (GND) - GND power symbol
wires.append(wire(U1_right_pins[13][0], U1_right_pins[13][1],
                   U1_right_pins[13][0] + STUB, U1_right_pins[13][1]))

# Pin 14 (GPO9/BOOT) - BOOT_PULLUP label
wires.append(wire(U1_right_pins[14][0], U1_right_pins[14][1],
                   U1_right_pins[14][0] + STUB, U1_right_pins[14][1]))
labels_list.append(label("BOOT_PULLUP", U1_right_pins[14][0] + STUB, U1_right_pins[14][1], 0, "left bottom"))

# Pin 15 (GPO8) - unused
wires.append(wire(U1_right_pins[15][0], U1_right_pins[15][1],
                   U1_right_pins[15][0] + STUB, U1_right_pins[15][1]))

# Pin 16 (GND) - GND power symbol
wires.append(wire(U1_right_pins[16][0], U1_right_pins[16][1],
                   U1_right_pins[16][0] + STUB, U1_right_pins[16][1]))

# --- J1 wires ---
# Pin 1 (VCC) - wire left to +5V power symbol
wires.append(wire(J1_pins[1][0], J1_pins[1][1],
                   J1_pins[1][0] - STUB, J1_pins[1][1]))

# Pin 2 (SIG) - FLOW_SIG label
wires.append(wire(J1_pins[2][0], J1_pins[2][1],
                   J1_pins[2][0] - STUB, J1_pins[2][1]))
labels_list.append(label("FLOW_SIG", J1_pins[2][0] - STUB, J1_pins[2][1], 0, "right bottom"))

# Pin 3 (GND) - wire left to GND power symbol
wires.append(wire(J1_pins[3][0], J1_pins[3][1],
                   J1_pins[3][0] - STUB, J1_pins[3][1]))

# --- K1 wires ---
# Pin 1 (IN) - wire left to RELAY_CTL label
wires.append(wire(K1_left_pins[1][0], K1_left_pins[1][1],
                   K1_left_pins[1][0] - STUB, K1_left_pins[1][1]))
labels_list.append(label("RELAY_CTL", K1_left_pins[1][0] - STUB, K1_left_pins[1][1], 0, "right bottom"))

# Pin 2 (VCC) - wire left to +5V power symbol
wires.append(wire(K1_left_pins[2][0], K1_left_pins[2][1],
                   K1_left_pins[2][0] - STUB, K1_left_pins[2][1]))

# Pin 3 (GND) - wire left to GND power symbol
wires.append(wire(K1_left_pins[3][0], K1_left_pins[3][1],
                   K1_left_pins[3][0] - STUB, K1_left_pins[3][1]))

# Pin 4 (COM) - wire right to RELAY_COM label
wires.append(wire(K1_right_pins[4][0], K1_right_pins[4][1],
                   K1_right_pins[4][0] + STUB, K1_right_pins[4][1]))
labels_list.append(label("RELAY_COM", K1_right_pins[4][0] + STUB, K1_right_pins[4][1], 0, "left bottom"))

# Pin 5 (NO) - wire right to RELAY_NO label
wires.append(wire(K1_right_pins[5][0], K1_right_pins[5][1],
                   K1_right_pins[5][0] + STUB, K1_right_pins[5][1]))
labels_list.append(label("RELAY_NO", K1_right_pins[5][0] + STUB, K1_right_pins[5][1], 0, "left bottom"))

# Pin 6 (NC) - wire right to RELAY_NC label
wires.append(wire(K1_right_pins[6][0], K1_right_pins[6][1],
                   K1_right_pins[6][0] + STUB, K1_right_pins[6][1]))
labels_list.append(label("RELAY_NC", K1_right_pins[6][0] + STUB, K1_right_pins[6][1], 0, "left bottom"))

# --- J2 wires ---
# Pin 1 (COM) - wire left to RELAY_COM label
wires.append(wire(J2_pins[1][0], J2_pins[1][1],
                   J2_pins[1][0] - STUB, J2_pins[1][1]))
labels_list.append(label("RELAY_COM", J2_pins[1][0] - STUB, J2_pins[1][1], 0, "right bottom"))

# Pin 2 (NO) - wire left to RELAY_NO label
wires.append(wire(J2_pins[2][0], J2_pins[2][1],
                   J2_pins[2][0] - STUB, J2_pins[2][1]))
labels_list.append(label("RELAY_NO", J2_pins[2][0] - STUB, J2_pins[2][1], 0, "right bottom"))

# Pin 3 (NC) - wire left to RELAY_NC label
wires.append(wire(J2_pins[3][0], J2_pins[3][1],
                   J2_pins[3][0] - STUB, J2_pins[3][1]))
labels_list.append(label("RELAY_NC", J2_pins[3][0] - STUB, J2_pins[3][1], 0, "right bottom"))

# --- S1 wires ---
# Pin 1 (A) - wire left to LEAK_SIG label
wires.append(wire(S1_pins[1][0], S1_pins[1][1],
                   S1_pins[1][0] - STUB, S1_pins[1][1]))
labels_list.append(label("LEAK_SIG", S1_pins[1][0] - STUB, S1_pins[1][1], 0, "right bottom"))

# Pin 2 (B) - wire left to GND power symbol
wires.append(wire(S1_pins[2][0], S1_pins[2][1],
                   S1_pins[2][0] - STUB, S1_pins[2][1]))

# --- R1 wires (vertical, rotated 90°) ---
# Pin 1 (top) - wire up to +3V3 power symbol
wires.append(wire(R1_p1[0], R1_p1[1], R1_p1[0], R1_p1[1] - STUB))

# Pin 2 (bottom) - wire down to LEAK_SIG label
wires.append(wire(R1_p2[0], R1_p2[1], R1_p2[0], R1_p2[1] + STUB))
labels_list.append(label("LEAK_SIG", R1_p2[0], R1_p2[1] + STUB, 0, "left bottom"))

# Connect R1 bottom to S1 pin A (via label, already done)
# Add a junction where R1 bottom wire meets the LEAK_SIG net
junctions.append(junction(R1_p2[0], R1_p2[1] + STUB))

# --- J3 wires ---
# Pin 1 (RX) - wire left to UART_RX label
wires.append(wire(J3_pins[1][0], J3_pins[1][1],
                   J3_pins[1][0] - STUB, J3_pins[1][1]))
labels_list.append(label("UART_RX", J3_pins[1][0] - STUB, J3_pins[1][1], 0, "right bottom"))

# Pin 2 (TX) - wire left to UART_TX label
wires.append(wire(J3_pins[2][0], J3_pins[2][1],
                   J3_pins[2][0] - STUB, J3_pins[2][1]))
labels_list.append(label("UART_TX", J3_pins[2][0] - STUB, J3_pins[2][1], 0, "right bottom"))

# --- R2 wires (vertical, rotated 90°) ---
# Pin 1 (top) - wire up to +3V3 power symbol
wires.append(wire(R2_p1[0], R2_p1[1], R2_p1[0], R2_p1[1] - STUB))

# Pin 2 (bottom) - wire down to BOOT_PULLUP label
wires.append(wire(R2_p2[0], R2_p2[1], R2_p2[0], R2_p2[1] + STUB))
labels_list.append(label("BOOT_PULLUP", R2_p2[0], R2_p2[1] + STUB, 0, "left bottom"))

# Connect R2 bottom to U1 GPO9/BOOT (via label, already done)
junctions.append(junction(R2_p2[0], R2_p2[1] + STUB))

# =====================================================================
# POWER SYMBOLS
# =====================================================================

def power_symbol(power_type, ref, at_x, at_y):
    """Generate a placed power symbol"""
    return placed_symbol(
        lib_id=f"power:{power_type}",
        ref=ref,
        value=power_type,
        at_x=at_x,
        at_y=at_y,
        angle=0,
        pins=["1"],
        prop_offsets=[at_x, at_y - 3.81 if power_type != "GND" else at_y + 2.54,
                      at_x, at_y - 3.81 - 2.54 if power_type != "GND" else at_y + 2.54 + 2.54,
                      0, 0]
    )

power_symbols = []

# #PWR01: +5V near U1 pin 1
pwr01_x = U1_left_pins[1][0] - STUB
pwr01_y = U1_left_pins[1][1]
power_symbols.append(placed_symbol(
    lib_id="power:+5V", ref="#PWR01", value="+5V",
    at_x=pwr01_x, at_y=pwr01_y,
    pins=["1"],
    prop_offsets=[pwr01_x, pwr01_y + 3.81, pwr01_x, pwr01_y + 6.35, 0, 0]
))

# #PWR02: +3V3 near U1 pin 9
pwr02_x = U1_right_pins[9][0] + STUB
pwr02_y = U1_right_pins[9][1]
power_symbols.append(placed_symbol(
    lib_id="power:+3V3", ref="#PWR02", value="+3V3",
    at_x=pwr02_x, at_y=pwr02_y,
    pins=["1"],
    prop_offsets=[pwr02_x, pwr02_y + 3.81, pwr02_x, pwr02_y + 6.35, 0, 0]
))

# #PWR03: GND near U1 pin 13
pwr03_x = U1_right_pins[13][0] + STUB
pwr03_y = U1_right_pins[13][1]
power_symbols.append(placed_symbol(
    lib_id="power:GND", ref="#PWR03", value="GND",
    at_x=pwr03_x, at_y=pwr03_y,
    pins=["1"],
    prop_offsets=[pwr03_x, pwr03_y + 6.35, pwr03_x, pwr03_y + 3.81, 0, 0]
))

# #PWR04: GND near U1 pin 16
pwr04_x = U1_right_pins[16][0] + STUB
pwr04_y = U1_right_pins[16][1]
power_symbols.append(placed_symbol(
    lib_id="power:GND", ref="#PWR04", value="GND",
    at_x=pwr04_x, at_y=pwr04_y,
    pins=["1"],
    prop_offsets=[pwr04_x, pwr04_y + 6.35, pwr04_x, pwr04_y + 3.81, 0, 0]
))

# #PWR05: +5V near J1 pin 1
pwr05_x = J1_pins[1][0] - STUB
pwr05_y = J1_pins[1][1]
power_symbols.append(placed_symbol(
    lib_id="power:+5V", ref="#PWR05", value="+5V",
    at_x=pwr05_x, at_y=pwr05_y,
    pins=["1"],
    prop_offsets=[pwr05_x, pwr05_y + 3.81, pwr05_x, pwr05_y + 6.35, 0, 0]
))

# #PWR06: GND near J1 pin 3
pwr06_x = J1_pins[3][0] - STUB
pwr06_y = J1_pins[3][1]
power_symbols.append(placed_symbol(
    lib_id="power:GND", ref="#PWR06", value="GND",
    at_x=pwr06_x, at_y=pwr06_y,
    pins=["1"],
    prop_offsets=[pwr06_x, pwr06_y + 6.35, pwr06_x, pwr06_y + 3.81, 0, 0]
))

# #PWR07: +5V near K1 pin 2
pwr07_x = K1_left_pins[2][0] - STUB
pwr07_y = K1_left_pins[2][1]
power_symbols.append(placed_symbol(
    lib_id="power:+5V", ref="#PWR07", value="+5V",
    at_x=pwr07_x, at_y=pwr07_y,
    pins=["1"],
    prop_offsets=[pwr07_x, pwr07_y + 3.81, pwr07_x, pwr07_y + 6.35, 0, 0]
))

# #PWR08: GND near K1 pin 3
pwr08_x = K1_left_pins[3][0] - STUB
pwr08_y = K1_left_pins[3][1]
power_symbols.append(placed_symbol(
    lib_id="power:GND", ref="#PWR08", value="GND",
    at_x=pwr08_x, at_y=pwr08_y,
    pins=["1"],
    prop_offsets=[pwr08_x, pwr08_y + 6.35, pwr08_x, pwr08_y + 3.81, 0, 0]
))

# #PWR09: GND near S1 pin B
pwr09_x = S1_pins[2][0] - STUB
pwr09_y = S1_pins[2][1]
power_symbols.append(placed_symbol(
    lib_id="power:GND", ref="#PWR09", value="GND",
    at_x=pwr09_x, at_y=pwr09_y,
    pins=["1"],
    prop_offsets=[pwr09_x, pwr09_y + 6.35, pwr09_x, pwr09_y + 3.81, 0, 0]
))

# #PWR10: +3V3 near R1 top
pwr10_x = R1_p1[0]
pwr10_y = R1_p1[1] - STUB
power_symbols.append(placed_symbol(
    lib_id="power:+3V3", ref="#PWR10", value="+3V3",
    at_x=pwr10_x, at_y=pwr10_y,
    pins=["1"],
    prop_offsets=[pwr10_x, pwr10_y + 3.81, pwr10_x, pwr10_y + 6.35, 0, 0]
))

# #PWR11: +3V3 near R2 top
pwr11_x = R2_p1[0]
pwr11_y = R2_p1[1] - STUB
power_symbols.append(placed_symbol(
    lib_id="power:+3V3", ref="#PWR11", value="+3V3",
    at_x=pwr11_x, at_y=pwr11_y,
    pins=["1"],
    prop_offsets=[pwr11_x, pwr11_y + 3.81, pwr11_x, pwr11_y + 6.35, 0, 0]
))

# =====================================================================
# PLACED COMPONENTS
# =====================================================================

placed_components = []

# U1: ESP32-C3-0.42OLED
placed_components.append(placed_symbol(
    lib_id="WaterFlow:ESP32-C3-0.42OLED",
    ref="U1", value="ESP32-C3-0.42OLED",
    at_x=U1_X, at_y=U1_Y,
    footprint="WaterFlow:ESP32-C3-0.42OLED",
    pins=[str(i) for i in range(1, 17)],
    prop_offsets=[U1_X, U1_Y - 11.43 - 1.27, U1_X, U1_Y + 11.43 + 1.27, 0, 0]
))

# J1: KF2EDG-3P
placed_components.append(placed_symbol(
    lib_id="WaterFlow:KF2EDG-3P",
    ref="J1", value="KF2EDG-3P",
    at_x=J1_X, at_y=J1_Y,
    footprint="WaterFlow:KF2EDG-3P",
    pins=["1", "2", "3"],
    prop_offsets=[J1_X, J1_Y - 5.08 - 1.27, J1_X, J1_Y + 5.08 + 1.27, 0, 0]
))

# K1: RelayModule-1CH
placed_components.append(placed_symbol(
    lib_id="WaterFlow:RelayModule-1CH",
    ref="K1", value="RelayModule-1CH",
    at_x=K1_X, at_y=K1_Y,
    footprint="WaterFlow:RelayModule-1CH",
    pins=["1", "2", "3", "4", "5", "6"],
    prop_offsets=[K1_X, K1_Y - 8.89 - 1.27, K1_X, K1_Y + 8.89 + 1.27, 0, 0]
))

# J2: KF2EDG-3P
placed_components.append(placed_symbol(
    lib_id="WaterFlow:KF2EDG-3P",
    ref="J2", value="KF2EDG-3P",
    at_x=J2_X, at_y=J2_Y,
    footprint="WaterFlow:KF2EDG-3P",
    pins=["1", "2", "3"],
    prop_offsets=[J2_X, J2_Y - 5.08 - 1.27, J2_X, J2_Y + 5.08 + 1.27, 0, 0]
))

# S1: WaterLeakElectrode
placed_components.append(placed_symbol(
    lib_id="WaterFlow:WaterLeakElectrode",
    ref="S1", value="WaterLeakElectrode",
    at_x=S1_X, at_y=S1_Y,
    footprint="WaterFlow:WaterLeakElectrode",
    pins=["1", "2"],
    prop_offsets=[S1_X, S1_Y - 2.54 - 1.27, S1_X, S1_Y + 5.08 + 1.27, 0, 0]
))

# R1: Device:R (rotated 90°)
placed_components.append(placed_symbol(
    lib_id="Device:R",
    ref="R1", value="10K",
    at_x=R1_X, at_y=R1_Y,
    angle=90,
    footprint="Resistor_SMD:R_0805_2012Metric",
    pins=["1", "2"],
    prop_offsets=[R1_X - 1.27, R1_Y, R1_X + 1.27, R1_Y, 90, 90]
))

# J3: KF2EDG-2P
placed_components.append(placed_symbol(
    lib_id="WaterFlow:KF2EDG-2P",
    ref="J3", value="KF2EDG-2P",
    at_x=J3_X, at_y=J3_Y,
    footprint="WaterFlow:KF2EDG-2P",
    pins=["1", "2"],
    prop_offsets=[J3_X, J3_Y - 2.54 - 1.27, J3_X, J3_Y + 5.08 + 1.27, 0, 0]
))

# R2: Device:R (rotated 90°)
placed_components.append(placed_symbol(
    lib_id="Device:R",
    ref="R2", value="10K",
    at_x=R2_X, at_y=R2_Y,
    angle=90,
    footprint="Resistor_SMD:R_0805_2012Metric",
    pins=["1", "2"],
    prop_offsets=[R2_X - 1.27, R2_Y, R2_X + 1.27, R2_Y, 90, 90]
))

# =====================================================================
# ASSEMBLE FINAL SCHEMATIC
# =====================================================================

# Add junctions
for j in junctions:
    sch.append(j)

# Add wires
for w in wires:
    sch.append(w)

# Add labels
for l in labels_list:
    sch.append(l)

# Add placed components
for c in placed_components:
    sch.append(c)

# Add power symbols
for p in power_symbols:
    sch.append(p)

# Sheet instances
sch.append('\t(sheet_instances')
sch.append('\t\t(path "/")')
sch.append('\t\t\t(page "1")')
sch.append('\t\t)')
sch.append('\t)')

# Embedded fonts (at file end)
sch.append('\t(embedded_fonts no)')
sch.append(')')

# Write to file
output_path = "/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch"
with open(output_path, 'w') as f:
    f.write('\n'.join(sch) + '\n')

print(f"Generated {output_path}")
