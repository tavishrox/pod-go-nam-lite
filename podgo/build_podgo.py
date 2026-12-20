#!/usr/bin/env python3
"""Build POD Go 2.50 firmware with NAM A2 Lite in the amp list, on Line 6 Elektrik's identity.

    python3 podgo/build_podgo.py POD_Go_v2.50.0_0x6e984472.hxf [-o OUT.hxf] [--no-check]
        [--donor elektrik|plexi] [--edition] [--splash IMG] [--splash-wireless IMG] [--no-model-names] [--snapshots6] [--hidden-blocks]

--edition: the ToneShift Edition: boot screens with "NAM A2 Edition" lettering (art/nam-a2-edition/, by ToneShift), drawn over the boot screens
of your own firmware file (no Line 6 artwork is in this repository). --splash IMG: a whole 480x272 image.
The NAM block's Model knob shows the slot and its IR's name (podgo/model_names.py); --no-model-names leaves it
as a number.
--snapshots6 (experimental): hold MODE for six snapshots, 5 and 6 saved with the preset (podgo/snapshots6.py).
  POD Go Edit still shows four: copying a preset in the editor, .pgp export/import and backups drop 5 and 6.
--hidden-blocks (experimental): five effects that are in the stock firmware with no menu item (Vital Dist, Vital
  Boost, Cosmos Echo, Nonlinear, Dynamic Bloom) added to their menus; every stock block stays (podgo/hidden_blocks.py).
  POD Go Edit does not know them.

Unofficial and experimental: try it from RAM first (tools/hxf_ram.py run OUT --stock STOCK).
Steps (docs/PODGO_PORT_MAP.md):
  1. tools/sharc/nam_multi.py --mid-sweep --podgo --plexi --static-sdram --block32: the kernel, checked
     in the simulator (--no-check skips that; the web page skips it too)
  2. make_image(): podgo/podgo_model.py (Entries 0, 3, 4: the model, its knobs, name and DSP cost),
     optional boot screens (podgo/splash.py, Entry 8), podgo/podgo_e2.py (Entry 2: kernel and hook)
  3. tools/l6ia_verify.py, tools/hxf.py pack
The default build (Elektrik, no boot screens) is BUILT_MD5: web/pod-go/firmware-worker.js compares its result
with it, and tests/test_podgo_build.py keeps the two equal.
"""
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sharc'))

import builds  # noqa: E402  (tools/builds.py: builds.json, every pinned build in one place)

# The pins come from builds.json; the names below are kept for the tests and older callers.
STOCK_MD5S = {builds.stock_md5('podgo')}                    # POD_Go_v2.50.0_0x6e984472.hxf
KERNEL_ARGS = ['--mid-sweep', '--podgo', '--plexi', '--static-sdram', '--block32']
OUT_NAME = builds.find('podgo', ['nam'])['out']
OUT_NAME_EDITION = builds.find('podgo', ['nam', 'edition'])['out']     # TS: the ToneShift Edition


def _features(edition, names, snap6=False, hidden=False):
    return ['nam'] + ['edition'] * bool(edition) + ['names'] * bool(names) + ['snap6'] * bool(snap6) + ['fx5'] * bool(hidden)


BUILT_MD5 = builds.pin('podgo', _features(False, False))                  # the default build's .hxf (Elektrik, no splash)
BUILT_MD5_EDITION = builds.pin('podgo', _features(True, False))           # the --edition build's .hxf
# Model-knob names (podgo/model_names.py, on unless --no-model-names): the same builds with the Model knob's names
BUILT_MD5_NAMES = builds.pin('podgo', _features(False, True))
BUILT_MD5_EDITION_NAMES = builds.pin('podgo', _features(True, True))
# --snapshots6 (experimental, podgo/snapshots6.py, with hybrid mode and per-preset layouts): {(edition, names): MD5}.
# (True, True): installed and tested on a POD Go Wireless (2026-12-10, 284b022c), then the 2026-12-13 names fix (two
# bytes in model_names.CAVE) ran from RAM on it; the other names builds share that fix.
BUILT_MD5_SNAP6 = {(e, n): builds.pin('podgo', _features(e, n, True)) for e in (False, True) for n in (False, True)}
# --hidden-blocks (experimental, podgo/hidden_blocks.py): {(edition, names, snap6): MD5}. (True, True, True) ran from
# RAM on a POD Go Wireless (2026-12-16): all five and the stock blocks worked; the others are the same Entry 0 step.
BUILT_MD5_HIDDEN = {(e, n, s): builds.pin('podgo', _features(e, n, s, True))
                    for e in (False, True) for n in (False, True) for s in (False, True)}
EDITION = {'Splash': ('overlay', os.path.join(ROOT, 'art', 'nam-a2-edition', 'wired.png')),
           'Splash_Wireless': ('overlay', os.path.join(ROOT, 'art', 'nam-a2-edition', 'wireless.png'))}


BUILT_MD5_SNAP6 = {(False, False): 'c5e9b06fd573e1c3c74c04cecc11652f', (True, False): '68f5aea88374faf331fd18eff4d1b50a',
                   (False, True): '4a6380767b441211605b3e7cd0bb6d6f', (True, True): '79310b77a1ee0eb590b718ca8982d5b4'}


# --hidden-blocks (experimental, podgo/hidden_blocks.py): {(edition, names, snap6): MD5}. (True, True, True) ran from
# RAM on a POD Go Wireless (2026-12-16): all five and the stock blocks worked; the others are the same Entry 0 step.
BUILT_MD5_HIDDEN = {(False, True, False): '3f840e93cfc045fb937d839089df5961', (False, True, True): 'd69c184594e485f58524f5a191fd68a6',
                    (False, False, False): 'fc097cf8215e95fdf92208372c418c9b', (False, False, True): '700603836e867a0f8eca2fbc8210529a',
                    (True, True, False): 'e8e2480682278058867734b249fe2f68', (True, True, True): '9aa41c86f386fb9e71e4dce7d72e8b05',
                    (True, False, False): '074c3cd49276e174b719cfc178329c8a', (True, False, True): 'b08a653241aa6c119d3f057c726af798'}


def pinned_md5(edition, names, snap6=False, hidden=False):
    if hidden:
        return BUILT_MD5_HIDDEN.get((edition, names, snap6))
    if snap6:
        return BUILT_MD5_SNAP6.get((edition, names))
    return {(False, False): BUILT_MD5, (True, False): BUILT_MD5_EDITION,
            (False, True): BUILT_MD5_NAMES, (True, True): BUILT_MD5_EDITION_NAMES}[edition, names]


def out_name(edition, names, snap6=False, hidden=False):
    """Short names (2026-12-20), as the HX Effects builds: PG250_ then the features, e.g. PG250_NAM-ED-NAMES-6SNAP-FX5.hxf."""
    parts = ['NAM'] + ['ED'] * edition + ['NAMES'] * names + ['6SNAP'] * snap6 + ['FX5'] * hidden
    return 'PG250_' + '-'.join(parts) + '.hxf'


def run(*args):
    print('$ ' + ' '.join(args[1:] if args[0] == sys.executable else args), flush=True)
    r = subprocess.run(list(args), cwd=ROOT, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr)
        sys.exit(f'build_podgo.py: step failed ({args[1]})')
    return r.stdout


def make_image(data, asm_src, asm_name='nam_lite_podgo_b32.asm', donor=None, splashes=None, log=print,
               model_names=False, snapshots6=False, hidden_blocks=False):
    """The L6IA image with NAM A2 Lite: `data` the stock L6IA, `asm_src` the kernel (nam_multi.py's output).
    splashes: {'Splash' | 'Splash_Wireless': image path, or ('overlay', PNG) drawn over the stock screen}."""
    import kit_patch_amp as kp
    import l6ia
    import podgo_e2
    import podgo_model
    podgo_model.use_donor(donor or podgo_model.DEFAULT_DONOR)
    podgo_model.MODEL_NAMES = bool(model_names)
    log(f'[+] NAM replaces {podgo_model.DONOR_SHOWN}')
    new = podgo_model.build(data, log=log)
    for name, path in (splashes or {}).items():          # a boot screen (podgo/splash.py): Entry 8 in place
        import splash
        e7 = kp.get_entry_swapped(data, 7)
        e8 = new.get(8) or kp.get_entry_swapped(data, 8)
        overlay = isinstance(path, tuple)
        new[8] = splash.replace(e7, e8, name, path[1] if overlay else path, overlay=overlay)
        log(f'[+] Entry 8: {name} ' + (f'with {os.path.basename(path[1])} drawn over it' if overlay else f'replaced by {path}'))
    e = l6ia.parse(data)[2]
    e2 = podgo_e2.patch_e2(data[e['payload_off']: e['payload_off'] + e['payload_len']], asm_src, asm_name, log=log)
    new[2] = l6ia.swap32(e2)
    if snapshots6:                                       # after model_names: its cave goes first in segment 6
        import snapshots6 as s6
        code, syms = s6.code_with_images(data)
        new[0] = s6.entry0(new[0] if 0 in new else kp.get_entry_swapped(data, 0), code, syms, log=log)
    if hidden_blocks:                                    # last: its menus go after every other step's code
        import hidden_blocks as hb
        e3 = kp.parse_entry3_full(new[3] if 3 in new else kp.get_entry_swapped(data, 3))
        new[0] = hb.entry0(new[0] if 0 in new else kp.get_entry_swapped(data, 0), e3, log=log)
    import podgo_tag                                     # last of all: the feature tag HX-Companion reads (tools/podgo_tag.py)
    edition = bool(splashes) and dict(splashes) == dict(EDITION)
    feats = ['nam'] + ['edition'] * edition + ['names'] * bool(model_names) + ['snap6'] * bool(snapshots6) \
        + ['fx5'] * bool(hidden_blocks)
    new[0] = podgo_tag.tag_entry0(new[0] if 0 in new else kp.get_entry_swapped(data, 0), feats)
    log(f'[+] Entry 0: feature tag {builds.fxtag(feats, "podgo")}')
    image, _, _ = l6ia.rebuild_archive(data, new)
    return image


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith('-'):
        sys.exit(__doc__)
    stock = os.path.abspath(a[0])
    names = '--no-model-names' not in a            # capture names on the Model knob: always, unless asked not to
    md5 = hashlib.md5(open(stock, 'rb').read()).hexdigest()
    if md5 not in STOCK_MD5S:
        sys.exit(f'{stock}: MD5 {md5}, not POD_Go_v2.50.0_0x6e984472.hxf')
    build = os.path.join(ROOT, 'build')
    os.makedirs(build, exist_ok=True)
    out = os.path.abspath(a[a.index('-o') + 1]) if '-o' in a else \
        os.path.join(build, out_name('--edition' in a, names, '--snapshots6' in a, '--hidden-blocks' in a))
    asm = os.path.join(build, 'nam_lite_podgo_b32.asm')
    meter = a[a.index('--meter') + 1] if '--meter' in a else None     # a test image (no check: it plays the meter)
    if meter:
        asm = asm.replace('.asm', f'_meter{meter}.asm')
    run(sys.executable, 'tools/sharc/nam_multi.py', *KERNEL_ARGS, '-o', asm,
        *(['--meter', meter] if meter else []), *([] if '--no-check' in a or meter else ['--check']))

    import patch_amp
    data, _ = patch_amp.load_l6ia_from_any(stock)
    splashes = dict(EDITION) if '--edition' in a else {}
    splashes.update({name: os.path.abspath(a[a.index(opt) + 1])
                     for opt, name in (('--splash', 'Splash'), ('--splash-wireless', 'Splash_Wireless')) if opt in a})
    image = make_image(data, open(asm).read(), os.path.basename(asm),
                       donor=a[a.index('--donor') + 1] if '--donor' in a else None, splashes=splashes,
                       model_names=names, snapshots6='--snapshots6' in a,
                       hidden_blocks='--hidden-blocks' in a)
    img_path = os.path.join(build, 'POD_Go_v2.50.0_NAM_A2_Lite.l6ia')
    open(img_path, 'wb').write(image)
    report = run(sys.executable, 'tools/l6ia_verify.py', img_path)
    if 'ALL OK' not in report:
        sys.exit('build_podgo.py: the image failed its checksum check')
    run(sys.executable, 'tools/hxf.py', 'pack', img_path, out, '--donor', stock)
    got = hashlib.md5(open(out, 'rb').read()).hexdigest()
    pinned = None if meter or '--donor' in a or (splashes and splashes != EDITION) else \
        pinned_md5(bool(splashes), names, '--snapshots6' in a, '--hidden-blocks' in a)
    tested = ', the project build (experimental options)' if '--snapshots6' in a or '--hidden-blocks' in a else ', the project build'
    print(f'\nDone: {out} (MD5 {got}' + (tested if got == pinned else
                                         ', NOT the tested build: please report' if pinned else '') + ')')
    print(f'Try it from RAM first: python3 tools/hxf_ram.py run {os.path.relpath(out, ROOT)} --stock {a[0]}')


if __name__ == '__main__':
    main()
