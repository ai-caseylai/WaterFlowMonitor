#!/usr/bin/env python3
"""Fix the KiCad schematic file - comprehensive repair.

Issues to fix:
1. #PWR11 symbol instance missing closing paren
2. Misplaced PWR_FLAG library symbol definition (outside lib_symbols)
3. Floating point coordinates (97.78999999999999, 106.67999999999999, 115.57000000000001)
4. Short-circuit wire from +5V to GND area (170.18,101.6 → 170.18,106.68)
5. PWR_FLAG instances with wrong positions (#FLG02, #FLG03)
6. Missing proper connections for PWR_FLAGs to power nets
"""

import uuid

SCH_PATH = "/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch"

with open(SCH_PATH, "r") as f:
    content = f.read()

lines = content.split('\n')

# Find key positions
# 1. The #PWR11 instances block ends at line 3112 (0-indexed: 3111)
# 2. Misplaced PWR_FLAG def starts at line 3113 (0-indexed: 3112)  
# 3. Misplaced PWR_FLAG def + extra parens end before the orphaned junctions

# Find the misplaced PWR_FLAG start
misplaced_start = None
for i, line in enumerate(lines):
    if line.strip() == '(symbol "power:PWR_FLAG"' and i > 2000:
        misplaced_start = i
        break

# Find the end of the misplaced section (including extra closing parens)
# We look for where the orphaned junctions start
orphan_section_start = None
for i in range(misplaced_start, len(lines)):
    if lines[i].strip().startswith('(junction') and '(at 142.24 92.71)' in lines[i+1] if i+1 < len(lines) else False:
        orphan_section_start = i
        break

# Find where the PWR_FLAG instances start
pwrflag_instance_start = None
for i in range(orphan_section_start, len(lines)):
    if '(lib_id "power:PWR_FLAG")' in lines[i]:
        pwrflag_instance_start = i - 1  # The (symbol line before it
        break

# Find where sheet_instances starts (end of all symbol instances)
sheet_instances_line = None
for i in range(pwrflag_instance_start, len(lines)):
    if lines[i].strip() == '(sheet_instances':
        sheet_instances_line = i
        break

print(f"Misplaced PWR_FLAG def starts at line {misplaced_start + 1}")
print(f"Orphan section starts at line {orphan_section_start + 1}")
print(f"PWR_FLAG instances start at line {pwrflag_instance_start + 1}")
print(f"Sheet instances at line {sheet_instances_line + 1}")

# Now build the corrected file
# Part 1: Everything up to and including the #PWR11 instances closing
# (line 3112, which is index 3111)
part1 = lines[:misplaced_start]  # Up to line 3112 (0-indexed 3111 is the last line to keep)

# The last line in part1 is the closing ) of #PWR11 instances block
# We need to add the closing ) for the #PWR11 (symbol ...) block
part1.append('\t)')  # Close the #PWR11 symbol instance

# Part 2: The corrected junctions and wires for PWR_FLAG connections
# We need:
# - Junction at (142.24, 92.71) for +3V3 net connection point
# - Junction at (175.26, 101.6) for +5V net T-junction
# - Junction at (175.26, 106.68) for GND net T-junction
# - Wire from (142.24, 92.71) to (142.24, 97.79) for +3V3 PWR_FLAG
# - Wire from (170.18, 101.6) to (175.26, 101.6) for +5V PWR_FLAG
# - Wire from (170.18, 106.68) to (175.26, 106.68) for GND PWR_FLAG

new_junctions_and_wires = """
\t(junction
\t\t(at 142.24 92.71)
\t\t(diameter 1.016)
\t\t(color 0 0 0 0)
\t\t(uuid "30390afa-b71c-44fc-aad3-2b3e0fec75b0")
\t)
\t(junction
\t\t(at 175.26 101.6)
\t\t(diameter 1.016)
\t\t(color 0 0 0 0)
\t\t(uuid "c3918d18-7f73-4dcc-a043-93bc38da67e1")
\t)
\t(junction
\t\t(at 175.26 106.68)
\t\t(diameter 1.016)
\t\t(color 0 0 0 0)
\t\t(uuid "9011d2fe-02ff-4d76-a518-da67c39e9303")
\t)
\t(wire
\t\t(pts
\t\t\t(xy 142.24 92.71) (xy 142.24 97.79)
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type solid)
\t\t)
\t\t(uuid "ee43983c-355d-4a0f-b5be-bd879870808c")
\t)
\t(wire
\t\t(pts
\t\t\t(xy 170.18 101.6) (xy 175.26 101.6)
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type solid)
\t\t)
\t\t(uuid "2e158a00-bb56-4dd5-9f8d-e9dad2c4f7d6")
\t)
\t(wire
\t\t(pts
\t\t\t(xy 170.18 106.68) (xy 175.26 106.68)
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type solid)
\t\t)
\t\t(uuid "a1b2c3d4-0001-4000-8000-000000000001")
\t)
"""

part2 = new_junctions_and_wires.strip().split('\n')

# Part 3: PWR_FLAG instances with corrected positions
# #FLG01: at (142.24, 97.79) - connects to +3V3 (already correct position, fix coords)
# #FLG02: at (170.18, 101.6) - connects to +5V (move from 170.18,106.68 to 170.18,101.6)
# #FLG03: at (170.18, 106.68) - connects to GND (move from 170.18,111.76 to 170.18,106.68)

flg01_uuid = "164b73df-b337-45c9-b196-9eae92f9f04e"
flg01_pin_uuid = "2222897a-f56b-441e-bfa4-d61d88901eab"
flg02_uuid = "e055cb56-3a08-45ed-92d3-cd9e71bb9893"
flg02_pin_uuid = "bfc63d1c-5c6e-4917-8942-0497badd0c33"
flg03_uuid = "a851fe92-f2d9-412e-b558-75b40b9b3fd5"
flg03_pin_uuid = "bc489c08-9497-42f6-9ea6-788c3fbe906e"

def make_pwrflag_instance(ref, x, y, sym_uuid, pin_uuid):
    """Generate a PWR_FLAG symbol instance."""
    return f"""\t(symbol
\t\t(lib_id "power:PWR_FLAG")
\t\t(at {x} {y} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{sym_uuid}")
\t\t(property "Reference" "{ref}"
\t\t\t(at {x} {y + 1.905} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Value" "PWR_FLAG"
\t\t\t(at {x} {y + 3.81} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Footprint" ""
\t\t\t(at {x} {y} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Datasheet" "~"
\t\t\t(at {x} {y} 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(pin "1"
\t\t\t(uuid "{pin_uuid}")
\t\t)
\t\t(instances
\t\t\t(project "WaterFlowMonitor"
\t\t\t\t(path "/a1b2c3d4-5e6f-7890-abcd-ef1234567890"
\t\t\t\t\t(reference "{ref}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)"""

part3_lines = []
part3_lines.append(make_pwrflag_instance("#FLG01", 142.24, 97.79, flg01_uuid, flg01_pin_uuid))
part3_lines.append(make_pwrflag_instance("#FLG02", 170.18, 101.6, flg02_uuid, flg02_pin_uuid))
part3_lines.append(make_pwrflag_instance("#FLG03", 170.18, 106.68, flg03_uuid, flg03_pin_uuid))

# Part 4: sheet_instances and end of file
part4 = lines[sheet_instances_line:]

# Combine all parts
result = part1 + part2 + [l for block in part3_lines for l in block.split('\n')] + part4

# Fix any remaining floating point issues
result_str = '\n'.join(result)
result_str = result_str.replace('97.78999999999999', '97.79')
result_str = result_str.replace('106.67999999999999', '106.68')
result_str = result_str.replace('115.57000000000001', '115.57')

# Write the fixed file
with open(SCH_PATH, "w") as f:
    f.write(result_str)

# Verify parentheses balance
depth = 0
for ch in result_str:
    if ch == '(':
        depth += 1
    elif ch == ')':
        depth -= 1
    if depth < 0:
        print(f"WARNING: Negative paren depth!")
        break

print(f"Final paren depth: {depth} (should be 0)")
print(f"Total lines: {len(result_str.split(chr(10)))}")
print("File written successfully!")
