#!/usr/bin/env python3
"""Five more effects for the POD Go 2.50: models already in the stock firmware with no menu item, added to the
Distortion, Delay and Reverb lists (build_podgo.py --hidden-blocks). Every stock block stays.

    Distortion  Vital Dist, Vital Boost
    Delay       Cosmos Echo
    Reverb      Nonlinear, Dynamic Bloom

Each one is complete in the stock file: its DSP graph (Entry 4), every DSP routine it calls (Entry 2), its
knobs and its place on the allowed-model list of its block slot (Entry 3) and its UI row (Entry 0 Table 2).
It lacks only a Table 1 row (preset id and DSP cost) and a menu item. Only Entry 0 changes, and no code:

- Table 1 (583 rows of {name index, preset id u16, 0, cost} at 0x28001e10): the rows of five Send/Return models
  that no POD Go menu offers (preset ids 213, 214, 195, 196, 217) are pointed at the new models, so those ids
  become theirs. The app sorts Table 1 and builds its preset-id index from it at boot (0x28c636e0), so rows
  can change in place. Costs: the HX Stomp 3.80's + 15%, rounded up to 25.
- Menus: the app reads each category's items through two fixed tables of 18 categories x 4 folders (list
  pointers at 0x28cddb78, item counts at 0x28cddc98). The three lists are copied, with the new items at the
  end, after the application's code segment (after --model-names's and --snapshots6's code, so this step goes
  last); their pointers and counts change. Nothing in the app uses SDRAM above its code, and the bootloader
  allows the segment up to 0x29f00000 (docs/research/SNAPSHOTS_6.md). The old lists stay where they were.

Ran on a POD Go Wireless from RAM (2026-12-16, on the --edition --snapshots6 build): all five play, every knob
works, presets keep them, and the stock blocks (Legacy ones included) still work. POD Go Edit does not know the
five models. docs/PODGO_PORT_MAP.md "Hidden blocks".
"""
import math
import struct

TAB1_VADDR, TAB1_END = 0x28001e10, 0x28003964
PTRS, CNTS = 0x28cddb78, 0x28cddc98
ROWS = {'distortion': 1, 'delay': 5, 'reverb': 6}          # category rows (row 0 is empty)
# (model, display name, HX Stomp 3.80 cost, menu, (the unused model whose Table 1 row it takes, preset id))
ADDS = (
    ('HD2_DelayCosmosEchoStereo', 'Cosmos Echo', 1920, 'delay', ('HD2_SendMono1', 213)),
    ('HD2_DistVitalDistMono', 'Vital Dist', 1550, 'distortion', ('HD2_SendMono2', 214)),
    ('HD2_DistVitalBoostMono', 'Vital Boost', 550, 'distortion', ('HD2_ReturnMono1', 195)),
    ('HD2_ReverbNonLinearStereo', 'Nonlinear', 2550, 'reverb', ('HD2_ReturnMono2', 196)),
    ('VIC_ReverbDynBloomStereo', 'Dynamic Bloom', 2100, 'reverb', ('HD2_SendStereo1_2', 217)),
)
COUNTS = {'distortion': 55, 'delay': 42, 'reverb': 23}     # stock 2.50


def cost(stomp):
    return int(math.ceil(stomp * 1.15 / 25) * 25)


def entry0(e0, e3_info, log=print):
    """Entry 0 (swapped payload; stock 2.50, or after podgo_model / model_names / snapshots6) with the five."""
    import effects
    import kit_patch_amp as kp
    ni_of = {m['name']: m['words'][2] for m in e3_info['models']}
    e0 = bytearray(e0)
    segs = effects._segs(bytes(e0))
    fo = lambda va, n=4: kp._e0_vaddr_to_foff(segs, va, n)
    hdr, poff, slen, dst, nxt = segs[6]
    assert len(segs) == 7 and dst == 0x28c58ba0 and len(e0) - nxt < 4, 'Entry 0 is not the 2.50 layout'

    t1, nrows = fo(TAB1_VADDR, 12), (TAB1_END - TAB1_VADDR) // 12
    for name, disp, st_cost, menu, (old, pid) in ADDS:
        rows = [k for k in range(nrows) if struct.unpack_from('<IH', e0, t1 + 12 * k) == (ni_of[old], pid)]
        assert len(rows) == 1, f'{old}: Table 1 rows {rows}'
        assert all(struct.unpack_from('<I', e0, t1 + 12 * k)[0] != ni_of[name] for k in range(nrows)), name
        assert e0.count(struct.pack('<I', ni_of[name]) + disp.encode() + b'\0') == 1, f'{disp}: no Table 2 row'
        struct.pack_into('<IHHI', e0, t1 + 12 * rows[0], ni_of[name], pid, 0, cost(st_cost))

    cave = (dst + slen + 15) & ~15
    data = bytearray()
    for menu, row in ROWS.items():
        p_va, c_va = PTRS + 16 * row, CNTS + 16 * row
        ptr, cnt = struct.unpack_from('<I', e0, fo(p_va))[0], struct.unpack_from('<I', e0, fo(c_va))[0]
        assert cnt == COUNTS[menu] and struct.unpack_from('<3I', e0, fo(p_va + 4, 12)) == (0, 0, 0), \
            f'{menu}: {cnt} items (stock {COUNTS[menu]}), or a second folder'
        items = bytearray(e0[fo(ptr, 48 * cnt): fo(ptr, 48 * cnt) + 48 * cnt])
        tmpl = bytes(items[-48:])                          # the list's last item: same list, same item type
        added = []
        for name, disp, _, m, (_, pid) in ADDS:
            if m == menu:
                it = bytearray(tmpl)
                struct.pack_into('<IiH', it, 4, ni_of[name], -1, pid)
                it[14:40] = disp.encode().ljust(26, b'\0')
                items += it
                added.append(disp)
        struct.pack_into('<I', e0, fo(p_va), cave + len(data))
        struct.pack_into('<I', e0, fo(c_va), cnt + len(added))
        data += items + b'\0' * ((-len(items)) & 15)
        log(f'[+] Entry 0: {menu} + {", ".join(added)}')

    pad = cave - (dst + slen)
    out = e0[:nxt] + b'\0' * pad + data
    out += b'\0' * ((-len(out)) & 3)
    n = slen + pad + len(data)
    struct.pack_into('<3I', out, hdr, n, dst, poff + n)
    struct.pack_into('<I', out, 4, len(out))
    import l6ia
    return bytes(l6ia.fix_internal_crcs(bytes(out)))
