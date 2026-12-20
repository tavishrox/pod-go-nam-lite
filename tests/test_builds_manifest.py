"""builds.json, the one place for pins: well formed, and the web builder's copies of the pins agree with it."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import builds  # noqa: E402

JS = open(os.path.join(ROOT, 'web', 'pod-go', 'firmware-worker.js')).read()
MD5 = re.compile(r'^[0-9a-f]{32}$')


def js_value(name):
    m = re.search(r'var %s = (.+?);\n' % name, JS, re.S)
    assert m, name
    return eval(m.group(1).replace('\n', ''))


def test_records_are_well_formed():
    d = builds.load()
    for dev in d['devices'].values():
        assert MD5.match(dev['stock']['md5'])
    seen = set()
    for b in d['builds']:
        assert b['device'] in d['devices'], b
        assert set(b['features']) <= set(d['devices'][b['device']]['features']), b
        assert b['label'] in d['labels'], b
        assert MD5.match(b['md5']), b
        assert b['md5'] not in seen, b['md5']
        seen.add(b['md5'])
        key = (b['device'], frozenset(b['features']), b.get('variant'))      # variant: e.g. the same features, newer tag
        assert sum(1 for c in d['builds'] if (c['device'], frozenset(c['features']), c.get('variant')) == key) == 1, key
        assert b['out'].endswith('.hxf') and '/' not in b['out'], b


def test_podgo_names_follow_the_options():
    import importlib
    sys.path.insert(0, os.path.join(ROOT, 'podgo'))
    bp = importlib.import_module('build_podgo')
    for b in builds.all_for('podgo'):
        f = set(b['features'])
        if 'nam' not in f:
            continue
        assert b['out'] == bp.out_name('edition' in f, 'names' in f, 'snap6' in f, 'fx5' in f), b
        assert b['md5'] == bp.pinned_md5('edition' in f, 'names' in f, 'snap6' in f, 'fx5' in f), b


def test_web_builder_pins_are_the_manifest():
    pins = {b['md5'] for b in builds.load()['builds']}
    for name in ('BUILT_MD5', 'BUILT_MD5_EDITION', 'BUILT_MD5_NAMES', 'BUILT_MD5_EDITION_NAMES', 'BUILT_MD5_ONLY6', 'HXFX_BUILT_MD5'):
        assert js_value(name) in pins, name
    for name in ('BUILT_MD5_SNAP6', 'BUILT_MD5_HIDDEN'):
        assert set(js_value(name).values()) <= pins, name
    assert js_value('STOCK_MD5') == builds.stock_md5('podgo')
    assert js_value('HXFX_STOCK_MD5') == builds.stock_md5('hxfx')
    assert js_value('HXFX_OUT_NAME') == builds.find('hxfx', ['nam'])['out']


def test_hx_effects_tag():
    assert builds.fxtag(['nam']) == 'd972f01'
    assert builds.fxtag(['nam', 'amps', 'cabs']) == 'd972f07'
    assert builds.fxtag(['nam', 'amps', 'preamps', 'cabs']) == 'd972f0f'
    assert builds.fxtag(['nam', 'amps', 'preamps', 'cabs', 'extras']) == 'd972f1f'
    assert sorted(builds.fxtag_features('d972f1f')) == sorted(['nam', 'amps', 'preamps', 'cabs', 'extras'])
    assert builds.fxtag_features('d972399') == []
    assert builds.fxtag_features('d972fzz') == []
    for b in builds.all_for('hxfx'):
        tag = b.get('tag')
        if tag and tag in builds.load()['tags']['hxfx']['legacy']:
            continue                                   # built before the preamp and extras bits
        if tag:
            assert tag == builds.fxtag(b['features']) or tag == builds.load()['tags']['hxfx']['stock'], b
