#!/usr/bin/env python3
"""Disassemble a Windows-on-ARM (Thumb-2) driver and list places where a
WM8962 GPIO register (0x200-0x205) and a GPIO function value (DMICCLK 0x13,
DMICDAT 0x14, ...) are loaded close together, as a call like
write(codec, 0x203, 0x8014) would do."""
import sys
import pefile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_IMM

pe = pefile.PE(sys.argv[1])
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
md.skipdata = True
FN = {0x13: "DMICCLK", 0x14: "DMICDAT", 0x15: "MICD", 0x16: "MICSCD"}

for sec in pe.sections:
    if not sec.Characteristics & 0x20000000:  # executable
        continue
    base = pe.OPTIONAL_HEADER.ImageBase + sec.VirtualAddress
    insns = list(md.disasm(sec.get_data(), base))
    imms = []
    for i, ins in enumerate(insns):
        if ins.mnemonic.startswith(("mov", "movw", "movs", "mov.w")):
            for op in ins.operands:
                if op.type == ARM_OP_IMM:
                    imms.append((i, op.imm & 0xFFFFFFFF, ins))
    for a, (ia, va, ins_a) in enumerate(imms):
        if 0x200 <= va <= 0x205:
            for ib, vb, ins_b in imms[max(0, a - 6):a + 7]:
                if abs(ib - ia) <= 8 and vb <= 0xFFFF and (vb & 0x1F) in FN:
                    print(f"0x{ins_a.address:08x} GPIO{va - 0x1FF} <- 0x{vb:04x} ({FN[vb & 0x1F]})"
                          f"   [{ins_a.mnemonic} {ins_a.op_str}] / [{ins_b.mnemonic} {ins_b.op_str}]")
    # also report every immediate load of a GPIO register, for context
    regs = sorted({va for _, va, _ in imms if 0x200 <= va <= 0x205})
    print(f"section {sec.Name.rstrip(b'\\0').decode()}: GPIO registers loaded as immediates: {[hex(r) for r in regs]}")
