# NAM A2 Lite for Line 6 units

**Neural Amp Modeler captures running on your POD Go or HX Effects**, plus a few extras, built in your browser
from your own copy of Line 6's firmware. No install of anything on your computer, nothing uploaded.

[![NAM A2 Lite on the POD Go: launch video](https://img.youtube.com/vi/w9rP10gc9I0/hqdefault.jpg)](https://youtu.be/w9rP10gc9I0)

## Pick your device

| Device | Firmware | What you get | Start here |
|---|---|---|---|
| **POD Go** / POD Go Wireless | 2.50 | NAM A2 Lite in the amp block · capture names on the Model knob · six snapshots and hybrid mode · ToneShift boot screen · five more effects *(experimental)* | **[POD Go page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/)** · [Guide](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/how-to.html) · [Help](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/help.html) |
| **HX Effects** | 3.80.0 | NAM A2 Lite under Distortion > Mono, up to three a preset | **[HX Effects page](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/)** · [Recovery](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/#recovery) |
| **HX Stomp** / XL | 3.80.0 | NAM A2 Lite in the amp list | **[hx-stomp-nam-lite](https://github.com/nocaseguy/hx-stomp-nam-lite)** (Derek Bui's original project) |

Then convert your `.nam` captures on the **[converter page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/converter.html)**
and load them like IRs.

**Tested** means that exact file was installed and played on a unit. **Experimental** means it ran from RAM, or
was installed only with other options. Every build says **Verified** when it is byte for byte the project's build.

## How it works

1. **Drop your stock firmware file** on your device's page. It's Line 6's own file; every build starts from it, so
   no Line 6 code is ever shared.
2. **The page builds it in your browser** and checks the result byte for byte against the tested build.
3. **Install it with Line 6 Updater or Line 6 Central**, after a backup. The bootloader is never touched, so Line 6's
   normal recovery always works.

## Apps

- **[MORF-X](https://tavishrox.github.io/morf-x/)**: morph a block between five tones on an X-Y pad, live over USB.
<!-- DRAFT: only if HX-Companion goes public again (plan decision). -->
<!-- - **[HX-Companion](https://github.com/tavishrox/hx-companion)** *(experimental)*: edit presets, snapshots, blocks and IRs on POD Go, Helix and HX Effects, with the mods understood. -->

> **Unofficial and experimental.** Not affiliated with, endorsed by or supported by Line 6 or Yamaha Guitar
> Group. Installing modified firmware is at your own risk and may void your warranty. If you'd be uncomfortable
> recovering a unit, sleep on it. Read your device's recovery steps first.

## Problems and ideas

[Open an issue](../../issues/new/choose): the form asks for what's needed.

## For developers

Building from the command line, the firmware layout, research notes and tests: **[docs/](docs/README.md)**.
Every pinned build (MD5, label, feature tag) is in [builds.json](builds.json).

## Credits and licence

- **[hx-stomp-nam-lite](https://github.com/nocaseguy/hx-stomp-nam-lite)** by **Derek Bui**: the NAM kernel,
  converter, build tools and RAM loader this is built on. HX Effects port by Jerry Chuang and Scott.
- **[Neural Amp Modeler](https://www.neuralampmodeler.com)** by Steven Atkinson.
- **POD Go port and extras**: Mark Daniels (TavishRox, ToneShift).

GPL-3.0-or-later. See [LICENSE](LICENSE) and [NOTICE](NOTICE). No Line 6 firmware, code or artwork is included,
and no NAM captures.
