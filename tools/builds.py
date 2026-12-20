"""The project's pinned builds (builds.json at the repository root): one place for every stock and built MD5,
output name, test label and feature tag. The build scripts take their pins from here; the web builder
(web/pod-go/firmware-worker.js) loads the same file.

    import builds
    builds.stock_md5('podgo')                         # 'e0ea3e1e...'
    builds.find('podgo', ['nam', 'names'])            # the record: out, md5, label, ...
    builds.pin('podgo', ['nam', 'names'])             # its MD5, or None for a feature set nobody pinned
    builds.fxtag(['nam', 'amps', 'cabs'])             # 'd972f07' (HX Effects feature tag)
"""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'builds.json')
_data = None


def load():
    global _data
    if _data is None:
        with open(PATH) as f:
            _data = json.load(f)
    return _data


def stock_md5(device):
    return load()['devices'][device]['stock']['md5']


def device_for_stock(md5):
    """The device whose stock file has this MD5, or None."""
    return next((k for k, d in load()['devices'].items() if d['stock']['md5'] == md5), None)


def all_for(device):
    return [b for b in load()['builds'] if b['device'] == device]


def find(device, features, variant=None):
    """The build of device with exactly these features (and variant: None for the plain one, 'tag2' for the
    HX Effects builds carrying the feature tag)."""
    want = set(features)
    return next((b for b in all_for(device) if set(b['features']) == want and b.get('variant') == variant), None)


def pin(device, features, variant=None):
    b = find(device, features, variant)
    return b['md5'] if b else None


def label(md5):
    """'tested', 'experimental' or 'research' for a pinned build's MD5, else None."""
    return next((b['label'] for b in load()['builds'] if b['md5'] == md5), None)


def fxtag(features, device='hxfx'):
    """A build tag for these features: prefix + 2 hex digits of the feature bits ('nam' alone on the HX Effects:
    'd972f01'; on the POD Go: 'v2.01-19-g6e98f01'). device: a key of builds.json's tags."""
    t = load()['tags'][device]
    bits = 0
    for f in features:
        bits |= t['bits'][f]
    return t['prefix'] + '%02x' % bits


def fxtag_features(tag, device='hxfx'):
    """The features a build tag stands for: [] for the stock tag or anything unknown."""
    t = load()['tags'][device]
    if not (tag.startswith(t['prefix']) and len(tag) == len(t['prefix']) + 2):
        return []
    try:
        bits = int(tag[len(t['prefix']):], 16)
    except ValueError:
        return []
    return [f for f, b in t['bits'].items() if bits & b]
