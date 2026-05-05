#!/usr/bin/env python3
"""Generate WaterFlowMonitor.kicad_pcb for KiCad 10"""

import uuid
import os

PROJECT_DIR = "/Users/perry/Desktop/WaterFlowMonitor"
PCB_FILE = os.path.join(PROJECT_DIR, "WaterFlowMonitor.kicad_pcb")

def gen_uuid():
    return str(uuid.uuid4())

# ========== NET DEFINITIONS ==========
# From netlist export
NETS = [
    (0, ""),
    (1, "+3V3"),
    (2, "+5V"),
    (3, "FLOW_SIG"),
    (4, "GND"),
    (5, "GPO3"),
    (6, "I2C_SCL"),
    (7, "I2C_SDA"),
    (8, "LEAK_SIG"),
    (9, "RELAY_COM"),
    (10, "RELAY_NO"),
    (11, "RELAY_SIG"),
    (12, "UART_RX"),
    (13, "UART_TX"),
]

# ========== COMPONENT PLACEMENT ==========
# Board: 55mm x 45mm, origin at top-left
# All positions in mm

COMPONENTS = [
    # (ref, fp_lib, fp_name, x, y, rotation, net_map)
    # U1: ESP32-C3-0.42OLED at center
    ("U1", "WaterFlow", "ESP32-C3-0.42OLED", 27.5, 22.5, 0,
     {1:2, 3:3, 4:11, 6:8, 9:1, 10:12, 11:13, 13:4, 16:4}),
    
    # J1: WaterFlow Sensor (KF2EDG-3P) - left side
    ("J1", "WaterFlow", "KF2EDG-3P", 5.0, 15.0, 90,
     {1:2, 2:3, 3:4}),
    
    # K1: Relay Module - right side
    ("K1", "WaterFlow", "RelayModule-1CH", 45.0, 15.0, 0,
     {1:11, 2:2, 3:4, 4:9, 5:10}),
    
    # J2: UART Connector (KF2EDG-3P) - bottom center
    ("J2", "WaterFlow", "KF2EDG-3P", 27.5, 40.0, 0,
     {1:12, 2:4, 3:13}),
    
    # S1: WaterLeakElectrode - bottom left
    ("S1", "WaterFlow", "WaterLeakElectrode", 5.0, 35.0, 90,
     {1:8, 2:4}),
    
    # J3: Relay Output (KF2EDG-2P) - bottom right
    ("J3", "WaterFlow", "KF2EDG-2P", 45.0, 35.0, 0,
     {1:9, 2:10}),
    
    # R1: 10K pull-up for RELAY_SIG
    ("R1", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", 15.0, 10.0, 0,
     {1:1, 2:11}),
    
    # R2: 10K pull-up for LEAK_SIG
    ("R2", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", 15.0, 30.0, 0,
     {1:1, 2:8}),
]

# ========== PAD POSITIONS WITHIN FOOTPRINTS ==========
# These must match the actual footprint definitions

FP_PADS = {
    "ESP32-C3-0.42OLED": {
        1: (-8.89, 8.89), 2: (-8.89, 6.35), 3: (-8.89, 3.81), 4: (-8.89, 1.27),
        5: (-8.89, -1.27), 6: (-8.89, -3.81), 7: (-8.89, -6.35), 8: (-8.89, -8.89),
        9: (8.89, 8.89), 10: (8.89, 6.35), 11: (8.89, 3.81), 12: (8.89, 1.27),
        13: (8.89, -1.27), 14: (8.89, -3.81), 15: (8.89, -6.35), 16: (8.89, -8.89),
    },
    "KF2EDG-2P": {
        1: (-1.27, 0), 2: (1.27, 0),
    },
    "KF2EDG-3P": {
        1: (-2.54, 0), 2: (0, 0), 3: (2.54, 0),
    },
    "RelayModule-1CH": {
        1: (-6.35, 0), 2: (-3.81, 0), 3: (-1.27, 0),
        4: (1.27, 0), 5: (3.81, 0), 6: (6.35, 0),
    },
    "WaterLeakElectrode": {
        1: (-1.27, 0), 2: (1.27, 0),
    },
    "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal": {
        1: (0, 0), 2: (7.62, 0),
    },
}

def get_pad_abs_pos(fp_name, pad_num, comp_x, comp_y, comp_rot):
    """Get absolute pad position given component placement."""
    if fp_name not in FP_PADS:
        raise ValueError(f"Unknown footprint: {fp_name}")
    if pad_num not in FP_PADS[fp_name]:
        raise ValueError(f"Unknown pad {pad_num} in {fp_name}")
    
    px, py = FP_PADS[fp_name][pad_num]
    
    # Apply rotation
    if comp_rot == 0:
        ax, ay = px, py
    elif comp_rot == 90:
        ax, ay = -py, px
    elif comp_rot == 180:
        ax, ay = -px, -py
    elif comp_rot == 270:
        ax, ay = py, -px
    else:
        ax, ay = px, py
    
    return (round(comp_x + ax, 2), round(comp_y + ay, 2))

# ========== GENERATE PCB FILE ==========

def generate_header():
    return """(kicad_pcb
  (version 20241229)
  (generator "pcbnew")
  (generator_version "10.0")
  (general
    (thickness 1.6)
    (legacy_teardrops no)
  )
  (paper "A4")
  (title_block
    (title "WaterFlowMonitor")
  )"""

def generate_layers():
    return """
  (layers
    (0 "F.Cu" signal)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (35 "F.Paste" user)
    (36 "B.Paste" user)
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.SilkS" user "B.Silkscreen")
    (39 "F.Mask" user)
    (40 "B.Mask" user)
    (44 "Edge.Cuts" user)
    (45 "Margin" user)
    (46 "F.CrtYd" user "F.Courtyard")
    (47 "B.CrtYd" user "B.Courtyard")
    (48 "F.Fab" user)
    (49 "B.Fab" user)
  )"""

def generate_setup():
    return """
  (setup
    (pad_to_mask_clearance 0)
    (allow_soldermask_bridges_in_footprints no)
    (pcbplotparams
      (layerselection 0x00010fc_ffffffff)
      (plot_on_all_layers_selection 0x0000000_00000000)
      (disableapertmacros no)
      (usegerberextensions no)
      (usegerberattributes yes)
      (usegerberadvancedattributes yes)
      (creategerberjobfile yes)
      (dashed_line_dash_ratio 12.000000)
      (dashed_line_gap_ratio 3.000000)
      (svgprecision 4)
      (plotframeref no)
      (viasonmask no)
      (mode 1)
      (useauxorigin no)
      (hpglpennumber 1)
      (hpglpenspeed 20)
      (hpglpendiameter 15.000000)
      (pdf_front_fp_property_popups yes)
      (pdf_back_fp_property_popups yes)
      (dxfpolygonmode yes)
      (dxfimperialunits yes)
      (dxfusepcbnewfont yes)
      (psnegative no)
      (psa4output no)
      (plotreference yes)
      (plotvalue yes)
      (plotfptext yes)
      (plotinvisibletext no)
      (sketchpadsonfab no)
      (subtractmaskfromsilk no)
      (outputformat 1)
      (mirror no)
      (drillshape 1)
      (scaleselection 1)
      (outputdirectory "")
    )
  )"""

def generate_nets():
    lines = []
    for code, name in NETS:
        if name:
            lines.append(f'  (net {code} "{name}")')
        else:
            lines.append(f'  (net {code} "")')
    return "\n".join(lines)

def generate_footprint(ref, fp_lib, fp_name, x, y, rotation, net_map):
    """Generate a footprint instance with pad net assignments."""
    uid = gen_uuid()
    full_fp = f"{fp_lib}:{fp_name}"
    
    lines = []
    lines.append(f'  (footprint "{full_fp}"')
    lines.append(f'    (layer "F.Cu")')
    lines.append(f'    (uuid "{uid}")')
    lines.append(f'    (at {x} {y} {rotation})')
    lines.append(f'    (descr "{fp_name}")')
    lines.append(f'    (tags "{fp_name}")')
    lines.append(f'    (property "Reference" "{ref}"')
    lines.append(f'      (at 0 -2 0)')
    lines.append(f'      (layer "F.SilkS")')
    lines.append(f'      (uuid "{gen_uuid()}")')
    lines.append(f'      (effects')
    lines.append(f'        (font')
    lines.append(f'          (size 1 1)')
    lines.append(f'          (thickness 0.15)')
    lines.append(f'        )')
    lines.append(f'      )')
    lines.append(f'    )')
    lines.append(f'    (property "Value" "{fp_name}"')
    lines.append(f'      (at 0 2 0)')
    lines.append(f'      (layer "F.Fab")')
    lines.append(f'      (uuid "{gen_uuid()}")')
    lines.append(f'      (effects')
    lines.append(f'        (font')
    lines.append(f'          (size 1 1)')
    lines.append(f'          (thickness 0.15)')
    lines.append(f'        )')
    lines.append(f'      )')
    lines.append(f'    )')
    lines.append(f'    (attr through_hole)')
    
    # Generate pads with net assignments
    for pad_num, net_code in net_map.items():
        pad_uid = gen_uuid()
        net_name = NETS[net_code][1] if net_code < len(NETS) else ""
        
        # Get pad position within footprint
        if fp_name in FP_PADS and pad_num in FP_PADS[fp_name]:
            px, py = FP_PADS[fp_name][pad_num]
        else:
            px, py = 0, 0
        
        lines.append(f'    (pad "{pad_num}" thru_hole circle')
        lines.append(f'      (at {px} {py})')
        lines.append(f'      (size 1.8 1.8)')
        lines.append(f'      (drill 1.0)')
        lines.append(f'      (layers "*.Cu" "*.Mask")')
        lines.append(f'      (net {net_code} "{net_name}")')
        lines.append(f'      (uuid "{pad_uid}")')
        lines.append(f'    )')
    
    lines.append(f'  )')
    return "\n".join(lines)

def generate_board_outline():
    """Generate board edge cuts and mounting holes."""
    lines = []
    # Board outline - rectangle 55x45mm
    lines.append('  (gr_rect')
    lines.append('    (start 0 0)')
    lines.append('    (end 55 45)')
    lines.append('    (stroke (width 0.1) (type solid))')
    lines.append('    (fill no)')
    lines.append('    (layer "Edge.Cuts")')
    lines.append('    (uuid "{})"'.format(gen_uuid()))
    lines.append('  )')
    
    # 4 mounting holes M2.5 (2.7mm drill) at corners
    holes = [
        (3.5, 3.5),    # top-left
        (51.5, 3.5),   # top-right
        (3.5, 41.5),   # bottom-left
        (51.5, 41.5),  # bottom-right
    ]
    for hx, hy in holes:
        lines.append(f'  (pad "" thru_hole circle')
        lines.append(f'    (at {hx} {hy})')
        lines.append(f'    (size 3.5 3.5)')
        lines.append(f'    (drill 2.7)')
        lines.append(f'    (layers "*.Cu" "*.Mask")')
        lines.append(f'    (uuid "{gen_uuid()}")')
        lines.append(f'  )')
    
    return "\n".join(lines)

def generate_tracks():
    """Generate copper tracks connecting pads."""
    tracks = []
    
    # Calculate absolute pad positions for all components
    pad_positions = {}  # (ref, pad_num) -> (x, y)
    for ref, fp_lib, fp_name, x, y, rot, net_map in COMPONENTS:
        for pad_num in net_map:
            abs_pos = get_pad_abs_pos(fp_name, pad_num, x, y, rot)
            pad_positions[(ref, pad_num)] = abs_pos
    
    # Define connections: (net_code, (ref1, pad1), (ref2, pad2), width)
    # Power nets use 0.6mm, signals use 0.25mm
    connections = [
        # +5V (net 2)
        (2, ("U1", 1), ("J1", 1), 0.6),
        (2, ("U1", 1), ("K1", 2), 0.6),
        
        # +3V3 (net 1)
        (1, ("U1", 9), ("R1", 1), 0.6),
        (1, ("U1", 9), ("R2", 1), 0.6),
        
        # GND (net 4) - connect to ground plane, minimal tracks
        (4, ("U1", 13), ("U1", 16), 0.6),
        
        # FLOW_SIG (net 3)
        (3, ("U1", 3), ("J1", 2), 0.25),
        
        # RELAY_SIG (net 11)
        (11, ("U1", 4), ("K1", 1), 0.25),
        (11, ("U1", 4), ("R1", 2), 0.25),
        
        # LEAK_SIG (net 8)
        (8, ("U1", 6), ("S1", 1), 0.25),
        (8, ("U1", 6), ("R2", 2), 0.25),
        
        # UART_RX (net 12)
        (12, ("U1", 10), ("J2", 1), 0.25),
        
        # UART_TX (net 13)
        (13, ("U1", 11), ("J2", 3), 0.25),
        
        # RELAY_COM (net 9)
        (9, ("K1", 4), ("J3", 1), 0.25),
        
        # RELAY_NO (net 10)
        (10, ("K1", 5), ("J3", 2), 0.25),
    ]
    
    for net_code, (ref1, pad1), (ref2, pad2), width in connections:
        if (ref1, pad1) not in pad_positions or (ref2, pad2) not in pad_positions:
            continue
        x1, y1 = pad_positions[(ref1, pad1)]
        x2, y2 = pad_positions[(ref2, pad2)]
        
        # Simple L-shaped routing: horizontal then vertical
        # Add a midpoint
        mid_x = x2
        mid_y = y1
        
        net_name = NETS[net_code][1] if net_code < len(NETS) else ""
        
        # Segment 1: horizontal
        tracks.append(f'  (segment')
        tracks.append(f'    (start {x1} {y1})')
        tracks.append(f'    (end {mid_x} {mid_y})')
        tracks.append(f'    (width {width})')
        tracks.append(f'    (layer "F.Cu")')
        tracks.append(f'    (net {net_code})')
        tracks.append(f'    (uuid "{gen_uuid()}")')
        tracks.append(f'  )')
        
        # Segment 2: vertical
        tracks.append(f'  (segment')
        tracks.append(f'    (start {mid_x} {mid_y})')
        tracks.append(f'    (end {x2} {y2})')
        tracks.append(f'    (width {width})')
        tracks.append(f'    (layer "F.Cu")')
        tracks.append(f'    (net {net_code})')
        tracks.append(f'    (uuid "{gen_uuid()}")')
        tracks.append(f'  )')
    
    return "\n".join(tracks)

def generate_ground_zone():
    """Generate ground pour on B.Cu."""
    return """  (zone
    (net 4)
    (net_name "GND")
    (layer "B.Cu")
    (uuid "{}")
    (hatch edge 0.5)
    (connect_pads
      (clearance 0.508)
    )
    (min_thickness 0.25)
    (filled_areas_thickness no)
    (fill yes
      (thermal_gap 0.5)
      (thermal_bridge_width 0.5)
    )
    (polygon
      (pts
        (xy 0 0)
        (xy 55 0)
        (xy 55 45)
        (xy 0 45)
      )
    )
  )""".format(gen_uuid())

def main():
    lines = []
    lines.append(generate_header())
    lines.append(generate_layers())
    lines.append(generate_setup())
    lines.append(generate_nets())
    
    # Footprints
    for ref, fp_lib, fp_name, x, y, rot, net_map in COMPONENTS:
        lines.append(generate_footprint(ref, fp_lib, fp_name, x, y, rot, net_map))
    
    # Board outline and mounting holes
    lines.append(generate_board_outline())
    
    # Tracks
    lines.append(generate_tracks())
    
    # Ground zone
    lines.append(generate_ground_zone())
    
    lines.append("  (embedded_fonts no)")
    lines.append(")")
    
    pcb_content = "\n".join(lines)
    
    with open(PCB_FILE, 'w') as f:
        f.write(pcb_content)
    
    print(f"Generated {PCB_FILE}")
    print(f"Size: {len(pcb_content)} bytes, {pcb_content.count(chr(10))} lines")

if __name__ == "__main__":
    main()
