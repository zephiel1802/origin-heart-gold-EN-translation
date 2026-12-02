#!/usr/bin/env python3
import sys, os, struct, subprocess
sys.path.insert(0, 'work/tools')
sys.path.insert(0, 'work/tools/docs')
import msgtool as m
import ndspy.rom, ndspy.narc, romdata as R, capstone

CLEAN_BAK_ROM = "/Users/zephiel/Downloads/Pokemons/Origin_HeartGold_v4.0.3_VI_test.nds.bak"
TARGET_ROM = "/Users/zephiel/Downloads/Pokemons/Origin_HeartGold_v4.0.3_VI_test.nds"

print(f"Loading {CLEAN_BAK_ROM}...")
rom = ndspy.rom.NintendoDSRom.fromFile(CLEAN_BAK_ROM)
cm = m.Charmap.load(["work/tools/charmap_en.tsv"])
cs_thumb = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)

TARGET_SIZES = {
    "arm9": 1128644,
    "overlay1": 152992,
    "overlay14": 337216,
    "a012": 1488692,
    "a027": 8767050,
    "a032": 274920,
}

def encode_thumb_bl(src_pc, dest_pc):
    offset = dest_pc - (src_pc + 4)
    val = (offset >> 1) & 0x7FFFFF
    if offset < 0:
        val = ((offset + (1 << 23)) >> 1) & 0x7FFFFF
    hi = 0xF000 | ((val >> 11) & 0x7FF)
    lo = 0xF800 | (val & 0x7FF)
    return struct.pack('<HH', hi, lo)

special = {
    '<': [0x1B7, 0xFFFF],
    '>': [0x1B8, 0xFFFF],
    '1/2': [0x122, 0x1B1, 0x123, 0xFFFF],
    '2/2': [0x123, 0x1B1, 0x123, 0xFFFF],
}

def to_b(text):
    if text in special:
        enc = special[text]
    else:
        enc = m.encode_text(text, cm)
    return b''.join(x.to_bytes(2, 'little') for x in enc)

def assemble_thumb(asm_code):
    cmd = ['/usr/bin/clang', '--target=arm-none-eabi', '-mcpu=arm946e-s', '-mthumb', '-c', '-o', '/tmp/asm_temp.o', '-x', 'assembler', '-']
    res = subprocess.run(cmd, input=asm_code.encode(), capture_output=True)
    if res.returncode != 0:
        raise ValueError(f"Assembly failed: {res.stderr.decode()}")
    with open('/tmp/asm_temp.o', 'rb') as f:
        b = f.read()
    e_shoff, e_flags, e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<IIHHHHHH', b, 0x20)
    str_hdr_off = e_shoff + e_shstrndx * e_shentsize
    str_sh_offset, str_sh_size = struct.unpack_from('<II', b, str_hdr_off + 0x10)
    shstrtab = b[str_sh_offset : str_sh_offset + str_sh_size]
    for i in range(e_shnum):
        sh_off = e_shoff + i * e_shentsize
        sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from('<IIIIII', b, sh_off)
        name = shstrtab[sh_name : shstrtab.find(b'\x00', sh_name)].decode()
        if name == '.text':
            return b[sh_offset : sh_offset + sh_size]

def get_elf_symbol_offset(elf_path, sym_name):
    with open(elf_path, 'rb') as f:
        elf_bytes = f.read()
    e_shoff, e_flags, e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<IIHHHHHH', elf_bytes, 0x20)
    for i in range(e_shnum):
        sh_off = e_shoff + i * e_shentsize
        sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link = struct.unpack_from('<IIIIIII', elf_bytes, sh_off)
        if sh_type == 2:  # SHT_SYMTAB
            str_h = e_shoff + sh_link * e_shentsize
            str_off, str_sz = struct.unpack_from('<II', elf_bytes, str_h + 0x10)
            strtab = elf_bytes[str_off : str_off + str_sz]
            for s in range(sh_size // 16):
                st_name, st_value = struct.unpack_from('<II', elf_bytes, sh_offset + s * 16)
                name = strtab[st_name : strtab.find(b'\x00', st_name)].decode()
                if name == sym_name:
                    return st_value
    return None
    raise ValueError('.text section not found')


class ScriptBuilder:
    def __init__(self, base_pc=0):
        self.buf = bytearray()
        self.base_pc = base_pc
        self.labels = {}
        self.fixups = []

    def tell(self):
        return self.base_pc + len(self.buf)

    def label(self, name):
        self.labels[name] = self.tell()

    def emit_op(self, op, *args):
        self.buf += struct.pack("<H", op)
        sizes = R.cmds()[op][1]
        for s, a in zip(sizes, args):
            if s == 1:
                self.buf += struct.pack("<B", a)
            elif s == 2:
                self.buf += struct.pack("<H", a)
            elif s == 4:
                self.buf += struct.pack("<i", a)

    def emit_goto(self, target_label):
        pos = len(self.buf)
        self.buf += struct.pack("<H", 22)
        self.fixups.append((pos + 2, target_label, 6))
        self.buf += struct.pack("<i", 0)

    def emit_goto_if(self, cond, target_label):
        pos = len(self.buf)
        self.buf += struct.pack("<HB", 28, cond)
        self.fixups.append((pos + 3, target_label, 7))
        self.buf += struct.pack("<i", 0)

    def build(self):
        out = bytearray(self.buf)
        for pos, label_name, inst_len in self.fixups:
            target_pc = self.labels[label_name]
            inst_end = (self.base_pc + pos - (inst_len - 4)) + inst_len
            rel_off = target_pc - inst_end
            struct.pack_into("<i", out, pos, rel_off)
        return bytes(out)


# =========================================================================
# 1. ARM9 Section 0 Zero Caves & Hotkeys
# =========================================================================
print("\n--- 1. Writing Hotkeys Hook & Help Strings into ARM9 Section 0 ---")
arm9 = bytearray(rom.arm9)

def write_ram(ram_addr, data):
    off = ram_addr - rom.arm9RamAddress
    arm9[off : off + len(data)] = data

# 1a. Overworld Hotkeys (Split across 0x02101794 and 0x02101848)
def build_split_overworld():
    part1_base = 0x02101794
    part2_base = 0x02101848

    p1 = bytearray()
    def emit16_1(inst): p1.extend(struct.pack('<H', inst))
    def emit_bl_1(dest): p1.extend(encode_thumb_bl(part1_base + len(p1), dest))

    # Part 1: push & L+SELECT check
    emit16_1(0xB510)  # push {r4, lr}
    emit16_1(0x88A9)  # ldrh r1, [r5, #4] (heldKeys)
    emit16_1(0x2202)  # movs r2, #2
    emit16_1(0x0212)  # lsls r2, r2, #8 (0x0200 = L)
    emit16_1(0x4211)  # tst r1, r2
    pos_beq_p2_1 = len(p1)
    emit16_1(0x0000)

    emit16_1(0x88E9)  # ldrh r1, [r5, #6] (newKeys)
    emit16_1(0x2204)  # movs r2, #4 (SELECT)
    emit16_1(0x4211)  # tst r1, r2
    pos_beq_p2_2 = len(p1)
    emit16_1(0x0000)

    # L + SELECT: Toggle flag 2500
    emit16_1(0x68E0)  # ldr r0, [r4, #0xc] (saveData)
    emit_bl_1(0x0204F858)  # SaveData_GetVarsFlags
    emit16_1(0x0003)  # movs r3, r0 (vars_flags)
    emit16_1(0x219C)  # movs r1, #0x9c
    emit16_1(0x0109)  # lsls r1, r1, #4
    emit16_1(0x3104)  # adds r1, #4 (2500)
    emit_bl_1(0x0204F864)  # CheckFlag(vars_flags, 2500)
    emit16_1(0x2800)  # cmp r0, #0
    pos_bne_clr = len(p1)
    emit16_1(0x0000)

    # Flag == 0 -> SetFlag
    emit16_1(0x0018)  # movs r0, r3
    emit16_1(0x219C)  # movs r1, #0x9c
    emit16_1(0x0109)  # lsls r1, r1, #4
    emit16_1(0x3104)  # adds r1, #4 (2500)
    emit_bl_1(0x0204F890)  # SetFlag
    pos_b_fan = len(p1)
    emit16_1(0x0000)

    # do_clear
    pos_clr = len(p1)
    struct.pack_into('<H', p1, pos_bne_clr, 0xD100 | (((pos_clr - (pos_bne_clr + 4)) >> 1) & 0xFF))
    emit16_1(0x0018)  # movs r0, r3
    emit16_1(0x219C)  # movs r1, #0x9c
    emit16_1(0x0109)  # lsls r1, r1, #4
    emit16_1(0x3104)  # adds r1, #4 (2500)
    emit_bl_1(0x0204F8B8)  # ClearFlag

    # play_fanfare
    pos_fan = len(p1)
    struct.pack_into('<H', p1, pos_b_fan, 0xE000 | (((pos_fan - (pos_b_fan + 4)) >> 1) & 0x7FF))
    emit16_1(0x2093)  # movs r0, #0x93
    emit16_1(0x00C0)  # lsls r0, r0, #3
    emit16_1(0x3007)  # adds r0, #7 (1183)
    emit_bl_1(0x02006A74)  # PlayFanfare
    pos_b_exit_toggle = len(p1)
    emit16_1(0x0000)  # jump to exit in part 2

    # Not L+SELECT -> Jump to Part 2
    pos_p2_jump = len(p1)
    struct.pack_into('<H', p1, pos_beq_p2_1, 0xD000 | (((pos_p2_jump - (pos_beq_p2_1 + 4)) >> 1) & 0xFF))
    struct.pack_into('<H', p1, pos_beq_p2_2, 0xD000 | (((pos_p2_jump - (pos_beq_p2_2 + 4)) >> 1) & 0xFF))
    rel_p2 = ((part2_base - (part1_base + len(p1) + 4)) >> 1) & 0x7FF
    emit16_1(0xE000 | rel_p2)

    while len(p1) % 4 != 0:
        emit16_1(0x46C0)

    # ---------------- Part 2 ----------------
    p2 = bytearray()
    def emit16_2(inst): p2.extend(struct.pack('<H', inst))
    def emit_bl_2(dest): p2.extend(encode_thumb_bl(part2_base + len(p2), dest))

    # Check R
    emit16_2(0x88E8)  # ldrh r0, [r5, #6] (newKeys)
    emit16_2(0x2101)  # movs r1, #1
    emit16_2(0x0209)  # lsls r1, r1, #8 (0x0100 = R)
    emit16_2(0x4208)  # tst r0, r1
    pos_beq_check_l = len(p2)
    emit16_2(0x0000)

    # R pressed: Heal All
    emit16_2(0x68E0)  # ldr r0, [r4, #0xc] (saveData)
    emit_bl_2(0x0207365C)  # SaveArray_Party_Get
    emit_bl_2(0x0209039C)  # Party_HealAll
    emit16_2(0x2093)  # movs r0, #0x93
    emit16_2(0x00C0)  # lsls r0, r0, #3
    emit16_2(0x3007)  # adds r0, #7 (1183)
    emit_bl_2(0x02006A74)  # PlayFanfare
    pos_b_exit_heal = len(p2)
    emit16_2(0x0000)

    # Check L
    pos_check_l = len(p2)
    struct.pack_into('<H', p2, pos_beq_check_l, 0xD000 | (((pos_check_l - (pos_beq_check_l + 4)) >> 1) & 0xFF))
    emit16_2(0x2102)  # movs r1, #2
    emit16_2(0x0209)  # lsls r1, r1, #8 (0x0200 = L)
    emit16_2(0x4208)  # tst r0, r1
    pos_beq_no_btn = len(p2)
    emit16_2(0x0000)

    # L pressed: Open PC
    emit16_2(0x1C20)  # adds r0, r4, #0 (fieldSystem)
    emit16_2(0x21FD)  # movs r1, #0xFD
    emit16_2(0x00C9)  # lsls r1, r1, #3 (2024)
    emit16_2(0x3103)  # adds r1, #3 (2027)
    emit16_2(0x2200)  # movs r2, #0
    emit_bl_2(0x0203F57C)  # StartMapSceneScript
    emit16_2(0x2001)  # movs r0, #1
    pos_b_exit_pc = len(p2)
    emit16_2(0x0000)

    # no_btn / exit_0
    pos_exit_0 = len(p2)
    struct.pack_into('<H', p2, pos_b_exit_heal, 0xE000 | (((pos_exit_0 - (pos_b_exit_heal + 4)) >> 1) & 0x7FF))
    struct.pack_into('<H', p2, pos_beq_no_btn, 0xD000 | (((pos_exit_0 - (pos_beq_no_btn + 4)) >> 1) & 0xFF))
    emit16_2(0x2000)  # movs r0, #0

    # Common exit
    pos_exit_all = len(p2)
    struct.pack_into('<H', p2, pos_b_exit_pc, 0xE000 | (((pos_exit_all - (pos_b_exit_pc + 4)) >> 1) & 0x7FF))
    emit16_2(0xBC10)  # pop {r4}
    emit16_2(0xBC02)  # pop {r1}
    emit16_2(0xBDF8)  # pop {r3, r4, r5, r6, r7, pc}

    while len(p2) % 4 != 0:
        emit16_2(0x46C0)

    target_in_p2 = part2_base + pos_exit_0
    rel_toggle = ((target_in_p2 - (part1_base + pos_b_exit_toggle + 4)) >> 1) & 0x7FF
    struct.pack_into('<H', p1, pos_b_exit_toggle, 0xE000 | rel_toggle)

    return bytes(p1), bytes(p2)

p1_ov, p2_ov = build_split_overworld()
assert len(p1_ov) <= 112, f"Overworld part 1 overflow: {len(p1_ov)} > 112"
assert len(p2_ov) <= 112, f"Overworld part 2 overflow: {len(p2_ov)} > 112"
write_ram(0x02101794, p1_ov)
write_ram(0x02101848, p2_ov)
print(f"  Wrote overworld hotkeys hook Part 1 ({len(p1_ov)}B at 0x02101794) & Part 2 ({len(p2_ov)}B at 0x02101848).")

# 1b. Battle Auto-Touch Hook (Press R in battle -> Throw Poké Ball)
asm_auto_touch = '''
.thumb
.globl hook_auto_touch
hook_auto_touch:
    push {r4, r5, r6, r7}

    ldr r7, .Lvar_base
    ldrb r4, [r7, #0]
    ldrb r5, [r7, #1]
    ldrb r6, [r7, #2]

    @ Step 1: Simulate touch if touch_active > 0
    cmp r6, #0
    beq .Lcheck_timer
    subs r6, r6, #1
    strb r6, [r7, #2]
    ldr r0, .Ltouch_reg
    ldrh r1, [r7, #4]
    ldrh r2, [r7, #6]
    strh r1, [r0, #0]
    strh r2, [r0, #2]
    movs r1, #1
    strh r1, [r0, #4]
    strh r1, [r0, #6]

.Lcheck_timer:
    cmp r4, #0
    beq .Lstate_idle

    adds r5, r5, #1
    strb r5, [r7, #1]
    cmp r5, #120
    bls .Lhandle_active_state
    movs r0, #0
    strb r0, [r7, #0]
    strb r0, [r7, #1]
    strb r0, [r7, #2]
    b .Lexit

.Lhandle_active_state:
    cmp r4, #1
    beq .Lstate_wait_bag
    cmp r4, #2
    beq .Lstate_wait_ball_list
    cmp r4, #3
    beq .Lstate_wait_confirm
    b .Lexit

.Lstate_idle:
    ldr r0, .Lp_battle_sub
    ldr r0, [r0]
    cmp r0, #0
    beq .Lexit

    ldr r1, .Lp_bman
    ldr r1, [r1]
    cmp r1, #0
    beq .Lexit
    movs r2, #0xD8
    lsls r2, r2, #1
    adds r2, #1
    ldrb r2, [r1, r2]
    cmp r2, #1
    bne .Lexit

    ldr r2, .Lkeys_held
    ldr r3, [r2, #4]        @ keysPressed at keys_held + 4
    movs r1, #1
    lsls r1, r1, #8         @ 0x0100 = R
    tst r3, r1
    beq .Lexit

    @ Clear R from keysPressed and keysHeld
    bics r3, r1
    str r3, [r2, #4]
    ldr r1, [r2, #0]
    movs r3, #1
    lsls r3, r3, #8
    bics r1, r3
    str r1, [r2, #0]

    ldr r1, [r0, #0x10]     @ saveData
    cmp r1, #0
    beq .Linit_pick_ball
    movs r2, #0x86
    lsls r2, r2, #1         @ 0x10C
    ldr r1, [r1, r2]         @ cursor
    cmp r1, #0
    beq .Linit_pick_ball
    ldrh r1, [r1, #0x1E]    @ lastUsedItem
    cmp r1, #0
    beq .Linit_pick_ball

    movs r1, #0
    strb r1, [r7, #3]
    b .Ltrigger_bag

.Linit_pick_ball:
    movs r1, #1
    strb r1, [r7, #3]

.Ltrigger_bag:
    movs r0, #1
    movs r1, #40
    movs r2, #168
    b .Lset_touch

.Lstate_wait_bag:
    cmp r5, #12
    blo .Lexit
    ldr r0, .Lbag_flag
    ldr r0, [r0]
    cmp r0, #1
    bne .Lexit

    ldrb r1, [r7, #3]
    cmp r1, #0
    bne .Ltouch_pokeball_cat

    @ Last Used Item -> transition to confirmation (state 3)
    movs r0, #3
    movs r1, #128
    movs r2, #172
    b .Lset_touch

.Ltouch_pokeball_cat:
    movs r0, #2
    movs r1, #191
    movs r2, #52
    b .Lset_touch

.Lstate_wait_ball_list:
    cmp r5, #15
    blo .Lexit

    movs r0, #3
    movs r1, #60
    movs r2, #44
    b .Lset_touch

.Lstate_wait_confirm:
    cmp r5, #15
    blo .Lexit

    @ Touch DÙNG button (Center: X=100, Y=164)
    movs r0, #0
    movs r1, #100
    movs r2, #164

.Lset_touch:
    strb r0, [r7, #0]
    movs r0, #0
    strb r0, [r7, #1]
    movs r0, #2
    strb r0, [r7, #2]
    strh r1, [r7, #4]
    strh r2, [r7, #6]

.Lexit:
    pop {r4, r5, r6, r7}
    pop {r4, pc}

.align 2
.Lvar_base:     .word 0x02107AE0
.Ltouch_reg:    .word 0x021D00F4
.Lp_battle_sub: .word 0x02255BAC
.Lp_bman:       .word 0x02255B94
.Lkeys_held:    .word 0x021D00CC
.Lbag_flag:     .word 0x02255B9C
'''

bin_auto_touch = assemble_thumb(asm_auto_touch)
assert len(bin_auto_touch) <= 288, f"Auto-touch code overflow: {len(bin_auto_touch)} > 288"
bin_auto_touch_padded = bin_auto_touch.ljust(300, b'\x00')
write_ram(0x021079C0, bin_auto_touch_padded)
print(f"  Wrote Battle Auto-Touch hook ({len(bin_auto_touch)}B code + padded to 300B) at 0x021079C0.")

# Patch ARM9 ReadKeypadAndTouchpad exit at 0x0201ADEC: replace pop {r4, pc}; nop with bl 0x021079C0
write_ram(0x0201ADEC, encode_thumb_bl(0x0201ADEC, 0x021079C0))
print("  Hooked ReadKeypadAndTouchpad at 0x0201ADEC with bl 0x021079C0.")

# 1b. Page 1 Text Speed (file offset 0x1115E4, 66 bytes)
l0 = m.encode_text('TỐC ĐỘ CHỮ', cm)
l1 = m.encode_text('THƯỜNG', cm)
l2 = m.encode_text('NHANH', cm)
def pad11(l): return l + [0] * (11 - len(l))
p1_bytes = struct.pack('<11H11H11H', *pad11(l0), *pad11(l1), *pad11(l2))
arm9[0x1115E4 : 0x1115E4 + 66] = p1_bytes
print("  Patched Page 1 Text Speed labels at 0x1115E4 in ARM9.")

# 1c. Section 0 Zero Caves: 11 Vietnamese Help Strings (UTF-16 with diacritics)
help_caves = {
    0x02101A8C: (72,  "help_items_def_1", "MẶC ĐỊNH: Luật dùng đồ bản gốc."),
    0x02101BF4: (72,  "help_items_all_1", "TẤT CẢ: Dùng mọi đồ trong trận."),
    0x02101D5C: (72,  "help_items_2",     "Chỉ túi đồ trận. Đồ đeo giữ nguyên."),
    0x02101EC4: (72,  "help_share_1",     "TẮT sẽ chặn EXP và EV cho dự bị."),
    0x021025CC: (72,  "help_share_2",     "Giới hạn cấp vẫn được áp dụng."),
    0x02101B18: (112, "help_cap_1",      "Giới hạn cấp theo Gym. Không giảm."),
    0x02101C84: (108, "help_cap_2",      "Kẹo hiếm và Nhà trẻ không đổi."),
    0x021020DC: (76,  "help_apply",       "Áp dụng thay đổi. Lưu game để giữ."),
    0x02102244: (76,  "help_cancel",      "Hủy bỏ sẽ không lưu thay đổi."),
    0x0210243C: (112, "help_changed",     "Cài đặt đã đổi. Thoát và mở lại."),
    0x02102514: (76,  "help_none",        "Chưa áp dụng thay đổi nào."),
}

cave_addrs = {}
for addr, (cap, key, text) in help_caves.items():
    b = to_b(text)
    assert len(b) <= cap, f"Cave {hex(addr)} overflow: {len(b)} > {cap}"
    cave_addrs[key] = addr
    write_ram(addr, b)
print(f"  Wrote {len(help_caves)} Vietnamese help strings (UTF-16) into Section 0 caves.")

# =========================================================================
# 2. Section 3 (RAM 0x023DC000, File Offset 0x1116C0 in rom.arm9)
# =========================================================================
print("\n--- 2. Translating Settings Page 2 (Section 3 UTF-16 with Diacritics) ---")
SEC3_RAM = 0x023DC000
SEC3_FILE_OFF = 0x1116C0

def write_sec3(ram_addr, data):
    off = SEC3_FILE_OFF + (ram_addr - SEC3_RAM)
    arm9[off : off + len(data)] = data

# 2a. Assemble UTF-16 set_string at 0x023DD604
asm_set_string = """
.thumb
.globl set_string
set_string:
    push {r4, r5, lr}
    movs r4, r0
    movs r5, r1
    movs r2, #0
    ldr r3, .Lterm
.Lloop:
    lsls r1, r2, #1
    ldrh r1, [r5, r1]
    adds r2, r2, #1
    cmp r1, r3
    bne .Lloop
    movs r0, r4
    movs r1, r5
    ldr r3, .Lstring_func
    blx r3
    pop {r4, r5, pc}
.align 2
.Lterm:
    .word 0x0000FFFF
.Lstring_func:
    .word 0x02026eb9
"""
bin_set_string = assemble_thumb(asm_set_string)
# Pad to original set_string space (188 bytes: 0x023DD604..0x023DD6C0)
while len(bin_set_string) < 188:
    bin_set_string += b'\xc0\x46'
assert len(bin_set_string) == 188
write_sec3(0x023DD604, bin_set_string)
print(f"  Wrote UTF-16 set_string (40 bytes + 148 NOPs) at 0x023DD604.")

# 2b. 14 Menu labels in UTF-16 with Diacritics packed at 0x023DDC00
menu_labels = [
    ("difficulty", "ĐỘ KHÓ"),
    ("items",      "VẬT PHẨM ĐẤU"),
    ("share",      "CHIA EXP"),
    ("cap",        "GIỚI HẠN LV"),
    ("default",    "MẶC ĐỊNH"),
    ("all",        "TẤT CẢ"),
    ("on",         "BẬT"),
    ("off",        "TẮT"),
    ("left",       "<"),
    ("l",          "L"),
    ("p1_2",       "1/2"),
    ("p2_2",       "2/2"),
    ("r",          "R"),
    ("right",      ">"),
]

base_lbl = 0x023DDC00
cur_lbl = base_lbl
lbl_addrs = {}
lbl_buf = bytearray()
for key, text in menu_labels:
    b = to_b(text)
    lbl_addrs[key] = cur_lbl
    lbl_buf.extend(b)
    cur_lbl += len(b)

max_len = 0x023DDDB4 - 0x023DDC00  # 436 bytes
assert len(lbl_buf) <= max_len, f"String table too big: {len(lbl_buf)} > {max_len}"
lbl_buf.extend(b'\x00' * (max_len - len(lbl_buf)))
write_sec3(base_lbl, bytes(lbl_buf))
print(f"  Packed 14 UTF-16 menu labels ({len(lbl_buf)} bytes) at 0x023DDC00.")

# 2c. Update all 27 pointers in Section 3
ptr_map = {
    0x023DCCD4: lbl_addrs["difficulty"],
    0x023DDDB4: lbl_addrs["items"],
    0x023DDDB8: lbl_addrs["share"],
    0x023DDDBC: lbl_addrs["cap"],
    0x023DDDC0: lbl_addrs["default"],
    0x023DDDC4: lbl_addrs["all"],
    0x023DDDC8: lbl_addrs["on"],
    0x023DDDCC: lbl_addrs["off"],
    0x023DDDD0: lbl_addrs["off"],
    0x023DDDD4: lbl_addrs["on"],
    0x023DCEAC: lbl_addrs["left"],
    0x023DCEB8: lbl_addrs["l"],
    0x023DCEBC: lbl_addrs["p1_2"],
    0x023DCEC0: lbl_addrs["p2_2"],
    0x023DCEC4: lbl_addrs["r"],
    0x023DCEC8: lbl_addrs["right"],
    0x023DD000: cave_addrs["help_items_def_1"],
    0x023DD004: cave_addrs["help_items_all_1"],
    0x023DD008: cave_addrs["help_apply"],
    0x023DD00C: cave_addrs["help_items_2"],
    0x023DD010: cave_addrs["help_cancel"],
    0x023DD014: cave_addrs["help_share_2"],
    0x023DD018: cave_addrs["help_share_1"],
    0x023DD01C: cave_addrs["help_cap_1"],
    0x023DD020: cave_addrs["help_cap_2"],
    0x023DD024: cave_addrs["help_none"],
    0x023DD028: cave_addrs["help_changed"],
}

for addr, val in ptr_map.items():
    write_sec3(addr, struct.pack('<I', val))
print(f"  Updated all {len(ptr_map)} string pointers in Section 3.")

# Save modified ARM9
rom.arm9 = bytes(arm9)
assert len(rom.arm9) == TARGET_SIZES["arm9"]
print(f"  ARM9 size verified: {len(rom.arm9)} bytes.")


# =========================================================================
# 3. Overlay 1 Patch
# =========================================================================
print("\n--- 3. Patching Overlay 1 (FieldInput Process Overworld) ---")
ov1_bytes = bytearray(rom.files[1])
hook_call_pc = 0x021E5E76
hook_call_off = hook_call_pc - 0x021E4980
ov1_bytes[hook_call_off : hook_call_off + 4] = encode_thumb_bl(hook_call_pc, 0x02101794)
rom.files[1] = bytes(ov1_bytes)
assert len(rom.files[1]) == TARGET_SIZES["overlay1"]
print(f"  Patched Overlay 1 at 0x{hook_call_pc:08X} with bl 0x02101794.")


# =========================================================================
# 4. Bank 38 Messages: PokéCenter Standard Text Bank
# =========================================================================
print("\n--- 4. Appending Giovanni Dialogues to Message Bank 38 ---")
msgs_narc_data = rom.getFileByName("a/0/2/7")
msgs_narc = ndspy.narc.NARC(msgs_narc_data)
raw_38 = msgs_narc.files[38]
seed_38, strings_38, trailer_38 = m.decrypt_bank(raw_38)
new_strings_bank38 = [
    "Giovanni: Ta đang quan sát nơi này.{NEWLINE}Ngươi cần ta cung cấp thứ gì?",           # 116
    "Hồi phục toàn bộ",                                                                   # 117
    "Mở Hộp PC",                                                                          # 118
    "Nhận Vật phẩm",                                                                      # 119
    "Pokémon Huyền thoại",                                                                # 120
    "Ẩn NPC Giovanni (Tắt)",                                                              # 121
    "Thoát",                                                                              # 122
    "Ngươi muốn nhận loại vật phẩm nào?",                                                 # 123
    "Tất cả Poké Ball (x900)",                                                            # 124
    "Vật phẩm cơ bản (x900)",                                                             # 125
    "Tất cả TMs (x99)",                                                                   # 126
    "Vật phẩm chiến đấu VGC (x900)",                                                      # 127
    "Quay lại",                                                                           # 128
    "Toàn bộ đội hình đã được hồi phục hoàn toàn!",                                       # 129
    "Đã nhận toàn bộ Poké Ball (x900)!{NEWLINE}Hãy kiểm tra Túi Poké Ball.",              # 130
    "Đã nhận gói vật phẩm cơ bản (x900){NEWLINE}và $999,999 tiền mặt!",                   # 131
    "Đã nhận toàn bộ 130 TMs (x99)!{NEWLINE}Hãy kiểm tra Túi TM Case.",                  # 132
    "Đã nhận gói vật phẩm chiến đấu VGC (x900){NEWLINE}và các loại Berry phòng thủ!",     # 133
    "Ngươi muốn nhận Pokémon nào?",                                                       # 134
    "Mew (Lv. 50)",                                                                       # 135
    "Rayquaza (Lv. 70)",                                                                  # 136
    "Arceus (Lv. 80)",                                                                    # 137
    "Quay lại",                                                                           # 138
    "Đã nhận Pokémon thành công!",                                                        # 139
    "Đội hình của ngươi đã đầy!",                                                         # 140
    "Giovanni: Ta sẽ tạm thời ẩn đi.{NEWLINE}Nhấn L + SELECT bất kỳ lúc nào để gọi ta lại!", # 141
    "Đừng làm mất thời gian của ta.",                                                     # 142
]
for s in new_strings_bank38:
    strings_38.append(m.encode_text(s, cm))
msgs_narc.files[38] = m.encrypt_bank(seed_38, strings_38, trailer_38)
built_a027 = msgs_narc.save()
assert len(built_a027) <= TARGET_SIZES["a027"]
built_a027 += b"\xFF" * (TARGET_SIZES["a027"] - len(built_a027))
assert len(built_a027) == TARGET_SIZES["a027"]
rom.setFileByName("a/0/2/7", built_a027)
print(f"  Appended Bank 38 strings and padded a/0/2/7 to exactly {len(built_a027)} bytes.")


# =========================================================================
# 5. Script Bank 3 (Std Scripts 2027 & 2028)
# =========================================================================
print("\n--- 5. Assembling Std Scripts 2027 & 2028 in File 3 ---")
scripts_narc_data = rom.getFileByName("a/0/1/2")
scripts_narc = ndspy.narc.NARC(scripts_narc_data)
s3 = bytearray(scripts_narc.files[3])

# (a) Standard Script 2027: Overworld PC Launch
s3_pc_start = len(s3)
sb_pc = ScriptBuilder(base_pc=s3_pc_start)
sb_pc.emit_op(174, 6, 1, 0, 0)
sb_pc.emit_op(175)
sb_pc.emit_op(158, 2)
sb_pc.emit_op(150)
sb_pc.emit_op(174, 6, 1, 1, 0)
sb_pc.emit_op(175)
sb_pc.emit_op(2)
s3 += sb_pc.build()
struct.pack_into("<i", s3, 108, s3_pc_start - (108 + 4))

# (b) Standard Script 2028: Giovanni Debug NPC
s3_gio_start = len(s3)
sb_gio = ScriptBuilder(base_pc=s3_gio_start)
sb_gio.label("start")
sb_gio.emit_op(73, 1500)
sb_gio.emit_op(96)
sb_gio.emit_op(104)
sb_gio.emit_op(45, 116)
sb_gio.emit_op(746)
sb_gio.emit_op(750, 1, 1, 0, 1, 32780)
sb_gio.emit_op(751, 117, 255, 0) # Hồi phục toàn bộ
sb_gio.emit_op(751, 118, 255, 1) # Mở Hộp PC
sb_gio.emit_op(751, 119, 255, 2) # Nhận Vật phẩm (Submenu)
sb_gio.emit_op(751, 120, 255, 3) # Pokémon Huyền thoại (Submenu)
sb_gio.emit_op(751, 121, 255, 4) # Ẩn NPC Giovanni (Tắt)
sb_gio.emit_op(751, 122, 255, 5) # Thoát
sb_gio.emit_op(752)
sb_gio.emit_op(17, 32780, 0)
sb_gio.emit_goto_if(1, "heal")
sb_gio.emit_op(17, 32780, 1)
sb_gio.emit_goto_if(1, "pc")
sb_gio.emit_op(17, 32780, 2)
sb_gio.emit_goto_if(1, "items_menu")
sb_gio.emit_op(17, 32780, 3)
sb_gio.emit_goto_if(1, "pokemon")
sb_gio.emit_op(17, 32780, 4)
sb_gio.emit_goto_if(1, "hide_gio")
sb_gio.emit_goto("exit")

# Heal
sb_gio.label("heal")
sb_gio.emit_op(282)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 129)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# PC
sb_gio.label("pc")
sb_gio.emit_op(53)
sb_gio.emit_op(174, 6, 1, 0, 0)
sb_gio.emit_op(175)
sb_gio.emit_op(158, 2)
sb_gio.emit_op(150)
sb_gio.emit_op(174, 6, 1, 1, 0)
sb_gio.emit_op(175)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# Items Submenu
sb_gio.label("items_menu")
sb_gio.emit_op(45, 123)
sb_gio.emit_op(746)
sb_gio.emit_op(750, 1, 1, 0, 1, 32780)
sb_gio.emit_op(751, 124, 255, 0) # Tất cả Poké Ball (x900)
sb_gio.emit_op(751, 125, 255, 1) # Vật phẩm cơ bản (x900)
sb_gio.emit_op(751, 126, 255, 2) # Tất cả TMs (x99)
sb_gio.emit_op(751, 127, 255, 3) # Vật phẩm chiến đấu VGC (x900)
sb_gio.emit_op(751, 128, 255, 4) # Quay lại
sb_gio.emit_op(752)
sb_gio.emit_op(17, 32780, 0)
sb_gio.emit_goto_if(1, "all_balls")
sb_gio.emit_op(17, 32780, 1)
sb_gio.emit_goto_if(1, "basic_items")
sb_gio.emit_op(17, 32780, 2)
sb_gio.emit_goto_if(1, "all_tms")
sb_gio.emit_op(17, 32780, 3)
sb_gio.emit_goto_if(1, "battle_items")
sb_gio.emit_goto("start")

# All Poké Balls (exactly 24 balls to fit HGSS 24-slot Poké Ball pocket)
sb_gio.label("all_balls")
pokeballs = [
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
    492, 493, 494, 495, 496, 497, 498, 499,
]
for it in pokeballs:
    sb_gio.emit_op(125, it, 900, 32780)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 130)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# Basic items
sb_gio.label("basic_items")
for it in [23, 29, 41, 50, 53, 80, 81, 82, 83, 84, 85, 93, 107, 108, 109, 110]:
    sb_gio.emit_op(125, it, 900, 32780)
sb_gio.emit_op(110, 999999)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 131)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# TMs
sb_gio.label("all_tms")
for tm_id in range(328, 420):
    sb_gio.emit_op(125, tm_id, 99, 32780)
for tm_id in range(537, 575):
    sb_gio.emit_op(125, tm_id, 99, 32780)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 132)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# Battle items
sb_gio.label("battle_items")
vgc_items = [
    270, 272, 273, 220, 297, 287, 275, 230, 234, 281, 593, 584, 110, 590, 324, 576, 252, 634, 295, 296,
    600, 111, 622, 214, 271, 219, 654, 268, 266, 267, 265, 232, 276, 277, 221, 217, 326, 327,
    269, 285, 284, 283, 282, 679, 680, 681, 682,
    158, 157, 154, 210, 203, 204, 201, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 200, 664
]
seen = set()
unique_vgc = [x for x in vgc_items if not (x in seen or seen.add(x))]
for it in unique_vgc:
    sb_gio.emit_op(125, it, 900, 32780)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 133)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# Pokemon submenu
sb_gio.label("pokemon")
sb_gio.emit_op(45, 134)
sb_gio.emit_op(746)
sb_gio.emit_op(750, 1, 1, 0, 1, 32780)
sb_gio.emit_op(751, 135, 255, 0)
sb_gio.emit_op(751, 136, 255, 1)
sb_gio.emit_op(751, 137, 255, 2)
sb_gio.emit_op(751, 138, 255, 3)
sb_gio.emit_op(752)
sb_gio.emit_op(17, 32780, 0)
sb_gio.emit_goto_if(1, "give_mew")
sb_gio.emit_op(17, 32780, 1)
sb_gio.emit_goto_if(1, "give_rayquaza")
sb_gio.emit_op(17, 32780, 2)
sb_gio.emit_goto_if(1, "give_arceus")
sb_gio.emit_goto("start")

sb_gio.label("give_mew")
sb_gio.emit_op(332, 32781)
sb_gio.emit_op(17, 32781, 6)
sb_gio.emit_goto_if(4, "party_full")
sb_gio.emit_op(137, 151, 50, 0, 0, 0, 32780)
sb_gio.emit_goto("mon_given")

sb_gio.label("give_rayquaza")
sb_gio.emit_op(332, 32781)
sb_gio.emit_op(17, 32781, 6)
sb_gio.emit_goto_if(4, "party_full")
sb_gio.emit_op(137, 384, 70, 0, 0, 0, 32780)
sb_gio.emit_goto("mon_given")

sb_gio.label("give_arceus")
sb_gio.emit_op(332, 32781)
sb_gio.emit_op(17, 32781, 6)
sb_gio.emit_goto_if(4, "party_full")
sb_gio.emit_op(137, 493, 80, 0, 0, 0, 32780)
sb_gio.emit_goto("mon_given")

sb_gio.label("mon_given")
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 139)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

sb_gio.label("party_full")
sb_gio.emit_op(45, 140)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

# Hide Giovanni
sb_gio.label("hide_gio")
sb_gio.emit_op(30, 2500)
sb_gio.emit_op(78, 1183)
sb_gio.emit_op(79)
sb_gio.emit_op(45, 141)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

sb_gio.label("exit")
sb_gio.emit_op(45, 142)
sb_gio.emit_op(50)
sb_gio.emit_op(53)
sb_gio.emit_op(747)
sb_gio.emit_op(97)
sb_gio.emit_op(2)

s3 += sb_gio.build()
struct.pack_into("<i", s3, 112, s3_gio_start - (112 + 4))
scripts_narc.files[3] = bytes(s3)
final_a012 = scripts_narc.save()
rom.setFileByName("a/0/1/2", final_a012)
assert len(scripts_narc.files[949]) == 4476
print(f"  Appended scripts and saved a/0/1/2 ({len(final_a012)} bytes). File 949 100% INTACT!")


# =========================================================================
# 6. Map Events: Place Giovanni in ALL 50 PokéCenters (flag = 2500)
# =========================================================================
print("\n--- 6. Placing Giovanni (Sprite 385, flag=2500) in All 50 PokéCenters ---")
events_narc_data = rom.getFileByName("a/0/3/2")
events_narc = ndspy.narc.NARC(events_narc_data)

indoor_ev_ids = [
    66, 78, 153, 160, 163, 178, 212, 222, 232, 264, 271, 315, 350, 363, 383, 389, 420, 428, 435, 453, 460, 463, 466, 480, 486
]
outdoor_spots = [
    (64, 566, 392, "Cherrygrove"), (75, 399, 184, "Ecruteak"), (70, 499, 272, "Violet"),
    (71, 412, 461, "Azalea"), (33, 470, 419, "Route 32"), (73, 354, 369, "Goldenrod"),
    (74, 274, 258, "Olivine"), (72, 184, 368, "Cianwood"), (84, 536, 184, "Mahogany"),
    (86, 676, 177, "Blackthorn"), (55, 914, 200, "Indigo Plateau"), (51, 1299, 295, "Vermilion"),
    (52, 1233, 238, "Celadon"), (56, 1296, 243, "Saffron"), (49, 1311, 132, "Cerulean"),
    (50, 1420, 235, "Lavender"), (15, 1428, 164, "Route 10"), (48, 1050, 107, "Pewter"),
    (53, 1211, 440, "Fuchsia"), (47, 1034, 263, "Viridian"), (54, 1032, 506, "Cinnabar"),
    (8, 1169, 107, "Route 3"), (87, 824, 266, "Mt Silver"), (367, 10, 15, "Frontier Access"),
    (168, 84, 303, "Safari Gate"),
]

def add_npc_to_event(eid, x, z):
    b_ev = bytearray(events_narc.files[eid])
    nbg = struct.unpack_from("<I", b_ev, 0)[0]
    nobj_off = 4 + nbg * 20
    nobj = struct.unpack_from("<I", b_ev, nobj_off)[0]
    objs_start = nobj_off + 4
    objs_end = objs_start + nobj * 32

    # id, sprite=385, type=15, 0, flag=2500, script=2028, 0, 0, 0, 0, 0, 0, x, z, 0, 0
    new_npc_obj = struct.pack("<16H", nobj, 385, 15, 0, 2500, 2028, 0, 0, 0, 0, 0, 0, x, z, 0, 0)
    b_ev_new = (
        b_ev[:nobj_off]
        + struct.pack("<I", nobj + 1)
        + b_ev[objs_start:objs_end]
        + new_npc_obj
        + b_ev[objs_end:]
    )
    events_narc.files[eid] = bytes(b_ev_new)

for eid in indoor_ev_ids:
    add_npc_to_event(eid, 3, 16)
for eid, x, z, name in outdoor_spots:
    add_npc_to_event(eid, x, z)

# Reclaim dummy objects from File 1 (Union Room)
b_ev1 = bytearray(events_narc.files[1])
nbg1 = struct.unpack_from("<I", b_ev1, 0)[0]
nobj1_off = 4 + nbg1 * 20
objs1_end = (nobj1_off + 4) + struct.unpack_from("<I", b_ev1, nobj1_off)[0] * 32
events_narc.files[1] = bytes(b_ev1[:nobj1_off] + struct.pack("<I", 0) + b_ev1[objs1_end:])
saved_e = events_narc.save()
assert len(saved_e) <= TARGET_SIZES["a032"]
saved_e += b"\xFF" * (TARGET_SIZES["a032"] - len(saved_e))
assert len(saved_e) == TARGET_SIZES["a032"]
rom.setFileByName("a/0/3/2", saved_e)
print(f"  Added Giovanni to 50 locations and padded a/0/3/2 to exactly {len(saved_e)} bytes.")


# =========================================================================
# 7. Save and Verify Everything
# =========================================================================
print(f"\n--- 7. Saving patched ROM to {TARGET_ROM} ---")
rom.saveToFile(TARGET_ROM)

# Verification
v_new = ndspy.rom.NintendoDSRom.fromFile(TARGET_ROM)

# 1. Verify File 949
v_s_narc_check = ndspy.narc.NARC(v_new.getFileByName("a/0/1/2"))
assert len(v_s_narc_check.files[949]) == 4476
print("Verification SUCCESS: File 949 is 100% INTACT (4476 bytes)!")

# 2. Verify all 50 events have Giovanni
v_ev_all = ndspy.narc.NARC(v_new.getFileByName("a/0/3/2"))
checked_count = 0
for eid in indoor_ev_ids:
    ev = R.parse_events(v_ev_all.files[eid])
    last = ev["obj"][-1]
    assert last["flag"] == 2500 and last["sprite"] == 385 and last["script"] == 2028 and last["x"] == 3 and last["z"] == 16, f"Indoor event {eid} mismatch"
    checked_count += 1
for eid, x, z, name in outdoor_spots:
    ev = R.parse_events(v_ev_all.files[eid])
    last = ev["obj"][-1]
    assert last["flag"] == 2500 and last["sprite"] == 385 and last["script"] == 2028 and last["x"] == x and last["z"] == z, f"Outdoor event {eid} ({name}) mismatch"
    checked_count += 1
print(f"  Verified all {checked_count} PokéCenter locations have Giovanni (sprite 385, flag 2500, script 2028).")

# 3. Verify Page 1 strings
arm9_data = v_new.arm9
p1_slice = arm9_data[0x1115E4 : 0x1115E4 + 66]
p1_u16 = struct.unpack("<33H", p1_slice)
p1_l0 = m.decode_units([x for x in p1_u16[0:11] if x != 0], cm)
p1_l1 = m.decode_units([x for x in p1_u16[11:22] if x != 0], cm)
p1_l2 = m.decode_units([x for x in p1_u16[22:33] if x != 0], cm)
assert p1_l0 == "TỐC ĐỘ CHỮ", f"Page 1 label 0 mismatch: {p1_l0}"
assert p1_l1 == "THƯỜNG", f"Page 1 label 1 mismatch: {p1_l1}"
assert p1_l2 == "NHANH", f"Page 1 label 2 mismatch: {p1_l2}"
print(f"  Page 1 Text Speed labels verified: {p1_l0} / {p1_l1} / {p1_l2}")

# 4. Verify Section 3 Menu Labels (UTF-16 with diacritics)
s3_data = v_new.loadArm9().sections[3].data
for key, text in menu_labels:
    expected_bytes = to_b(text)
    off = lbl_addrs[key] - 0x023DC000
    actual_bytes = s3_data[off : off + len(expected_bytes)]
    assert actual_bytes == expected_bytes, f"Section 3 label {key} mismatch"
print(f"  All {len(menu_labels)} Section 3 UTF-16 menu labels verified bit-for-bit.")

# 5. Verify Section 0 Help strings (UTF-16 with diacritics)
for addr, (cap, key, text) in help_caves.items():
    expected_bytes = to_b(text)
    ram_off = addr - v_new.arm9RamAddress
    actual_bytes = arm9_data[ram_off : ram_off + len(expected_bytes)]
    assert actual_bytes == expected_bytes, f"Section 0 help string {key} mismatch"
print(f"  All {len(help_caves)} Section 0 UTF-16 help strings verified bit-for-bit.")

# 6. Verify Section 3 Pointers
for addr, expected_dest in ptr_map.items():
    off = addr - 0x023DC000
    actual_dest = struct.unpack_from("<I", s3_data, off)[0]
    assert actual_dest == expected_dest, f"Pointer at {hex(addr)} mismatch: got {hex(actual_dest)}, expected {hex(expected_dest)}"
print(f"  All {len(ptr_map)} Section 3 pointers verified bit-for-bit.")

# 7. Verify set_string routine
off_set_string = 0x023DD604 - 0x023DC000
assert s3_data[off_set_string : off_set_string + 40] == bin_set_string[:40]
print("  UTF-16 set_string verified at 0x023DD604.")

# 8. Verify ARM9 0x021134BC is 100% clean/untouched (no sound driver collision)
clean_off = 0x021134BC - rom.arm9RamAddress
assert v_new.arm9[clean_off : clean_off + 412] == b'\x00' * 412
print(f"  ARM9 Section 0 sound area at 0x021134BC verified clean/untouched.")

# 9. Verify ARM9 ReadKeypadAndTouchpad Hook (0x0201ADEC -> 0x021079C0)
readkey_off = 0x0201ADEC - v_new.arm9RamAddress
assert v_new.arm9[readkey_off : readkey_off + 4] == encode_thumb_bl(0x0201ADEC, 0x021079C0)
print(f"  ARM9 ReadKeypadAndTouchpad hook at 0x0201ADEC verified (bl 0x021079C0).")

# 10. Verify Battle Auto-Touch hook at 0x021079C0
auto_off = 0x021079C0 - v_new.arm9RamAddress
assert v_new.arm9[auto_off : auto_off + len(bin_auto_touch)] == bin_auto_touch
print(f"  Battle Auto-Touch code at 0x021079C0 verified bit-for-bit ({len(bin_auto_touch)} bytes).")

# 11. Verify Split Overworld Hotkeys hooks (0x02101794 & 0x02101848)
p1_off = 0x02101794 - v_new.arm9RamAddress
p2_off = 0x02101848 - v_new.arm9RamAddress
assert v_new.arm9[p1_off : p1_off + len(p1_ov)] == p1_ov
assert v_new.arm9[p2_off : p2_off + len(p2_ov)] == p2_ov
print(f"  Split Overworld Hotkeys hooks verified bit-for-bit (P1: {len(p1_ov)}B, P2: {len(p2_ov)}B).")

# 12. Verify Overlay 1 Hook to 0x02101794
v_ov1 = v_new.files[1]
v_hook_off = 0x021E5E76 - 0x021E4980
assert v_ov1[v_hook_off : v_hook_off + 4] == encode_thumb_bl(0x021E5E76, 0x02101794)
print(f"  Overlay 1 hook at 0x021E5E76 verified (bl 0x02101794).")

print("\n=======================================================")
print("ALL FEATURES SUCCESSFULLY COMPILED, PATCHED & VERIFIED!")
print("=======================================================")
