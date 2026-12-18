"""Assemble entry-hook stubs for 1001 Spikes localization DLL."""
import sys
sys.path.insert(0, '_tools/pylibs')
from keystone import Ks, KS_ARCH_X86, KS_MODE_32

PATCH_PLACEHOLDER = 0x11111111
CONT_PLACEHOLDER = 0x22222222

def assemble_entry_stub(prologue, cont_rva, patch_addr_offset=0, cont_offset=0):
    # Assemble with placeholder values; caller patches addresses at runtime.
    asm = f"""
    pushfd
    pushad
    mov eax, dword ptr [esp+0x28]
    push eax
    mov eax, {PATCH_PLACEHOLDER:#x}
    call eax
    add esp, 4
    mov dword ptr [esp+0x28], eax
    popad
    popfd
    """
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    code, _ = ks.asm(asm)
    code = bytes(code)
    # append original prologue bytes and absolute jump back
    tail_asm = f"""
    mov eax, {CONT_PLACEHOLDER:#x}
    jmp eax
    """
    tail, _ = ks.asm(tail_asm)
    full = bytearray(code + bytes(prologue) + bytes(tail))
    # locate placeholder addresses
    patch_off = full.find(PATCH_PLACEHOLDER.to_bytes(4, 'little'))
    cont_off = full.find(CONT_PLACEHOLDER.to_bytes(4, 'little'))
    assert patch_off >= 0 and cont_off >= 0
    return bytes(full), patch_off, cont_off

DRAW_PROLOGUE = bytes.fromhex('55 8B EC 83 E4 F8')
WIDTH_PROLOGUE = bytes.fromhex('55 8B EC 83 EC 64')

draw_stub, draw_patch, draw_cont = assemble_entry_stub(DRAW_PROLOGUE, 0xb6bc6)
width_stub, width_patch, width_cont = assemble_entry_stub(WIDTH_PROLOGUE, 0xb7046)
print('draw len', len(draw_stub), 'patch off', draw_patch, 'cont off', draw_cont)
print('width len', len(width_stub), 'patch off', width_patch, 'cont off', width_cont)
print('draw hex', draw_stub.hex())
print('width hex', width_stub.hex())
