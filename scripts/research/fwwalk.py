#!/usr/bin/env python3
"""Walk / locate Marvell SDIO firmware images.

Marvell 8797-class images are a chain of records:
    u32 cmd, u32 addr, u32 len, u32 crc, then len bytes of data.
Usage:
    fwwalk.py walk FILE            describe the record chain of a whole file
    fwwalk.py find FILE [MINLEN]   find embedded chains of at least MINLEN bytes
    fwwalk.py carve FILE OFF LEN OUT
"""
import struct, sys, hashlib

def walk(b, off, cmds):
    o, n, seen = off, 0, {}
    while o + 16 <= len(b):
        cmd, addr, ln, crc = struct.unpack_from('<4I', b, o)
        if cmd not in cmds or ln > 0x100000 or o + 16 + ln > len(b):
            break
        seen[cmd] = seen.get(cmd, 0) + 1
        o += 16 + ln; n += 1
        if cmd in END:
            break
    return o - off, n, seen

END = set()
def main():
    global END
    if sys.argv[1] in ('walk',): END = {4}
    mode, f = sys.argv[1], sys.argv[2]
    b = open(f, 'rb').read()
    if mode == 'walk':
        ln, n, seen = walk(b, 0, set(range(0, 16)))
        print(f'{f}: {len(b)} bytes, chain covers {ln} bytes in {n} records, cmds {seen}')
        cmd, addr, l, crc = struct.unpack_from('<4I', b, 0)
        print(f'first record: cmd={cmd} addr=0x{addr:08x} len={l}')
        # last record
        o = 0
        while o + 16 <= len(b):
            cmd, addr, l, crc = struct.unpack_from('<4I', b, o)
            if o + 16 + l >= ln: print(f'last record @{o}: cmd={cmd} addr=0x{addr:08x} len={l}'); break
            o += 16 + l
    elif mode == 'find':
        minlen = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
        cmds = set(int(x) for x in (sys.argv[4].split(',') if len(sys.argv) > 4 else '1,4,5,6,7'.split(',')))
        o = 0
        while o < len(b) - 16:
            cmd = struct.unpack_from('<I', b, o)[0]
            if cmd in cmds:
                ln, n, seen = walk(b, o, cmds)
                if ln >= minlen:
                    print(f'chain @0x{o:x} ({o}): {ln} bytes, {n} records, cmds {seen}, '
                          f'sha256 {hashlib.sha256(b[o:o+ln]).hexdigest()}')
                    o += ln; continue
            o += 4 if o % 4 == 0 else 1
    elif mode == 'at':
        o = int(sys.argv[3], 0)
        END = {4}
        ln, n, seen = walk(b, o, {1, 4})
        c = b[o:o+ln]
        last = struct.unpack_from('<4I', b, o + ln - 16) if ln >= 16 else None
        print(f'chain @0x{o:x}: {ln} bytes, {n} records, cmds {seen}, last header {last}')
        print(f'sha256 {hashlib.sha256(c).hexdigest()}')
        i = c.find(b'$Id:'); print('version:', c[i:c.find(b'$', i + 1) + 1].decode() if i >= 0 else 'none')
    elif mode == 'carve':
        o, ln, out = int(sys.argv[3], 0), int(sys.argv[4], 0), sys.argv[5]
        open(out, 'wb').write(b[o:o+ln]); print(hashlib.sha256(b[o:o+ln]).hexdigest())

main()
