#!/usr/bin/env python3
"""Build HX Stomp, HX Stomp XL or HX Effects firmware 3.80.0 with NAM A2 Lite, from your own copy of the stock firmware.

usage: python3 build.py <HX_Stomp_v3.80.0_0x103966115.hxf | HX_Stomp_XL_v3.80.0_0x103966115.hxf |
                         HX_Effects_v3.80.0_0xd97239907.hxf> [-o out.hxf] [--no-check]
                         [--tag | --amps HX_Stomp_v3.80.0_0x103966115.hxf]   (HX Effects only)

The input is Line 6's own firmware file for your unit, version 3.80.0
(Line 6 Updater keeps a copy; see README.md). Nothing of it is in this
repository: the build reads it, adds NAM A2 Lite and writes a new .hxf
(default build/<unit>_v3.80.0_NAM_A2_Lite.hxf) for Line 6 Central.

NAM A2 Lite runs as up to three blocks at once, each playing its own capture
from a User IR slot. The block's title shows the selected IR's name.
Amp > NAM > NAM A2 Lite, ten knobs: Input, Treble, Output, Polarity, Bass,
Mid, Model, Mid Freq, Q, High Cut (on the HX Effects: Distortion > Mono). The XL and HX Effects builds
have not run on those units. See STEPS.

Steps:
  1. tools/sharc/nam_multi.py: the SHARC kernel, checked in the simulator
     against src/sharc/nam_a2.asm bit for bit, each block on its own capture
     (--no-check skips it, ~2 min)
  2. tools/patch_amp.py, STEPS[unit]: the model (each block with its own
     SDRAM block), its menu entry and the IR name in the block title
  3. tools/patch_amp.py patch: the kernel into the SHARC boot stream
  4. tools/l6ia_verify.py: every checksum of the result
  5. tools/hxf.py pack: the .hxf

HX Effects options (the default is upstream's build, byte for byte):
  --tag     the feature tag d972f01, so HX-Companion knows NAM is installed (tools/hxfx_tag.py)
  --amps F  Helix amps, preamps and the 41 classic cabs as well, tag d972f0f (tools/hx_effects_amps.py); F is
            Line 6's own HX Stomp 3.80.0 file, where the amps' menus and tables come from
"""
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
import builds  # noqa: E402  (tools/builds.py: builds.json, every pinned build in one place)

UNIT = {"hxstomp": "HX_Stomp", "hxstompxl": "HX_Stomp_XL", "hxfx": "HX_Effects"}
STOCK_MD5 = {builds.stock_md5(dev): unit for dev, unit in UNIT.items()}   # the three 3.80.0 stock files (builds.json)
# The kernel and the patch_amp.py steps, per unit. Each step reads the previous one's output: patch_amp.py CMD IN OUT ARGS...
#
# The earlier four-knob build (NAM4; patch_amp.py add-fx-model --knobs nam4, kernel --no-tone): Model,
# Polarity, Input, Output in Amp > NAM, on MM4 Frequency Shifter's preset ID 461 (that stock model is removed). HX Edit knows that ID, so it keeps NAM blocks when it
# rewrites a preset (it drops blocks of models it doesn't know); the knobs follow MM4's types, so HX
# Edit keeps their values too. The block is an effect: the two-amp rule doesn't count it. No tone
# knobs (the kernel's --no-tone, ~0.5% of the DSP less a block, hence DSP cost 2220, was 2275).
# Presets saved with an earlier NAM build (IDs 147/148) don't open as NAM in this one.
# NAM A2 Lite with ten knobs and a tone stack in Amp > NAM, on Xenomorph Fuzz Mono's preset ID 555 (that
# stock model is removed), the knobs type for type on its own so HX Edit keeps NAM blocks and their
# values, in live order: Input, Treble, Output | Polarity, Bass, Mid | Model, Mid Freq, Q | High Cut.
# Tone stack (the kernel's --mid-sweep): Bass a 150 Hz shelf, Mid a peak at Mid Freq (150..3000 Hz)
# with Q 0.7/1.4/2.8, Treble a 2.5 kHz peak, High Cut a low-pass (10.0 off); +-12 dB, flat at 5.0.
# Presets saved with an earlier NAM build (IDs 147/148, or 461) don't open as NAM in this one.
# The HX Effects (tools/effects.py): the same block as Distortion > Mono (it has no Amp category), on
# Xenomorph Fuzz Mono's identity in place (its application refuses new models); the kernel finds the
# User IR store where this unit has it (--effects).
KERNEL = {"HX_Stomp": ["tools/sharc/nam_multi.py", "--mid-sweep"],
          "HX_Stomp_XL": ["tools/sharc/nam_multi.py", "--mid-sweep"],
          "HX_Effects": ["tools/sharc/nam_multi.py", "--mid-sweep", "--effects"]}
NAM_EQ = [
    ["remove-model", "--preset-id", "555"],
    ["add-fx-model", "--knobs", "eq", "--name", "HD2_DistNAMLite", "--display-name", "NAM A2 Lite",
     "--category", "distortion", "--folder", "NAM", "--preset-id", "555", "--dsp-cost", "2275",
     "--sdram-words", "0x5000", "--dm-words", "0x303", "--pm-words", "0x147"],
    ["move-folder", "--name", "NAM", "--from", "2", "--to", "12"],
    ["ir-title", "--fx-preset-id", "555", "--knob", "6"],
]
NAM4 = [
    ["remove-model", "--preset-id", "461"],
    ["add-fx-model", "--knobs", "nam4", "--name", "HD2_DistNAMLite", "--display-name", "NAM A2 Lite",
     "--category", "distortion", "--folder", "NAM", "--preset-id", "461", "--dsp-cost", "2220",
     "--sdram-words", "0x5000", "--dm-words", "0x303", "--pm-words", "0x147"],
    ["move-folder", "--name", "NAM", "--from", "2", "--to", "12"],
    ["ir-title", "--fx-preset-id", "461", "--knob", "0"],
]
STEPS = {"HX_Stomp": NAM_EQ, "HX_Stomp_XL": NAM_EQ, "HX_Effects": [["effects-eq"]]}
HERE = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    print("$ " + " ".join(args[1:] if args[0] == sys.executable else args), flush=True)
    r = subprocess.run(list(args), cwd=HERE, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr)
        sys.exit(f"build.py: step failed ({args[1]})")
    return r.stdout


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    stock = os.path.abspath(argv[0])
    md5 = hashlib.md5(open(stock, "rb").read()).hexdigest()
    if md5 not in STOCK_MD5:
        sys.exit(f"{stock}: MD5 {md5}, not the HX Stomp, HX Stomp XL or HX Effects 3.80.0 firmware. "
                 "The patch is made for those files only.")
    unit = STOCK_MD5[md5]
    print(f"stock firmware: {unit.replace('_', ' ')} 3.80.0")
    amps = os.path.abspath(argv[argv.index("--amps") + 1]) if "--amps" in argv else None
    tag = "--tag" in argv or amps is not None
    if tag and unit != "HX_Effects":
        sys.exit("--tag and --amps are for the HX Effects only.")
    feats = ["nam", "amps", "preamps", "cabs"] if amps else ["nam"]
    name = builds.find("hxfx", feats, variant="tag2")["out"] if tag else f"{unit}_v3.80.0_NAM_A2_Lite.hxf"
    out = os.path.abspath(argv[argv.index("-o") + 1]) if "-o" in argv else os.path.join(HERE, "build", name)
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    asm = os.path.join(build, "nam_lite.asm")
    image = os.path.join(build, "nam_lite.l6ia")
    py = sys.executable

    run(py, *KERNEL[unit], "-o", asm, *([] if "--no-check" in argv else ["--check"]))
    src = stock
    for k, step in enumerate(STEPS[unit]):
        dst = os.path.join(build, f"nam_lite_{k}.l6ia")
        run(py, "tools/patch_amp.py", step[0], src, dst, *step[1:])
        if src != stock:
            os.remove(src)
        src = dst
    base = src
    run(py, "tools/patch_amp.py", "patch", base, image, "--asm", asm)
    if tag:                                       # HX Effects: the feature tag, and with --amps the amps, preamps and cabs
        tagged = os.path.join(build, "nam_lite_tagged.l6ia")
        if amps:
            run(py, "tools/hx_effects_amps.py", image, stock, amps, tagged)
        else:
            run(py, "tools/hxfx_tag.py", image, tagged, "nam")
        os.replace(tagged, image)
    report = run(py, "tools/l6ia_verify.py", image)
    if "ALL OK" not in report:
        sys.exit("build.py: the image failed its checksum check")
    run(py, "tools/hxf.py", "pack", image, out, "--donor", stock)
    os.remove(base)
    print(f"\nDone: {out}\nInstall it with Line 6 Central (install from a local file); see README.md first.")


if __name__ == "__main__":
    main()
