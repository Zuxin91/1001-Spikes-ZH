import sys, csv, os, re, glob
sys.path.insert(0, '_tools/pylibs')
import pefile, struct

EXE = '_tools/unpacked/1001 Spikes.unpacked.exe'
pe = pefile.PE(EXE)
data = pe.get_memory_mapped_image()
base = pe.OPTIONAL_HEADER.ImageBase

def s_at(va, n=1200):
    i = va - base
    if i < 0 or i >= len(data):
        raise ValueError(hex(va))
    return data[i:i+n].split(b'\0')[0].decode('latin1')

def ptr_table(va, count):
    return [struct.unpack_from('<I', data, va - base + i * 4)[0] for i in range(count)]

seen = set()
rows = {'core': [], 'content': [], 'levels': []}

def add(group, cat, s, note=''):
    s = s.strip()
    if not s or s in seen:
        return
    seen.add(s)
    prefix = {'core': 'C', 'content': 'K', 'levels': 'L'}[group]
    rows[group].append((f'{prefix}{len(rows[group])+1:03d}', cat, s, note))

# ---------------- core ----------------
core_addrs = [
    # main menu / title
    (0x4fe8a8, 'menu', '主菜单选项'),
    (0x4fe8b4, 'menu', '主菜单选项'),
    (0x4fe8bc, 'menu', '主菜单选项'),
    (0x4fe86c, 'menu', '主菜单版权行'),
    (0x4fe88c, 'menu', '主菜单版权行'),
    # file select
    (0x4fd550, 'menu', '文件选择标题'),
    (0x4fd55c, 'menu', '文件槽'),
    (0x4fd568, 'menu', '文件槽'),
    (0x4fd584, 'menu', '文件槽统计标签'),
    (0x4fd598, 'menu', '文件槽状态'),
    (0x4fd5a8, 'menu', '文件槽'),
    (0x4fd500, 'prompt', '删除存档确认；保留 [MENU ACCEPT] / [MENU BACK] 标签'),
    # mode select
    (0x4fda04, 'menu', '模式选择标题'),
    (0x4fda10, 'menu', '模式'),
    (0x4fda1c, 'menu', '模式分类'),
    (0x4fda2c, 'menu', '模式分类'),
    (0x4fda34, 'menu', '模式'),
    (0x4fda40, 'menu', '模式'),
    (0x4fda50, 'menu', '模式'),
    (0x4fda60, 'menu', '模式'),
    (0x4fda70, 'menu', '模式'),
    (0x4fda84, 'menu', '模式 / 商店物品名（同一字符串）'),
    # game options
    (0x4fd640, 'menu', '选项标题'),
    (0x4fd5d0, 'option', '选项标签'),
    (0x4fd5e0, 'option', '选项标签'),
    (0x4fd5ec, 'option', '选项标签'),
    (0x4fd5fc, 'option', '选项标签'),
    (0x4fd60c, 'option', '选项标签'),
    (0x4fd650, 'option', '音量极点，注意原文为小写 min'),
    (0x4fd654, 'option', '音量极点，注意原文为小写 max'),
    (0x4fd658, 'option', '开关值'),
    (0x4fd65c, 'option', '开关值'),
    (0x4fd620, 'prompt', '选项提示；保留 [LEFT] [RIGHT] 标签'),
    (0x4fd660, 'prompt', '重置确认；保留换行与 [MENU ACCEPT] / [MENU BACK] 标签'),
    # button assign
    (0x4fccc0, 'menu', '按键设置标题'),
    (0x4fdaf4, 'button', '按键功能名'),
    (0x4fdb00, 'button', '按键功能名'),
    (0x4fdad4, 'button', '按键功能名'),
    (0x4fdadc, 'button', '按键功能名'),
    (0x4fdb40, 'button', '按键功能名'),
    (0x4fdb5c, 'button', '按键功能名'),
    (0x4fdb08, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb10, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb18, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb20, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb28, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb30, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb4c, 'tag', '按键提示标签（保持方括号）'),
    (0x4fdb6c, 'format', '按键设置提示；%s 为按键动作名，保留 %s'),
    (0x4fdb88, 'prompt', '按键设置提示；保留 [MENU ACCEPT] / [MENU SPECIAL] / [MENU BACK] 标签'),
    # button action labels (some strings are reused animation names)
    (0x4f93dc, 'button', '按键功能名'),
    (0x4f8198, 'button', '按键功能名'),
    (0x4f81a0, 'button', '按键功能名'),
    (0x4f7eb0, 'button', '按键功能名'),
    (0x4f7ea8, 'button', '按键功能名'),
    (0x4fdac0, 'button', '按键功能名'),
    (0x4fdab4, 'button', '按键功能名'),
    (0x4fdacc, 'tag', '保持方括号'),
    # cutscene theatre / catalogue UI
    (0x4fceac, 'menu', '过场剧院标题'),
    (0x4fcec0, 'tag', '保持方括号'),
    (0x4fced4, 'tag', '保持方括号'),
    (0x4fcee8, 'label', '未知角色占位符'),
    (0x4fce58, 'label', '过场剧院空描述占位符'),
    (0x4fce84, 'prompt', '过场播放提示；保留 [MENU ACCEPT] / [MENU BACK] 标签'),
    (0x4fd434, 'label', '过场剧院锁定状态'),
    (0x4fd450, 'label', '地图/切换提示'),
    (0x4fd458, 'label', '地图/切换提示'),
    (0x4fd460, 'label', '地图/切换提示'),
    (0x4fd468, 'label', '地图/切换提示'),
    (0x4fd470, 'prompt', '地图切换提示；保留 [DOWN] 标签'),
    (0x4fd488, 'prompt', '地图切换提示；保留 [UP] 标签'),
    (0x4fd440, 'tag', '保持方括号'),
    # character select
    (0x4fcbec, 'menu', '角色选择标题'),
    (0x4fcc10, 'label', '联机准备界面'),
    (0x4fcc18, 'label', '联机准备界面'),
    (0x4fcc20, 'label', '联机准备界面'),
    (0x4fcc28, 'label', '联机准备界面'),
    (0x4fcc30, 'format', '联机倒计时；保留 %d 与省略号'),
    (0x4fcc64, 'label', '联机'),
    (0x4fcc70, 'label', '联机'),
    (0x511eb8, 'label', '按键设置中的设备类型'),
    (0x4fcc98, 'prompt', '保留 [MENU ACCEPT] / [MENU BACK] 标签'),
    (0x4fcaf8, 'prompt', '保留 [MENU ACCEPT] / [MENU BACK] 标签'),
    (0x4fcb20, 'prompt', '保留 [MENU SPECIAL] 标签'),
    # stage select / tower
    (0x4fc300, 'menu', '关卡选择标题'),
    (0x4fc310, 'prompt', '保留 [MENU ACCEPT] 标签'),
    (0x4fc2b4, 'label', '塔模式地图 Boss 名，音译'),
    (0x4fc2bc, 'label', '塔模式地图 Boss 名，音译'),
    (0x4fc2c4, 'label', '塔模式地图标题'),
    (0x4fc2d8, 'label', '塔模式地图标题'),
    (0x4fc2e8, 'format', '楼层；保留 %d'),
    (0x4fc2f4, 'format', '关卡编号；保留 %d-%d'),
    (0x4fbd00, 'label', '塔模式提示'),
    (0x4fbcfc, 'label', '塔模式提示'),
    (0x4fbb64, 'label', '成绩界面'),
    (0x4fbb90, 'label', '成绩界面'),
    (0x4fb50c, 'label', '成绩界面'),
    (0x4fb6b8, 'label', '成绩界面'),
    (0x4fb700, 'label', '成绩界面'),
    (0x4fb708, 'label', '成绩界面'),
    (0x4fb710, 'label', '成绩界面'),
    # HUD / in-game messages
    (0x4fb5fc, 'hud', 'HUD 计时标签'),
    (0x4fb60c, 'hud', 'HUD 提示'),
    (0x4fb618, 'hud', 'HUD 提示'),
    (0x4fb4e8, 'prompt', '保留 [MENU ACCEPT] 标签'),
    (0x4fb4fc, 'prompt', '保留 [PAUSE] 标签'),
    (0x4fb7a4, 'prompt', '过场提示；保留 [MENU ACCEPT] 标签'),
    (0x4fb7bc, 'prompt', '过场提示；保留 [PAUSE] 标签'),
    (0x4fb7cc, 'prompt', '过场提示'),
    (0x4fb8d0, 'message', '死亡提示'),
    (0x4fb8e0, 'message', '双人死亡提示'),
    (0x4fb8f4, 'message', '多人死亡提示'),
    (0x4fb468, 'hud', '钥匙获得提示'),
    (0x4fb48c, 'hud', '钥匙获得提示'),
    (0x4fa5d0, 'hud', '钥匙获得提示'),
    (0x4fb6a4, 'hud', '自动存档提示'),
    (0x4fe6b4, 'hud', '死亡提示'),
    (0x4fe6bc, 'hud', '过关提示'),
    (0x4fe6cc, 'hud', '获得钥匙提示'),
    # unlock notifications
    (0x4fc438, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc450, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc470, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc49c, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc4b8, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc4d8, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc4f8, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc510, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc534, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc54c, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc568, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc57c, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc5a4, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc5b8, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc5d0, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc5f0, 'unlock', '解锁通知；建议“已解锁：……”'),
    (0x4fc624, 'unlock', '解锁通知；建议“已解锁：……”'),
    # shop UI
    (0x4fe3fc, 'menu', '商店标题'),
    (0x4fe1a8, 'dialog', '商店老板开场白'),
    (0x4fe230, 'prompt', '商店操作提示；保留 [MENU ACCEPT] / [MENU BACK] 标签'),
    (0x4fe2f0, 'format', '商店解锁条件；保留 %d'),
    (0x4fe370, 'dialog', '商店对话'),
    (0x4fe3b0, 'format', '购买确认；保留 %s、%d、换行与 [MENU ACCEPT] / [MENU BACK] 标签'),
    (0x4fe410, 'label', '商店状态'),
    (0x4fe3a8, 'label', '商店角色动作/状态（如未显示可保留）'),
    (0x4fe3ec, 'label', '商店角色动作/状态（如未显示可保留）'),
    (0x4fe3f4, 'label', '商店角色动作/状态（如未显示可保留）'),
    # pause / music box
    (0x4fe7cc, 'menu', '暂停标题'),
    (0x4fe74c, 'menu', '暂停菜单'),
    (0x4fe758, 'menu', '暂停菜单'),
    (0x4fe764, 'menu', '暂停菜单'),
    (0x4fe770, 'menu', '暂停菜单'),
    (0x4fe77c, 'menu', '暂停菜单'),
    (0x4fe788, 'menu', '暂停菜单'),
    (0x4fe794, 'menu', '暂停菜单'),
    (0x4fe724, 'menu', '音乐盒标题'),
    (0x4fe6e8, 'prompt', '音乐盒提示；保留 [MENU ACCEPT] / [MENU SPECIAL] / [MENU BACK] 标签'),
    # misc
    (0x4fd974, 'message', '游戏结束'),
    (0x4fed40, 'message', '存档失败提示；保留换行'),
]
for va, cat, note in core_addrs:
    add('core', cat, s_at(va), note)

# ---------------- content ----------------
# shop item pairs
for i in range(20):
    e = 0x523aa4 + i * 0x40
    name = s_at(struct.unpack_from('<I', data, e - base)[0])
    desc = s_at(struct.unpack_from('<I', data, e + 4 - base)[0])
    add('content', 'shop_item', name, '商店物品名（与描述成对）')
    add('content', 'shop_desc', desc, '商店物品描述')

# character names + taglines
names = ptr_table(0x520a10, 18)
taglines = ptr_table(0x520a58, 18)
for i in range(18):
    add('content', 'character_name', s_at(names[i]), f'角色选择/收集角色名（顺序 {i}）')
    add('content', 'tagline', s_at(taglines[i]), f'角色选择简介（与角色名顺序 {i} 对应）')

# cutscene catalogue titles
cat_titles = []
for a in range(0x520fa4, 0x521144, 8):
    v = struct.unpack_from('<I', data, a - base)[0]
    if 0x4f6000 <= v < 0x500000:
        t = s_at(v)
        if t and t != 'Enter Description Here':
            cat_titles.append(t)
for va in (0x4f7968, 0x4f7978, 0x4f798c, 0x4f7bc4, 0x4f7b70, 0x4f7ac4, 0x4f7b60, 0x4f7ab4, 0x4f7b48, 0x4f7a9c,
           0x4f7b38, 0x4f7a90, 0x4f7cd6, 0x4fcd6c, 0x4fcd58, 0x4f7b1c, 0x4f7a74, 0x4f7b08, 0x4f7a60, 0x4f7a10,
           0x4f79fc, 0x4f79e4, 0x4f79d4, 0x4f79c4, 0x4f799c, 0x4f7a4c, 0x4fcbec):
    pass
for t in cat_titles:
    add('content', 'cutscene_title', t, '过场剧院条目名')
# Add remaining titles from 0x4f7900-0x4f7c00 region explicitly
for va in (0x4f7968, 0x4f7978, 0x4f798c, 0x4f7a24, 0x4f7a38, 0x4f7a4c, 0x4f7a60, 0x4f7a74, 0x4f7a80,
           0x4f7a90, 0x4f7a9c, 0x4f7ab4, 0x4f7ac4, 0x4f7ad4, 0x4f7ae4, 0x4f7af0, 0x4f7afc, 0x4f7b08,
           0x4f7b1c, 0x4f7b28, 0x4f7b38, 0x4f7b48, 0x4f7b60, 0x4f7b70, 0x4f7b84, 0x4f7b98, 0x4f7ba4,
           0x4f7bb4, 0x4f7bc4, 0x4f799c, 0x4f79ac, 0x4f79c4, 0x4f79d4, 0x4f79e4, 0x4f79fc, 0x4f7a10):
    add('content', 'cutscene_title', s_at(va), '过场剧院条目名')

# music titles from both tables/ranges
def add_music_range(start, end):
    i = start
    while i < end:
        if 32 <= data[i - base] < 127:
            j = i
            while j < end and 32 <= data[j - base] < 127:
                j += 1
            s = data[i - base:j - base].decode('latin1').strip()
            if len(s) >= 2 and s not in ('Misoka', 'Rushjet1') and not any(x in s for x in ('.ogg', '.wav', 'Resources/')):
                add('content', 'music_title', s, '音乐盒/曲目名称')
            i = j + 1
        else:
            i += 1
add_music_range(0x4fe438, 0x4fe6a8)
add_music_range(0x4feda8, 0x4fefe8)
add_music_range(0x4fefe8, 0x4ff5f4)
add('content', 'music_title', 'Opening Theme', '音乐盒/曲目名称')

# ---------------- levels ----------------
# level names: single pointer table from 0x520ea8 through 0x520f9c.
# (It contains a "1001 Spikes" marker in the middle and a blank-name placeholder.)
for a in range(0x520ea8, 0x520fa0, 4):
    v = struct.unpack_from('<I', data, a - base)[0]
    if 0x4f6000 <= v < 0x500000:
        name = s_at(v)
        if name != '1001 Spikes':
            add('levels', 'level_name', name, '关卡名称（地图/关卡选择）')
# world labels
for va in (0x4f7f24, 0x4f7f2c, 0x4f7f34, 0x4f7f3c):
    add('levels', 'world_label', s_at(va), '世界标签')
# tutorial messages
msgs = []
# Array form: Message = { "line 1", "line 2" };
for f in sorted(glob.glob('Resources/levels/*.lvl')):
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'Message\s*=\s*\{(.*?)\};', s, re.S):
        for q in re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1), re.S):
            if q not in msgs:
                msgs.append(q)
# Scalar form: Message = "line 1\nline 2";
# Appended after array-form messages so the existing tutorial IDs stay stable.
for f in sorted(glob.glob('Resources/levels/*.lvl')):
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'Message\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', s, re.S):
        q = m.group(1)
        if q not in msgs:
            msgs.append(q)
for q in msgs:
    add('levels', 'tutorial', q, '关卡内教学/对话；保留 [TAG] 与 \\n')
# failure/ending narration
for va, note in [
    (0x4fc998, '南极失败结局；保留 %s'),
    (0x4fe928, '乌坎帕失败结局；保留 %s'),
    (0x4fd6e0, '失落关卡失败文本（女性）；保留 %s 与换行/空白'),
    (0x4fd750, '失落关卡失败文本（男性）；保留 %s 与换行/空白'),
    (0x4fd7c0, '失落关卡失败文本（无角色名）'),
    (0x4fd858, '失落关卡失败文本（女性）；保留 %s'),
    (0x4fd8e8, '失落关卡失败文本（男性）；保留 %s'),
    (0x4fa5e8, '丢失神器提示；保留换行与方括号'),
    (0x4fa618, '丢失神器提示；保留换行与方括号'),
    (0x4fa648, '丢失神器提示；保留换行与方括号'),
    (0x4fa67c, '丢失神器提示；保留换行与方括号'),
    (0x4fa6ac, '丢失神器提示；保留换行与方括号'),
    (0x4fa804, '丢失神器提示；保留换行与方括号'),
    (0x4fa7d4, '吉姆的背包提示；保留换行与方括号'),
]:
    add('levels', 'ending', s_at(va), note)

os.makedirs('_loc/source', exist_ok=True)
for group, cat in (('core', 'ui_core'), ('content', 'ui_content'), ('levels', 'ui_levels')):
    with open(f'_loc/source/{cat}.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'category', 'english', 'chinese', 'notes'])
        for r in rows[group]:
            w.writerow([r[0], r[1], r[2], '', r[3]])
    with open(f'_loc/source/{cat}.md', 'w', encoding='utf-8') as f:
        for r in rows[group]:
            f.write(f"{r[0]} [{r[1]}] {r[2]}\n")
            if r[3]:
                f.write(f"    // {r[3]}\n")
    print(group, len(rows[group]))
print('total', sum(len(v) for v in rows.values()))
