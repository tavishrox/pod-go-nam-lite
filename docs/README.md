# For developers

Everything behind the [setup pages](https://tavishrox.github.io/pod-go-nam-lite/): building on the command line,
how the mods work, what's been tested, and the research notes. If you only want to use the mods, the
[start page](https://tavishrox.github.io/pod-go-nam-lite/) is all you need.

## Building on the command line

The setup pages run these same Python tools in your browser (Pyodide), so both give the same bytes.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
```

POD Go 2.50 (NAM and Model-knob names by default; add `--edition`, `--snapshots6`, `--hidden-blocks`, or
`--no-model-names` to leave the names out). Output names are `PG250_` and the features, e.g.
`PG250_NAM-ED-NAMES-6SNAP-FX5.hxf`; all 17, with MD5s, in [POD_GO.md](../POD_GO.md#every-build):

```bash
.venv/bin/python podgo/build_podgo.py POD_Go_v2.50.0_0x6e984472.hxf
```

Six snapshots only, no NAM:

```bash
.venv/bin/python podgo/snapshots6.py POD_Go_v2.50.0_0x6e984472.hxf
```

HX Effects, HX Stomp or HX Stomp XL 3.80.0:

```bash
.venv/bin/python build.py HX_Effects_v3.80.0_0xd97239907.hxf
```

HX Effects with the feature tag HX-Companion reads (`--tag`), or with the Helix amps, preamps and classic cabs as well
(`--amps`, which also needs Line 6's HX Stomp 3.80.0 file, where their menus and tables come from):

```bash
.venv/bin/python build.py HX_Effects_v3.80.0_0xd97239907.hxf --tag
.venv/bin/python build.py HX_Effects_v3.80.0_0xd97239907.hxf --amps HX_Stomp_v3.80.0_0x103966115.hxf
```

They write `HXE380_NAM.hxf` and `HXE380_NAM-AMP-PRE-CAB.hxf` (MD5s in [POD_GO.md](../POD_GO.md#hx-effects)).

Outputs go to `build/`. Each build compares its MD5 with the pinned one and says whether it's the project's build.
Try a POD Go build from RAM before installing it: [RAM_RUN.md](../RAM_RUN.md).

## Pinned builds

[builds.json](../builds.json) holds every pinned build in one place: the stock file each device needs, and per
build its features, output name, MD5, label (tested / experimental / research) and HX Effects feature tag. The
build scripts and tests read it ([tools/builds.py](../tools/builds.py)). The plan behind it:
[research/BUILD_PACKAGE_PLAN.md](research/BUILD_PACKAGE_PLAN.md).

## How NAM A2 Lite works on the POD Go

The POD Go can't load new kinds of files, but it stores IRs. A NAM A2 Lite capture is only 1,871 numbers, so
the converter packs them into an IR-sized `.wav`. You import it with POD Go Edit, and the NAM block (new DSP
code added to the POD Go's firmware) reads the numbers back from the slot the Model knob points at, and runs
the neural network on your guitar. The firmware is built from your own copy of Line 6's official 2.50 file, so
no Line 6 code is ever shared. The bootloader is never touched, so Line 6's normal recovery (hold **Page >** at
power-on) always works.

The full POD Go guide (install, recovery, knobs, six snapshots, templates, the block helper): [POD_GO.md](../POD_GO.md).
The port in detail: [PODGO_PORT_MAP.md](PODGO_PORT_MAP.md).

## Tested

- **POD Go Wireless, firmware 2.50:** the sound matches the capture run offline on the same guitar signal; all
  128 user presets load with NAM unaffected; NAM measured at 28.3% of the DSP and counted as 2,850 of the unit's
  9,000 budget units; the heaviest preset the unit admits plays clean. Wired POD Go: same firmware file, not yet tried.
- **HX Effects 3.80.0:** upstream's build, byte for byte, installed and played
  ([research/HX_EFFECTS_NAM.md](research/HX_EFFECTS_NAM.md)); the NAM, amps, preamps and cabs image installed
  with Line 6 Central and played (2026-12-20).
- Per build: the `label` in [builds.json](../builds.json).

## Layout

| Folder | What's in it |
|---|---|
| `web/` | the site: start page, POD Go and HX Effects pages, converter, guide, the in-browser builder (`web/pod-go/firmware-worker.js`) |
| `podgo/` | the POD Go build and its options (`build_podgo.py`, `snapshots6.py`, `hidden_blocks.py`, `model_names.py`) |
| `build.py`, `tools/` | the HX build (from upstream), shared firmware tools (`l6ia.py`, `hxf.py`, `patch_amp.py`, `effects.py`), the RAM loader |
| `tools/sharc/`, `src/` | the NAM kernel for the SHARC DSP and its simulator check |
| `templates/` | POD Go preset templates |
| `art/` | the ToneShift Edition lettering (drawn over your own boot screen) |
| `tests/` | `pytest`; builds from stock files need `PODGO_HXF`, `HX_EFFECTS_HXF`, `HX_STOMP_HXF` set to your copies |
| `docs/research/` | research notes, measurements and investigations ([index](research/README.md)) |

## Rules

No Line 6 firmware (`.hxf`, `.l6ia`), built firmware, captures, recordings or splash artwork is ever committed.
GPL-3.0-or-later, as upstream ([LICENSE](../LICENSE), [NOTICE](../NOTICE)).
