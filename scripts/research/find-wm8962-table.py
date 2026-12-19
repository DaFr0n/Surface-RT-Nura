#!/usr/bin/env python3
"""Look for WM8962 register/value pairs in a Windows driver binary.

Prints candidate (register, value) pairs for the WM8962 GPIO registers
(0x200-0x205) whose function field is DMICCLK (0x13) or DMICDAT (0x14),
plus any run of pairs that look like a WM8962 init table.
"""
import struct
import sys

data = open(sys.argv[1], "rb").read()
GPIO_REGS = range(0x200, 0x206)
FN = {0x13: "DMICCLK", 0x14: "DMICDAT", 0x15: "MICD", 0x16: "MICSCD", 0x03: "IRQ"}

def pairs(fmt, step):
    size = struct.calcsize(fmt)
    for off in range(0, len(data) - size, step):
        yield off, struct.unpack_from(fmt, data, off)

print("== GPIO pairs (u16 reg, u16 val) and (u32 reg, u32 val) ==")
for fmt, step in (("<HH", 2), ("<II", 4)):
    for off, (reg, val) in pairs(fmt, step):
        if reg in GPIO_REGS and (val & 0x1F) in FN and val <= 0xFFFF:
            ctx = data[max(0, off - 24):off + 32].hex(" ")
            print(f"{fmt} @0x{off:06x} GPIO{reg - 0x1FF}=0x{val:04x} ({FN[val & 0x1F]})  ctx: {ctx}")

print("== runs of plausible WM8962 (reg<0x400, val<=0xffff) u16/u32 pairs ==")
for fmt, step in (("<HH", 4), ("<II", 8)):
    size = struct.calcsize(fmt)
    for start in range(0, step):
        run = []
        off = start
        while off + size <= len(data):
            reg, val = struct.unpack_from(fmt, data, off)
            ok = 0 < reg < 0x400 and val <= 0xFFFF and not (reg == val)
            if ok:
                run.append((off, reg, val))
            else:
                if len(run) >= 8 and len({r for _, r, _ in run}) >= 6 and any(r in (0x19, 0x1A, 0x1F, 0x22, 0x25, 0x26, 0x30) or 0x200 <= r <= 0x205 for _, r, _ in run):
                    print(f"-- {fmt} run at 0x{run[0][0]:06x}, {len(run)} pairs")
                    for o, r, v in run[:60]:
                        print(f"   0x{o:06x}: R{r} (0x{r:03x}) = 0x{v:04x}")
                run = []
            off += step
