#!/usr/bin/env python3
"""Diagnose why KiCad can't load the schematic by comparing with a reference file."""
import re

# Read reference
with open('/Applications/KiCad/KiCad.app/Contents/SharedSupport/template/Arduino_Pro_Mini/Arduino_Pro_Mini.kicad_sch', 'r') as f:
    ref_lines = f.readlines()

# Read ours
with open('/Users/perry/Desktop/WaterFlowMonitor/WaterFlowMonitor.kicad_sch', 'r') as f:
    our_lines = f.readlines()

# Find lib_symbols end in reference
depth = 0
ref_lib_end = 0
for i, line in enumerate(ref_lines):
    if '(lib_symbols' in line:
        depth = 1
        continue
    if depth > 0:
        for ch in line:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
        if depth == 0:
            ref_lib_end = i
            break

print(f"Reference lib_symbols ends at line {ref_lib_end+1}")

# Find first symbol instance in reference (after lib_symbols)
for i in range(ref_lib_end, min(ref_lib_end + 100, len(ref_lines))):
    if ref_lines[i].strip().startswith('(symbol') and '(lib_id' in ref_lines[i+1]:
        # Print the entire symbol block
        d = 0
        for j in range(i, min(i + 80, len(ref_lines))):
            s = ref_lines[j]
            for ch in s:
                if ch == '(':
                    d += 1
                elif ch == ')':
                    d -= 1
            print(f'R {j+1}: {s.rstrip()[:100]}')
            if d == 0 and j > i:
                break
        break

print("\n" + "="*80)

# Find first symbol instance in our file (after lib_symbols)
depth = 0
our_lib_end = 0
for i, line in enumerate(our_lines):
    if '(lib_symbols' in line:
        depth = 1
        continue
    if depth > 0:
        for ch in line:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
        if depth == 0:
            our_lib_end = i
            break

print(f"Our lib_symbols ends at line {our_lib_end+1}")

# Find first symbol instance
for i in range(our_lib_end, min(our_lib_end + 100, len(our_lines))):
    if our_lines[i].strip().startswith('(symbol') and i+1 < len(our_lines) and '(lib_id' in our_lines[i+1]:
        d = 0
        for j in range(i, min(i + 80, len(our_lines))):
            s = our_lines[j]
            for ch in s:
                if ch == '(':
                    d += 1
                elif ch == ')':
                    d -= 1
            print(f'O {j+1}: {s.rstrip()[:100]}')
            if d == 0 and j > i:
                break
        break
