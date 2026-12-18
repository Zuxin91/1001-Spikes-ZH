#!/usr/bin/env python3
"""Rename TCC's decorated stdcall export to the name the game resolves.

TCC exports `__declspec(dllexport) HRESULT WINAPI DirectInput8Create(...)` as
`_DirectInput8Create@20`.  The game calls GetProcAddress(hMod, "DirectInput8Create"),
so the export name string must be patched after linking.
"""
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "dinput8.dll"
old = b"_DirectInput8Create@20\x00"
new = b"DirectInput8Create\x00"
data = bytearray(open(path, "rb").read())
pos = data.find(old)
if pos < 0:
    print("decorated export not found (already patched?)")
    sys.exit(0)
data[pos:pos + len(old)] = new + b"\x00" * (len(old) - len(new))
open(path, "wb").write(data)
print("patched export name at offset", hex(pos))
