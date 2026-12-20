#!/usr/bin/env python3
"""podgo_tag.py - write the POD Go feature tag (builds.json tags.podgo) into a POD Go 2.50 image.

The POD Go copies the version string "v2.01-19-g6e98447" from Entry 0 into every preset it sends (section 7 key 37),
which is how HX-Companion tells what a build adds. Entry 0 holds that string three times: twice in "GitVersion:" log
lines and once on its own; the presets take the one on its own (a RAM run on 2026-12-20 with a different marker in
each copy). Only that copy changes; the string keeps its length, so nothing moves.

    python3 tools/podgo_tag.py IN.hxf OUT.hxf nam,snap6,names,edition[,fx5] [--donor POD_Go_v2.50.0_0x6e984472.hxf]
"""
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import builds  # noqa: E402
import l6ia  # noqa: E402


def tag_entry0(e0, features):
    """Entry 0 (byte-swapped, as kit_patch_amp.get_entry_swapped gives it) -> the same with the tag for features,
    internal CRCs fixed."""
    t = builds.load()['tags']['podgo']
    new = builds.fxtag(features, 'podgo').encode()
    e0 = bytearray(e0)
    n = len(t['stock'])
    hits = []
    for k in range(2, len(e0) - n):
        w = bytes(e0[k:k + n])
        if (w == t['stock'].encode() or (w.startswith(t['prefix'].encode()) and len(t['prefix']) + 2 == n)) \
                and e0[k - 2:k] == b'\0\0' and e0[k + n] == 0:
            hits.append(k)
    if len(hits) != 1:
        raise SystemExit('podgo_tag: the version string on its own is not in Entry 0 exactly once (%r)' % hits)
    k = hits[0]
    e0[k:k + n] = new
    return l6ia.fix_internal_crcs(bytes(e0))


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    import kit_patch_amp as kp
    src, out, feats = a[0], a[1], [f for f in a[2].split(',') if f]
    donor = a[a.index('--donor') + 1] if '--donor' in a else None
    l6, _ = kp.load_l6ia_from_any(src)
    image = l6ia.rebuild_archive(l6, {0: tag_entry0(kp.get_entry_swapped(l6, 0), feats)})[0]
    kp.save_l6ia_to_any(image, out, donor_hxf=donor)
    print('feature tag %s -> %s' % (builds.fxtag(feats, 'podgo'), out))


if __name__ == '__main__':
    main()
