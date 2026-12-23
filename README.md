# NAM A2 Lite for Line 6 units

**Neural Amp Modeler captures running on your POD Go or HX Effects.** Plus Focus View on your POD Go, HX Effects
or Helix: MORF-X in HX-Companion blends any block between five tones as you play, and much more.

[![NAM A2 Lite on the POD Go: launch video](https://img.youtube.com/vi/w9rP10gc9I0/hqdefault.jpg)](https://youtu.be/w9rP10gc9I0)

## Highlights

- **MORF-X, built into HX-Companion**: blend a block between five tones on an X-Y pad, live, on every unit HX-Companion
  supports: the idea of Helix Stadium's Focus View.
- **NAM A2 Lite in the amp block**: real amp and pedal captures on your POD Go, picked by name.
- **Six snapshots and hybrid mode**: snapshots 1&ndash;6 on the footswitches, or stomps and snapshots side by side.
- **Five more effects** *(experimental)*: Cosmos Echo, Vital Dist, Vital Boost, Nonlinear and Dynamic Bloom.
- **Free up the POD Go's signal chain**: HX-Companion takes out the blocks that are normally fixed (amp, cab, EQ, FX loop,
  wah, volume) to make room for other effects, and adds them back when you want them.
- **HX Effects with amps, cabs and NAM** *(experimental)*: the HX Stomp's 111 amps, its preamps, 41 classic cabs and NAM A2
  Lite, on an HX Effects.
- **TONE3000, straight to your unit**: HX-Companion picks a capture on TONE3000 and puts it in a free IR slot, on every
  unit it supports.
- **Firmware the app recognises**: new builds carry a feature tag, so HX-Companion knows what your firmware adds and
  offers it.

## Pick your device

| Device | Firmware | What you get | Start here |
|---|---|---|---|
| **POD Go** / POD Go Wireless | 2.50 | NAM A2 Lite in the amp block · capture names on the Model knob · six snapshots and hybrid mode · ToneShift boot screen · five more effects *(experimental)* | **[POD Go page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/)** · [Guide](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/how-to.html) · [Help](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/help.html) |
| **HX Effects** | 3.80.0 | NAM A2 Lite under Distortion > Mono, up to three a preset · capture names on the Model knob · feature tag so HX-Companion knows your build *(experimental)* · Helix amps, preamps and classic cabs *(experimental)* | **[HX Effects page](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/)** · [Recovery](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/#recovery) |
| **Helix** Floor | Line 6's own | No firmware changes: edit presets and snapshots, and MORF-X, with HX-Companion *(experimental)* | **[HX-Companion](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/companion.html)** |
| **HX Stomp** / HX Stomp XL | 3.80.0 | NAM A2 Lite under Amp > NAM, up to three a preset *(experimental on the Stomp; this build hasn't run on an XL)* · try it from RAM before installing. **Testers wanted.** The [MORF-X app](https://tavishrox.github.io/morf-x/) is tested on the HX Stomp, not yet on the XL. HX-Companion has a look-only [test version](https://github.com/tavishrox/pod-go-nam-lite/releases/tag/hx-stomp-test-v0.1.0) for both, not yet tried on a real one | **[HX Stomp page](https://tavishrox.github.io/pod-go-nam-lite/web/hx-stomp/)** · [Recovery](https://tavishrox.github.io/pod-go-nam-lite/web/hx-stomp/#recovery) |

Then convert your `.nam` captures on the **[converter page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/converter.html)**
and load them like IRs.

**Tested** means that exact file was installed and played on a unit. **Experimental** means it works on a unit but is
still being proven. Every build says **Verified** when it is byte for byte the project's build.

## How it works

1. **Drop your stock firmware file** on your device's page. It's Line 6's own file; every build starts from it, so
   no Line 6 code is ever shared.
2. **The page builds it in your browser** and checks the result byte for byte against the tested build.
3. **Install it with Line 6 Central**, after a backup. The bootloader is never touched, so Line 6's
   normal recovery always works.

## HX-Companion *(experimental)*

![HX-Companion editing a POD Go preset, with the MORF-X pad](web/pod-go/shots/editor-podgo.webp)

**[HX-Companion](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/companion.html)** edits your unit over USB with the
mods understood: presets, blocks, snapshots, NAM captures by name, and captures straight from TONE3000 into a free IR
slot. Mac and Windows: **[download](https://github.com/tavishrox/pod-go-nam-lite/releases/latest)**. From 1.0.8 it tells you
when there is a newer version.

| Device | What it does | |
|---|---|---|
| POD Go | presets, blocks, six snapshots, NAM, TONE3000 | Tested |
| HX Effects | blocks, IRs, NAM, amps, TONE3000 | Experimental |
| Helix | edit presets and snapshots, MORF-X | Experimental |

Also from ToneShift: **[MORF-X](https://tavishrox.github.io/morf-x/)**, morph a block between five tones on an X-Y pad,
live over USB.

> **Unofficial and experimental.** Not affiliated with, endorsed by or supported by Line 6 or Yamaha Guitar
> Group. Installing modified firmware is at your own risk and may void your warranty. If you'd be uncomfortable
> recovering a unit, sleep on it. Read your device's recovery steps first.

## Problems and ideas

[Open an issue](../../issues/new/choose): the form asks for what's needed.

## For developers

Building from the command line, the firmware layout, research notes and tests: **[docs/](docs/README.md)**.
Every pinned build (MD5, label, feature tag) is in [builds.json](builds.json).

## Credits and licence

- **POD Go port, HX Effects builds, HX-Companion and extras**: Mark Daniels (TavishRox, ToneShift).

GPL-3.0-or-later. See [LICENSE](LICENSE) and [NOTICE](NOTICE). No Line 6 firmware, code or artwork is included,
and no NAM captures.
