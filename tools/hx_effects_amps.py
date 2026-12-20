"""HX Effects 3.80.0: Helix amps, preamps and classic cabs on top of the NAM A2 Lite build.

    tools/hx_effects_amps.py NAM.(hxf|l6ia) HX_Effects_v3.80.0_0xd97239907.hxf HX_Stomp_v3.80.0_0x103966115.hxf OUT

The HX Effects' own image holds the amp and cab DSP models but not their menus, Table 1 rows or app code paths; this
copies those from Line 6's HX Stomp 3.80.0 file (the user's own copy, like the stock HX Effects file) and adds:
  * the 41 classic cabs (no Mic/Position) as EQ > Cabs effect blocks;
  * the HX Stomp's 111 amps and its preamps (Cali 400 Ch1 on a spare preset id) in Wah > "Amps + Preamps";
  * the app-code fixes that let up to three amps sit in a preset (allocator records, registry, placement limit);
  * Tables 1 and 2 and the new lists in a 5th Entry 0 segment at 0x29000000 (the app has no spare room);
  * the feature tag d972f0f (NAM, amps, cabs, preamps) for HX-Companion.
Every patch checks the original bytes first. Installed and played on the owner's HX Effects (2026-12-20, as tag
d972f07: the same image but for the tag). Written as notes/hx-effects-amps/build_amps_pre.py; ported here unchanged
but for its inputs and the tag.
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_patch_amp as kp, l6ia, effects, builds
_a = [x for x in sys.argv[1:] if not x.startswith('--')]
if len(_a) != 4:
    sys.exit(__doc__)
NAM_HXF, STOCK_HXF, ST_HXF, OUT = _a
import hashlib
for _f, _dev in ((STOCK_HXF, 'hxfx'), (ST_HXF, 'hxstomp')):
    if hashlib.md5(open(_f, 'rb').read()).hexdigest() != builds.stock_md5(_dev):
        sys.exit('%s is not the stock %s 3.80.0 file' % (_f, builds.load()['devices'][_dev]['name']))
FEATURES = ['nam', 'amps', 'preamps', 'cabs']
SEG_VA = 0x29000000
T1_OLD, T1_CNT = 0x28101084, 465
T1_PTR_SITES = (0x28100b1c, 0x28100b58, 0x28100b70, 0x28100c64, 0x28100df0)
T1_END_SITE = 0x28100b54
T1_CNT_SITES = ((0x28100b44, 1, 464), (0x28100b5c, 0, 465), (0x28100bce, 12, 464), (0x28100d38, 12, 464))   # (site, rd, old imm)
T2_OLD, T2_PTR_SITE, T2_CNT_SITE, T2_CNT_NAM = 0x280bd8fc, 0x280bd8f8, 0x280bd85c, 761
T2_STOCK_CNT = 777
BPT, BCT, SUBCNT, SUBNAMES = 0x2810021c, 0x2810030c, 0x281003e4, 0x281004e8
EQ_CAT, EQ_LIST = 2, 2
IR_CAT = 8; IR_SLOT = 4 * IR_CAT + 2                 # VARIANT: Wah category (Mono, Stereo) gets the third list "Amps" (IR category left alone)
EQ_SLOT = 4 * EQ_CAT + EQ_LIST                       # absolute slot 10 (numbering from Distortion = 0)

nam_l6, _ = kp.load_l6ia_from_any(NAM_HXF); stock_l6, _ = kp.load_l6ia_from_any(STOCK_HXF); st_l6, _ = kp.load_l6ia_from_any(ST_HXF)
e0 = bytearray(kp.get_entry_swapped(nam_l6, 0)); e3 = bytearray(kp.get_entry_swapped(nam_l6, 3))
stock_e0 = bytes(kp.get_entry_swapped(stock_l6, 0))
info = kp.parse_entry3_full(bytes(e3)); sx = {s: i for i, s in enumerate(info['strings'])}
ste0 = bytes(kp.get_entry_swapped(st_l6, 0)); ste3 = kp.parse_entry3_full(kp.get_entry_swapped(st_l6, 3))

segs = [(o, s, d) for (_, o, s, d, _) in effects._segs(bytes(e0))]
assert len(segs) == 4 and segs[2][2] == 0x28000000, 'not the 4-segment HX Effects Entry 0'
st_segs = [(o, s, d) for (_, o, s, d, _) in effects._segs(ste0)]
stk_segs = [(o, s, d) for (_, o, s, d, _) in effects._segs(stock_e0)]
def foff(sg, va, n):
    for o, s, d in sg:
        if d <= va and va + n <= d + s: return o + va - d
    raise SystemExit(f'{va:#x} not mapped')
rd = lambda va, n: bytes(e0[foff(segs, va, n):][:n])
u32 = lambda va: struct.unpack('<I', rd(va, 4))[0]
def wr(va, data):
    o = foff(segs, va, len(data)); e0[o:o + len(data)] = data
def movw(rd_, imm):
    return struct.pack('<2H', 0xf240 | (((imm >> 11) & 1) << 10) | ((imm >> 12) & 0xf), (((imm >> 8) & 7) << 12) | (rd_ << 8) | (imm & 0xff))
def decode_movw_or_movimm(b):
    h1, h2 = struct.unpack('<2H', b)
    if (h1 & 0xfbf0) == 0xf240:                                   # movw
        return (h2 >> 8) & 0xf, ((h1 & 0xf) << 12) | (((h1 >> 10) & 1) << 11) | (((h2 >> 12) & 7) << 8) | (h2 & 0xff)
    if (h1 & 0xfbef) == 0xf04f:                                   # mov.w rd, #modified-immediate (only i:imm3 with ror pattern we need)
        i, imm3, rd_, imm8 = (h1 >> 10) & 1, (h2 >> 12) & 7, (h2 >> 8) & 0xf, h2 & 0xff
        code = (i << 4) | (imm3 << 1) | (imm8 >> 7)
        assert code >= 8, 'unexpected small immediate form'
        rot = code
        v = ((0x80 | (imm8 & 0x7f)) >> rot | ((0x80 | (imm8 & 0x7f)) << (32 - rot))) & 0xffffffff
        return rd_, v
    raise AssertionError(b.hex())

# ---- the 41 classic cabs ------------------------------------------------------------------------------
cabs = [m for m in info['models'] if m['name'].startswith('HD2_Cab') and 'Mic' not in [p['name'] for p in m['params']]]
assert len(cabs) == 41, len(cabs)
cabs.sort(key=lambda m: m['displayName'].lower())

# Stomp Table 1 rows for pid and DSP cost
A = kp.E0_DEVICES[st_segs[6][2]]
def st_rd(va, n):
    o = foff(st_segs, va, n); return ste0[o:o + n]
st_cnt = kp._decode_thumb_movw(st_rd(A.TAB1_CNT_INSN, 4))[1]
st_base = struct.unpack('<I', st_rd(A.TAB1_BASE_PTRS[0], 4))[0]
st_t1 = {ste3['strings'][r[0]]: r for r in (struct.unpack('<IHHI', st_rd(st_base + 12 * i, 12)) for i in range(st_cnt))}

t1 = [struct.unpack('<IHHI', rd(T1_OLD + 12 * i, 12)) for i in range(T1_CNT)]
used_pids = {r[1] for r in t1}
used_names = {r[0] for r in t1}
cab_rows = []
for m in cabs:
    n = m['name']; assert n in st_t1, n
    _, pid, _, cost = st_t1[n]
    assert pid not in used_pids and pid < 833, (n, pid)           # 833 = size of the app's preset-id -> name map
    assert sx[n] not in used_names, n
    used_pids.add(pid)
    cab_rows.append((sx[n], pid, 0, cost))
print('cab Table 1 rows:', len(cab_rows), 'pid range', min(r[1] for r in cab_rows), max(r[1] for r in cab_rows),
      'cost range', min(r[3] for r in cab_rows), max(r[3] for r in cab_rows))
# ---- the 111 amps (Stomp btype-17 items, HD2_Amp*) ------------------------------------------------------
stomp_amps = []
for _idx in range(76):
    _p = struct.unpack('<I', st_rd(A.BLIST_PTR_TAB + 4 * _idx, 4))[0]; _c = struct.unpack('<I', st_rd(A.BLIST_CNT_TAB + 4 * _idx, 4))[0]
    for _k in range(_c):
        _it = bytearray(st_rd(_p + 48 * _k, 48)); _b, _mi, _ci, _u = struct.unpack_from('<IIiH', _it, 0)
        _n = ste3['strings'][_mi]
        if _b == 17 and _n.startswith(('HD2_Amp', 'HD2_Preamp')): stomp_amps.append((_n, _it))
print('amp+preamp items:', len(stomp_amps), 'preamps', sum(n.startswith('HD2_Preamp') for n, _ in stomp_amps)); assert len({n for n, _ in stomp_amps}) == len(stomp_amps)
amp_rows, amp_items = [], []
for n, it in sorted(stomp_amps, key=lambda x: (x[0].startswith('HD2_Preamp'), bytes(x[1][14:40]).split(b'\0')[0].decode('latin1').lower())):
    assert n in sx and n in st_t1, n
    _, pid, _, cost = st_t1[n]
    if pid == 0:
        _stomp_pids = {r[1] for r in st_t1.values()}
        pid = max(p for p in range(1, 833) if p not in used_pids and p not in _stomp_pids); CALI_PID = pid
        print('Cali 400 Ch1: Stomp pid 0 -> spare pid', pid)
    else:
        assert struct.unpack_from('<H', it, 12)[0] == pid, (n, pid)
    assert pid not in used_pids and pid < 833, (n, pid)
    assert sx[n] not in used_names, n
    used_pids.add(pid); amp_rows.append((sx[n], pid, 0, cost))
    struct.pack_into('<IIiH', it, 0, 17, sx[n], -1, pid)
    if n.startswith('HD2_Preamp'):                                  # preamp names repeat the amp names: tag them in the list
        _nm = bytes(it[14:40]).split(b'\0')[0] + b' Pre'; assert len(_nm) <= 25, _nm; it[14:40] = _nm.ljust(26, b'\0')
    amp_items.append((n, bytes(it)))
print('amp Table 1 rows:', len(amp_rows), 'pid range', min(r[1] for r in amp_rows), max(r[1] for r in amp_rows),
      'cost range', min(r[3] for r in amp_rows), max(r[3] for r in amp_rows))
new_t1 = t1 + [tuple(r) for r in cab_rows] + [tuple(r) for r in amp_rows]
NT1 = len(new_t1); assert NT1 == 465 + 41 + len(amp_rows)

# ---- Table 2 -------------------------------------------------------------------------------------------
nam_t2 = [bytearray(rd(T2_OLD + 44 * k, 44)) for k in range(T2_CNT_NAM)]
assert struct.unpack('<I', rd(T2_CNT_SITE, 4)[:4]) and decode_movw_or_movimm(rd(T2_CNT_SITE, 4)) == (12, T2_CNT_NAM)
have = {struct.unpack_from('<I', r)[0] for r in nam_t2}
stk_t2 = {}
for k in range(T2_STOCK_CNT):
    o = foff(stk_segs, T2_OLD + 44 * k, 44); r = bytearray(stock_e0[o:o + 44]); stk_t2[struct.unpack_from('<I', r)[0]] = r
restored = 0
cab_names = {sx[m['name']] for m in cabs}
for ni in sorted(cab_names - have, key=lambda x: info['strings'][x]):
    nam_t2.append(bytearray(stk_t2[ni])); restored += 1
amp_names = {sx[n] for n, _ in amp_items}
have = {struct.unpack_from('<I', r)[0] for r in nam_t2}
amp_missing = sorted(amp_names - have, key=lambda x: info['strings'][x])
for ni in amp_missing:
    assert ni in stk_t2, ('no Table 2 row for', info['strings'][ni]); nam_t2.append(bytearray(stk_t2[ni]))
print('Table 2: NAM rows', T2_CNT_NAM, '+ restored cab rows', restored, '+ amp rows added', len(amp_missing), '=', len(nam_t2))
assert len({struct.unpack_from('<I', r)[0] for r in nam_t2}) == len(nam_t2)
assert (amp_names | cab_names) <= {struct.unpack_from('<I', r)[0] for r in nam_t2}
for r in nam_t2:
    if struct.unpack_from('<I', r)[0] in cab_names: struct.pack_into('<I', r, 20, 1024)      # effect type, as AmpTest5

# ---- EQ > Cabs browser items ----------------------------------------------------------------------------
eq_p = u32(BPT + 4 * 8)
tmpl = bytearray(rd(eq_p, 48))                                                     # HD2_EQSimple3BandMono item
assert struct.unpack_from('<IIiH', tmpl, 0)[0] == 1 and info['strings'][struct.unpack_from('<I', tmpl, 4)[0]] == 'HD2_EQSimple3BandMono'
assert u32(BCT + 4 * EQ_SLOT) == 0 and u32(BPT + 4 * EQ_SLOT) == 0
assert struct.unpack('<I', rd(SUBCNT + 4 * EQ_CAT, 4))[0] == 2
items = []
for m, (_, pid, _, _) in zip(cabs, cab_rows):
    it = bytearray(tmpl)
    struct.pack_into('<IIiH', it, 0, 1, sx[m['name']], -1, pid)
    it[14:40] = m['displayName'].encode('latin1')[:25].ljust(26, b'\0')
    items.append(bytes(it))
print('items:', [m['displayName'] for m in cabs][:5], '...')
assert u32(BCT + 4 * IR_SLOT) == 0 and u32(BPT + 4 * IR_SLOT) == 0 and u32(SUBCNT + 4 * IR_CAT) == 2

# ---- Entry 3: meta category/subcategory -> eq/mono, all 41 in the slot-0 list --------------------------
eqm = next(m for m in info['models'] if m['name'] == 'HD2_EQSimple3BandMono')
cat_s = sub_s = None
for off, key, kt, kv, val in eqm['meta_recs']:
    if key == 'category': cat_s = struct.unpack_from('<I', e3, off + 8)[0]
    if key == 'subcategory': sub_s = struct.unpack_from('<I', e3, off + 8)[0]
assert info['strings'][sub_s] == 'mono', info['strings'][sub_s]
print('EQ meta category string:', info['strings'][cat_s])
h = struct.unpack_from('<10I', e3, 0); gtab = h[8]
lc, lo = struct.unpack_from('<2I', e3, gtab + 20); slot0 = set(struct.unpack_from(f'<{lc}I', e3, lo))
missing = [m['model_id'] for m in cabs if m['model_id'] not in slot0]
print('cabs missing from the slot-0 mono effect list:', len(missing), 'of', len(cabs))
if missing:                                                        # relocate the list to the end of Entry 3 with them appended
    lst = list(struct.unpack_from(f'<{lc}I', e3, lo)) + missing
    while len(e3) % 4: e3.append(0)
    nlo = len(e3); e3 += struct.pack(f'<{len(lst)}I', *lst)
    struct.pack_into('<2I', e3, gtab + 20, len(lst), nlo)
    h = list(h); h[2] = len(e3); struct.pack_into('<10I', e3, 0, *h)
for m in cabs:
    for off, key, kt, kv, val in m['meta_recs']:
        if key == 'category' and kt == 7: struct.pack_into('<I', e3, off + 8, cat_s)
        if key == 'subcategory' and kt == 7: struct.pack_into('<I', e3, off + 8, sub_s)

# ---- the new segment ----------------------------------------------------------------------------------
def al(n, a=16): return (n + a - 1) // a * a
T1_OFF = 0
T2_OFF = al(T1_OFF + 12 * NT1)
IT_OFF = al(T2_OFF + 44 * len(nam_t2))
AM_OFF = al(IT_OFF + 48 * len(items))
seg = bytearray(al(AM_OFF + 48 * len(amp_items)))
for i, r in enumerate(new_t1): struct.pack_into('<IHHI', seg, T1_OFF + 12 * i, *r)
for i, r in enumerate(nam_t2): seg[T2_OFF + 44 * i: T2_OFF + 44 * i + 44] = r
for i, it in enumerate(items): seg[IT_OFF + 48 * i: IT_OFF + 48 * i + 48] = it
for i, (_, it) in enumerate(amp_items): seg[AM_OFF + 48 * i: AM_OFF + 48 * i + 48] = it
print('segment', len(seg), 'bytes: T1 @+%#x T2 @+%#x items @+%#x' % (T1_OFF, T2_OFF, IT_OFF))

# ---- Entry 0 patches -------------------------------------------------------------------------------------
T1_NEW, T2_NEW, IT_NEW, AM_NEW = SEG_VA + T1_OFF, SEG_VA + T2_OFF, SEG_VA + IT_OFF, SEG_VA + AM_OFF
for p in T1_PTR_SITES:
    assert u32(p) == T1_OLD, hex(p); wr(p, struct.pack('<I', T1_NEW))
assert u32(T1_END_SITE) == T1_OLD + 12 * T1_CNT; wr(T1_END_SITE, struct.pack('<I', T1_NEW + 12 * NT1))
for site, r_, old in T1_CNT_SITES:
    assert decode_movw_or_movimm(rd(site, 4)) == (r_, old), (hex(site), rd(site, 4).hex(), decode_movw_or_movimm(rd(site, 4)))
    wr(site, movw(r_, NT1 if old == T1_CNT else NT1 - 1))
assert u32(T2_PTR_SITE) == T2_OLD; wr(T2_PTR_SITE, struct.pack('<I', T2_NEW))
wr(T2_CNT_SITE, movw(12, len(nam_t2)))
# browser: EQ list 3 = "Cabs"
wr(BPT + 4 * EQ_SLOT, struct.pack('<I', IT_NEW)); wr(BCT + 4 * EQ_SLOT, struct.pack('<I', len(items)))
wr(SUBCNT + 4 * EQ_CAT, struct.pack('<I', 3))
nm = rd(SUBNAMES + 26 * EQ_SLOT, 26); print('sub-list name was', nm.split(b'\0')[0])
wr(SUBNAMES + 26 * EQ_SLOT, b'Cabs'.ljust(26, b'\0'))
wr(BPT + 4 * IR_SLOT, struct.pack('<I', AM_NEW)); wr(BCT + 4 * IR_SLOT, struct.pack('<I', len(amp_items)))
wr(SUBCNT + 4 * IR_CAT, struct.pack('<I', 3))
print('IR sub-list name was', rd(SUBNAMES + 26 * IR_SLOT, 26).split(b'\0')[0])
wr(SUBNAMES + 26 * IR_SLOT, b'Amps + Preamps'.ljust(26, b'\0'))
# ---- amp app-code fixes (as AmpTest8/9; every patch asserts the original bytes) ----
def patch(va, old, new):
    assert len(new) == len(old) and rd(va, len(old)) == old, (hex(va), rd(va, len(old)).hex(), old.hex()); wr(va, new)
def hw(*h): return struct.pack('<%dH' % len(h), *h)
patch(0x280ed45c, hw(0x4b0e, 0x4810, 0xf853, 0x8022, 0x4910, 0x4642, 0xf7e5, 0xfd84, 0x480f, 0xf7e5, 0xfd81),
      hw(0x4b0e, 0xf853, 0x8022, 0x2109, 0x2206, 0xf506, 0x4380, 0xf203, 0x63f8, 0xe7d8, 0x46c0))   # amp types -> LITTLE records 6..8
assert [sx['fx.%d' % i] for i in (6, 7, 8, 13, 14, 15)] == [0xfb3, 0xfb4, 0xfb5, 0xfba, 0xfbb, 0xfbc]
patch(0x280f1a30, struct.pack('<3I', 0xfb3, 0xfb4, 0xfb5), struct.pack('<3I', 0xfba, 0xfbb, 0xfbc))  # records 6..8 -> fx.13..15
patch(0x280f9118, hw(0x1c4b, 0xd006), hw(0x2000, 0x4770))                                           # amp registry
patch(0x280f2296, hw(0x2b00), hw(0x2b03))                                                           # placement limit 0 -> 3
# append the segment: header (len, dst, next) + data; Entry 0 image header: size @4, segment count @16
end = len(e0); assert struct.unpack_from('<I', e0, 4)[0] == end == effects._segs(bytes(e0))[-1][4]
new_end = end + 12 + len(seg)
e0 += struct.pack('<3I', len(seg), SEG_VA, new_end) + seg
struct.pack_into('<I', e0, 4, new_end); assert struct.unpack_from('<I', e0, 16)[0] == 4
struct.pack_into('<I', e0, 16, 5)
_TAG_OLD = b'd972399\0'; assert e0.count(_TAG_OLD) == 1; _ti = e0.find(_TAG_OLD); _tag = builds.fxtag(FEATURES).encode(); e0[_ti:_ti + 8] = _tag + b'\0'; print('feature tag', _tag.decode(), 'at', hex(_ti))
e0 = bytearray(l6ia.fix_internal_crcs(bytes(e0)))
assert len(effects._segs(bytes(e0))) == 5

new_l6 = l6ia.rebuild_archive(nam_l6, {0: bytes(e0), 3: bytes(e3)})[0]
kp.save_l6ia_to_any(new_l6, OUT, donor_hxf=STOCK_HXF)
print('wrote', OUT)
