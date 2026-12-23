"""The POD Go web builder (web/pod-go/firmware-worker.js) and the desktop build (podgo/build_podgo.py) agree:
the stock and built MD5s, the kernel's options, the output name, and every source the build imports."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'podgo'))
import build_podgo  # noqa: E402

JS = open(os.path.join(ROOT, 'web', 'pod-go', 'firmware-worker.js')).read()


def js_value(name):
    m = re.search(r'var %s = (.+?);\n' % name, JS, re.S)
    assert m, name
    return eval(m.group(1).replace('\n', ''))


def test_md5s_and_options_match():
    assert {js_value('STOCK_MD5')} == build_podgo.STOCK_MD5S
    assert js_value('BUILT_MD5') == build_podgo.BUILT_MD5
    assert js_value('KERNEL_ARGS') == build_podgo.KERNEL_ARGS
    assert js_value('OUT_NAME') == build_podgo.OUT_NAME
    assert js_value('BUILT_MD5_EDITION') == build_podgo.BUILT_MD5_EDITION
    assert js_value('OUT_NAME_EDITION') == build_podgo.OUT_NAME_EDITION
    assert js_value('BUILT_MD5_NAMES') == build_podgo.BUILT_MD5_NAMES
    assert js_value('BUILT_MD5_EDITION_NAMES') == build_podgo.BUILT_MD5_EDITION_NAMES
    assert build_podgo.out_name(True, True) == 'PG250_NAM-ED-NAMES.hxf'
    assert build_podgo.out_name(True, True, True) == 'PG250_NAM-ED-NAMES-6SNAP.hxf'
    import snapshots6
    assert js_value('OUT_NAME_ONLY6') == snapshots6.OUT_NAME
    assert js_value('BUILT_MD5_ONLY6') == snapshots6.BUILT_MD5
    snap6 = js_value('BUILT_MD5_SNAP6')
    assert {tuple(k == 'true' for k in key.split(',')): v for key, v in snap6.items()} == build_podgo.BUILT_MD5_SNAP6
    hidden = js_value('BUILT_MD5_HIDDEN')
    assert {tuple(k == 'true' for k in key.split(',')): v for key, v in hidden.items()} == build_podgo.BUILT_MD5_HIDDEN
    assert len(build_podgo.BUILT_MD5_HIDDEN) == 8
    assert build_podgo.out_name(True, True, True, True) == 'PG250_NAM-ED-NAMES-6SNAP-FX5.hxf'
    for path in js_value('EDITION_SOURCES'):
        assert os.path.exists(os.path.join(ROOT, path)), path
    assert {os.path.relpath(v[1], ROOT) for v in build_podgo.EDITION.values()} <= set(js_value('EDITION_SOURCES'))


def test_sources_exist_and_cover_the_imports():
    sources = js_value('SOURCES')
    for path in sources:
        assert os.path.exists(os.path.join(ROOT, path)), path
    names = {os.path.splitext(os.path.basename(p))[0] for p in sources}
    for mod in ('build_podgo', 'podgo_model', 'podgo_e2', 'kit_patch_amp', 'patch_amp', 'effects', 'l6ia',
                'hxf', 'sasm', 'ssim', 'entry4_blob', 'nam_multi', 'nam_lite', 'nam_pack', 'l6ia_verify',
                'model_names', 'snapshots6', 'snap6_ui', 'hidden_blocks', 'builds'):
        assert mod in names, mod


def test_snap6_code_matches_its_symbols():
    import json
    import snapshots6
    syms = json.load(open(snapshots6.CODE_SYMS))
    assert syms['sel_hook'] == snapshots6.CAVE_VA
    assert syms['img_recs'] - snapshots6.CAVE_VA == os.path.getsize(snapshots6.CODE_BIN)
    assert set(snapshots6.HOOKS) <= set(syms)


def test_hx_effects_option_matches_build_py():
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import build
    import effects
    import importlib.util
    spec = importlib.util.spec_from_file_location('test_firmware', os.path.join(ROOT, 'tests', 'test_firmware.py'))
    tf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tf)
    assert js_value('HXFX_STOCK_MD5') == effects.STOCK_MD5
    assert build.STOCK_MD5[js_value('HXFX_STOCK_MD5')] == 'HX_Effects'
    assert js_value('HXFX_BUILT_MD5') == tf.BUILT_MD5['HX_EFFECTS_HXF']
    assert js_value('HXFX_KERNEL_ARGS') == build.KERNEL['HX_Effects'][1:]
    assert build.STEPS['HX_Effects'] == [['effects-eq']]
    assert js_value('HXFX_OUT_NAME') == 'HX_Effects_v3.80.0_NAM_A2_Lite.hxf'


def test_stomp_page_reads_build_py():
    """The worker takes the HX Stomp and XL steps from build.py and the pins from builds.json, so both must be loaded
    and nothing may be copied into the JavaScript."""
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import build
    import builds
    sources = JS[JS.index('var SOURCES = ['):JS.index('];', JS.index('var SOURCES = ['))]
    for path in ('build.py', 'builds.json', 'tools/builds.py', 'tools/hxf_ram.py', 'tools/ramboot/ramboot-hook.bin'):
        assert '"%s"' % path in sources, path
    for device in ('hxstomp', 'hxstompxl'):
        pin = builds.find(device, ['nam'])
        assert pin['out'] == build.UNIT[device] + '_v3.80.0_NAM_A2_Lite.hxf'
        assert pin['md5'] not in JS
        assert build.STEPS[build.UNIT[device]]
        page = open(os.path.join(ROOT, 'web', 'hx-stomp', 'index.html')).read()
        assert pin['md5'] in page and pin['out'] in page
