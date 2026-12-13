#!/usr/bin/env python3
"""Generate the raw PiPL resource bytes for the Windows .aex build.

This reproduces, byte for byte, the PiPL payload that macOS Rez emits from
native/ae/CorridorKey2.r (without the Mac resource-fork wrapper), so the Windows
build does not need a Mac. Verified locally against the Rez-generated .rsrc.
"""
import argparse
import struct
from pathlib import Path

NAME = b"CorridorKey 2"
CATEGORY = b"Keying"
ENTRY = b"EffectMain"
MATCH = b"io.corridorkey2.ae.keyer"
VERSION = 0x100601       # CK_AE_VERSION
FLAGS = 0x02000000       # CK_AE_FLAGS
FLAGS2 = 0x00001400      # CK_AE_FLAGS2
PLUG_IN_VERSION = 13     # PF_PLUG_IN_VERSION
PLUG_IN_SUBVERS = 2      # PF_PLUG_IN_SUBVERS


def atom(key, data, declared=None):
    return b"8BIM" + key + struct.pack(">II", 0, len(data) if declared is None else declared) + data


def number(key, value):
    return atom(key, struct.pack(">I", value))


def pstring_atom(key, text):
    data = bytes([len(text)]) + text
    out = atom(key, data)
    return out + b"\0" * (-len(out) % 4)


def build():
    out = struct.pack(">ii", 0, 12)
    out += number(b"kind", 0x65464B54)  # 'eFKT'
    out += pstring_atom(b"name", NAME)
    out += pstring_atom(b"catg", CATEGORY)
    out += pstring_atom(b"ma64", ENTRY)
    out += atom(b"ePVR", struct.pack(">HH", 2, 0))
    out += atom(b"eSVR", struct.pack(">HH", PLUG_IN_VERSION, PLUG_IN_SUBVERS))
    out += number(b"eVER", VERSION)
    out += atom(b"eINF", struct.pack(">H", 0) + b"\0\0", declared=2)
    out += number(b"eGLO", FLAGS)
    out += number(b"eGL2", FLAGS2)
    out += pstring_atom(b"eMNA", MATCH)
    out += number(b"aeFL", 0)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--verify-rsrc", type=Path,
                    help="Mac Rez .rsrc to compare against (resource-fork wrapped)")
    args = ap.parse_args()
    data = build()
    if args.verify_rsrc:
        raw = args.verify_rsrc.read_bytes()
        data_offset, map_offset = struct.unpack(">II", raw[:8])
        length = struct.unpack(">I", raw[data_offset:data_offset + 4])[0]
        expected = raw[data_offset + 4:data_offset + 4 + length]
        if expected != data:
            raise SystemExit(f"PiPL mismatch: generated {len(data)} bytes, Rez payload {len(expected)} bytes")
        print(f"PiPL matches the Rez payload byte for byte ({len(data)} bytes)")
    args.out.write_bytes(data)
    print(f"Wrote {args.out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
