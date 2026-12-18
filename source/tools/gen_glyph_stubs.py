import sys
sys.path.insert(0, '_tools/pylibs')
from keystone import Ks, KS_ARCH_X86, KS_MODE_32

PH = {
    'decode': 0x11111111,
    'next': 0x22222222,
    'tag': 0x33333333,
    'normal': 0x44444444,
}

def assemble(asm):
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    code, _ = ks.asm(asm)
    return bytes(code)

draw_asm = f"""
    test al, 0x80
    jnz high
    movzx ebx, al
    sub ebx, 0x20
    cmp al, 0x5b
    je tag
    push {PH['normal']:#x}
    ret
tag:
    push {PH['tag']:#x}
    ret
high:
    push ecx
    mov eax, {PH['decode']:#x}
    call eax
    add esp, 4
    mov ebx, eax
    mov ecx, dword ptr [{PH['next']:#x}]
    dec ecx
    mov dword ptr [esp+0x20], ecx
    push {PH['normal']:#x}
    ret
"""

width_asm = f"""
    test al, 0x80
    jnz high
    movzx edx, al
    sub edx, 0x20
    mov dword ptr [ebp-0x58], edx
    cmp al, 0x5b
    je tag
    push {PH['normal']:#x}
    ret
tag:
    push {PH['tag']:#x}
    ret
high:
    push ebx
    mov eax, {PH['decode']:#x}
    call eax
    add esp, 4
    mov ecx, dword ptr [ebp-0x54]
    mov edx, eax
    mov dword ptr [ebp-0x58], edx
    mov ebx, dword ptr [{PH['next']:#x}]
    dec ebx
    push {PH['normal']:#x}
    ret
"""

for name, asm, tag, normal in [('draw_glyph', draw_asm, 0x4b6c4c, 0x4b6c93),
                               ('width_glyph', width_asm, 0x4b7086, 0x4b70c5)]:
    code = assemble(asm)
    print(name, len(code), code.hex())
    for k, v in PH.items():
        if k == 'tag':
            print('  tag placeholder offsets', [i for i in range(len(code)-3) if code[i:i+4] == v.to_bytes(4, 'little')])
        elif k == 'normal':
            print('  normal placeholder offsets', [i for i in range(len(code)-3) if code[i:i+4] == v.to_bytes(4, 'little')])
        else:
            print('  ', k, [i for i in range(len(code)-3) if code[i:i+4] == v.to_bytes(4, 'little')])
