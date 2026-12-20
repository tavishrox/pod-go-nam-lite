"""The whole build from the stock 3.80.0 .hxf (not in the repo: point HX_STOMP_HXF,
HX_STOMP_XL_HXF and/or HX_EFFECTS_HXF at your copy). The build is deterministic, so the output's
MD5 is pinned: a change to any byte of the firmware fails here until BUILT_MD5
is updated on purpose."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.firmware

# Both units: the ten-knob NAM A2 Lite with its tone stack in Amp > NAM on Xenomorph Fuzz Mono's ID 555
# (build.py's STEPS), the kernel's --mid-sweep, DSP cost 2275. The HX Stomp's is the image that ran on an
# HX Stomp from RAM (the on-device smoke suite, every EQ band measured); the XL's has not run on an XL.
sys.path.insert(0, str(ROOT / "tools"))
import builds  # noqa: E402  (builds.json: the pins)

BUILT_MD5 = {
    "HX_STOMP_HXF": builds.pin("hxstomp", ["nam"]),
    "HX_STOMP_XL_HXF": builds.pin("hxstompxl", ["nam"]),      # not run on an XL
    "HX_EFFECTS_HXF": builds.pin("hxfx", ["nam"]),            # Distortion > Mono (tools/effects.py); installed on an HX Effects 2026-11-16
}


@pytest.mark.parametrize("env", BUILT_MD5)
def test_build(tmp_path, env):
    stock = os.environ.get(env)
    if not stock:
        pytest.skip(f"{env} is not set")
    out = tmp_path / "out.hxf"
    r = subprocess.run([sys.executable, str(ROOT / "build.py"), stock, "-o", str(out), "--no-check"],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ALL OK" in r.stdout
    assert hashlib.md5(out.read_bytes()).hexdigest() == BUILT_MD5[env]



# The HX Effects with its feature tag (--tag, tools/hxfx_tag.py), and with the Helix amps, preamps and classic cabs
# (--amps, tools/hx_effects_amps.py, from the user's own HX Stomp 3.80.0 file). Both must be the very bytes pinned in
# builds.json (variant tag2): the amps build is the image installed on the owner's HX Effects but for its tag.
@pytest.mark.parametrize("opt,feats", [(["--tag"], ["nam"]), (["--amps"], ["nam", "amps", "preamps", "cabs"])])
def test_build_hxfx_tagged(tmp_path, opt, feats):
    stock = os.environ.get("HX_EFFECTS_HXF")
    if not stock:
        pytest.skip("HX_EFFECTS_HXF is not set")
    if opt == ["--amps"]:
        stomp = os.environ.get("HX_STOMP_HXF")
        if not stomp:
            pytest.skip("HX_STOMP_HXF is not set (the amps come from the HX Stomp's file)")
        opt = opt + [stomp]
    out = tmp_path / "out.hxf"
    r = subprocess.run([sys.executable, str(ROOT / "build.py"), stock, *opt, "-o", str(out), "--no-check"],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ALL OK" in r.stdout
    assert hashlib.md5(out.read_bytes()).hexdigest() == builds.pin("hxfx", feats, "tag2")
