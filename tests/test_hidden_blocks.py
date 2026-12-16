"""podgo/hidden_blocks.py on the stock POD Go 2.50 file: the five hidden models get Table 1 rows and menu items,
and every stock menu item is still listed.

Needs PODGO_HXF=path/to/POD_Go_v2.50.0_0x6e984472.hxf (the file is not in this repository).
"""
import os
import struct
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'podgo'), os.path.join(ROOT, 'tools')]
HXF = os.environ.get('PODGO_HXF')
pytestmark = pytest.mark.skipif(not HXF or not os.path.exists(HXF), reason="PODGO_HXF is not set")


def _lists(e0):
    import effects
    import hidden_blocks as hb
    import kit_patch_amp as kp
    segs = effects._segs(e0)
    fo = lambda va, n=4: kp._e0_vaddr_to_foff(segs, va, n)
    out = {}
    for menu, row in hb.ROWS.items():
        p = struct.unpack_from('<I', e0, fo(hb.PTRS + 16 * row))[0]
        c = struct.unpack_from('<I', e0, fo(hb.CNTS + 16 * row))[0]
        out[menu] = [struct.unpack_from('<IIiH', e0, fo(p + 48 * k, 48)) + (e0[fo(p + 48 * k, 48) + 14:
                     fo(p + 48 * k, 48) + 40].split(b'\0')[0].decode(),) for k in range(c)]
    return out


def test_five_added_and_stock_kept():
    import hidden_blocks as hb
    import kit_patch_amp as kp
    data, _ = kp.load_l6ia_from_any(HXF)
    e0, info = kp.get_entry_swapped(data, 0), kp.parse_entry3_full(kp.get_entry_swapped(data, 3))
    ni = {m['name']: m['words'][2] for m in info['models']}
    before = _lists(e0)
    new = hb.entry0(e0, info, log=lambda *_: None)
    after = _lists(new)
    for menu in hb.ROWS:
        assert after[menu][:len(before[menu])] == before[menu]
    for name, disp, _, menu, (old, pid) in hb.ADDS:
        assert sum(it[1] == ni[name] for it in after[menu]) == 1, disp
        assert any(it[1:] == (ni[name], -1, pid, disp) for it in after[menu]), disp
    t1 = kp._e0_vaddr_to_foff(__import__('effects')._segs(new), hb.TAB1_VADDR, 12)
    rows = {struct.unpack_from('<H', new, t1 + 12 * k + 4)[0]: struct.unpack_from('<I', new, t1 + 12 * k)[0]
            for k in range((hb.TAB1_END - hb.TAB1_VADDR) // 12)}
    for name, _, _, _, (_, pid) in hb.ADDS:
        assert rows[pid] == ni[name]
