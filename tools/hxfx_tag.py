"""Write the HX Effects feature tag (builds.json tags.hxfx) into a built HX Effects image.

    tools/hxfx_tag.py IN OUT nam[,amps,preamps,cabs,extras] [--donor stock.hxf]

The unit copies the 7-character tag that follows "F15" in Entry 0 into every preset it sends, so HX-Companion can
tell which features the firmware has: d972f + two hex digits of feature bits (1 NAM, 2 amps, 4 classic cabs,
8 preamps, 16 extras). Replaces the stock tag d972399 or an earlier d972fXX; only those 7 bytes and Entry 0's
CRCs change. IN and OUT are .l6ia or .hxf (a .hxf OUT needs --donor, the stock .hxf).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import builds  # noqa: E402
import kit_patch_amp as kp  # noqa: E402
import l6ia  # noqa: E402


def retag(l6, feats):
    """l6ia bytes -> l6ia bytes with the tag for feats (a list of feature names)."""
    t = builds.load()['tags']['hxfx']
    new = builds.fxtag(feats).encode() + b'\0'
    e0 = bytearray(kp.get_entry_swapped(l6, 0))
    hits = [k for k in range(len(e0) - 8) if e0[k:k + 5] == t['prefix'].encode() and e0[k + 7] == 0]
    k = e0.find(t['stock'].encode() + b'\0')
    if k >= 0:
        hits.append(k)
    if len(hits) != 1:
        raise SystemExit('hxfx_tag: the feature tag is not in Entry 0 exactly once (%r)' % hits)
    i = hits[0]
    if e0[i - 4:i] != b'F15\0':
        raise SystemExit('hxfx_tag: the tag is not where the HX Effects keeps it (after "F15")')
    print('feature tag %s -> %s at Entry 0 offset %#x' % (bytes(e0[i:i + 7]).decode(), new[:7].decode(), i))
    e0[i:i + 8] = new
    out = l6ia.rebuild_archive(l6, {0: l6ia.fix_internal_crcs(bytes(e0))})[0]
    for n in range(1, 14):                                    # nothing but Entry 0 changes
        if bytes(kp.get_entry_swapped(l6, n)) != bytes(kp.get_entry_swapped(out, n)):
            raise SystemExit('hxfx_tag: entry %d changed' % n)
    return out


def main():
    a = sys.argv[1:]
    donor = None
    if '--donor' in a:
        k = a.index('--donor'); donor = a[k + 1]; del a[k:k + 2]
    if len(a) != 3:
        sys.exit(__doc__)
    src, out, feats = a[0], a[1], a[2].split(',')
    l6, _ = kp.load_l6ia_from_any(src)
    kp.save_l6ia_to_any(retag(l6, feats), out, donor_hxf=donor)
    print('wrote', out)


if __name__ == '__main__':
    main()
