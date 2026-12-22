# NAM A2 Lite for the POD Go

A Neural Amp Modeler block for the **Line 6 POD Go and POD Go Wireless, firmware 2.50**. It plays
[NAM](https://www.neuralampmodeler.com) "A2 Lite" captures of real amps and pedals on the POD Go's own
DSP, as an amp block, next to everything the POD Go already does.

POD Go port by Mark Daniels (TavishRox, ToneShift).
The [HX Effects page](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/) builds the HX Effects 3.80.0 build, tested on an HX Effects
([HX Effects](#hx-effects) below).

> **Unofficial and experimental.** Not affiliated with, endorsed by or supported by Line 6 or Yamaha
> Guitar Group. Installing modified firmware is at your own risk and may void your warranty. Read
> [Install](#install) and [Recovery](#recovery) before you start.

**New to this? Follow the [step-by-step install guide](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/how-to.html)**
(every click from a stock POD Go to your first capture; also as a [PDF](web/pod-go/POD-Go-NAM-Install-Guide.pdf)).

**Status (2026-11-08):** built, tested and installed on one POD Go Wireless. Every check below passed
on that unit. It has not yet been tried on a wired POD Go, which runs the same firmware file.

---

## What it gives you

- **A NAM A2 Lite block in the amp slot.** Pick it from the amp list where **Line 6 Elektrik** used to
  be. Elektrik is the one model this build gives up; every other amp, cab, effect and IR is unchanged.
- **Your own captures.** Convert a `.nam` file, import it with POD Go Edit as an IR, and choose it with
  the block's **Model** knob. Up to 101 captures can be on the unit at once (IR slots 1 to 101).
- **Cab included.** Most captures include the speaker cab, so you turn the cab block off and use the
  freed DSP for effects: a drive before NAM, delay and reverb after it.
- **A tone stack** (Bass, Mid with adjustable frequency and width, Treble, High Cut), an **Input** knob
  to set how hard the capture is driven, and an **Output** level.
- **Captures at matching volume.** A capture whose file states its loudness plays at about the same
  level as the others. A capture whose file states the input level it was recorded at is driven at that
  level when Input is at 5.0.

## How it works (in plain terms)

The POD Go cannot load new kinds of files, but it can store IRs: short audio files that describe a
speaker cab. A NAM A2 Lite capture is small, 1,871 numbers. So:

1. **The converter** writes those numbers into an IR-sized `.wav`, in the order the DSP code needs them.
2. **POD Go Edit** imports that `.wav` into an IR slot like any other IR. It keeps the whole file.
3. **The NAM block** is new DSP code added to the POD Go's DSP program. On each audio block it reads the
   numbers from the IR slot the Model knob points at and runs the neural network on your guitar signal.

The firmware build reads your own copy of the official POD Go 2.50 firmware file and changes four parts
of it on your computer:

| Part | What changes |
|---|---|
| DSP program | The NAM code is added, and one unused DSP function slot is pointed at it. No stock DSP code is changed. |
| DSP block library | Line 6 Elektrik's processing chain is replaced by one that runs the NAM code. |
| Model list | Elektrik's entry gets NAM's name and its 11 knobs. |
| Main app | The name shown on the unit and in its browser, and the DSP cost the unit counts for the block. |

The bootloader is never touched, which is what keeps [Recovery](#recovery) possible.

## What's needed

- A POD Go or POD Go Wireless with **firmware 2.50**, and the official
  `POD_Go_v2.50.0_0x6e984472.hxf` (from [line6.com/software](https://line6.com/software/); MD5 `e0ea3e1ed32f0f353b79f6ad39631838`).
- **Line 6 Central** (Mac or Windows) and **POD Go Edit**.
- To build the firmware: Python 3.10 or newer with `numpy` (see [Building](#building)).

No Line 6 firmware is included in this project, and **built firmware must not be shared**: it contains
Line 6's code. Everyone builds their own from their own stock file.

## Converting captures

Use the **[converter page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/converter.html)**: drop in `.nam` files and download the converted files. It runs entirely in
your browser and uploads nothing. Or use the command-line tool:

```bash
python3 tools/nam2ir.py "My Capture.nam" -o "NAM My Capture.wav"
```

Both give byte-identical files, checked against captures playing on the unit.

Accepted: NAM **A2 Lite** captures trained at **48 kHz**. A `.nam` that holds several sizes (a
"slimmable" A2 file) gives its A2 Lite part. Refused, with the reason shown: other NAM sizes (Standard,
Lite, Feather, Nano, A2 Full) and captures trained at other sample rates.

Name your converted files with " NAM" at the end (the tools do this) so you can tell captures from real
IRs in POD Go Edit's IR list.

## Using it

1. **Import the `.wav`** into an empty IR slot with POD Go Edit, as you would any IR.
2. **Choose NAM A2 Lite** as the amp in a preset. It is in the amp list where Line 6 Elektrik was.
3. **Set Model to the slot.** Model value = (slot − 1) ÷ 10:

   | Slot | 1 | 2 | 4 | 10 | 11 | 50 | 101 |
   |---|---|---|---|---|---|---|---|
   | Model | 0.0 | 0.1 | 0.3 | 0.9 | 1.0 | 4.9 | 10.0 |

   An empty slot, or one holding a normal IR, keeps the block silent.
4. **Turn the cab block off** for captures that include a cab (most do: look for "CAB" in the name).
   Keep a cab or IR on for "DI" / amp-only captures.
5. **Play.** Input at 5.0 drives the capture as it was recorded; adjust to taste (each 0.1 step is 0.4 dB).

**Never point the cab/IR block at a NAM slot.** Played as an IR, a capture file is harsh noise.

### The knobs

POD Go Edit knows the block only as Line 6 Elektrik, so it shows Elektrik's knob names. The unit shows
NAM's.

| On the POD Go | In POD Go Edit | What it does |
|---|---|---|
| Input | Drive | Level into the capture, ±20 dB; 5.0 = as recorded |
| Bass | Bass | Low shelf at 100 Hz, ±12 dB |
| Mid | Mid | Peak at Mid Freq, ±12 dB |
| Treble | Treble | Peak at 2.5 kHz, ±12 dB |
| High Cut | Presence | Top-end roll-off; 10 = open |
| Output | Ch Vol | Block volume; 5.0 = unity |
| Model | Master | The IR slot to play (table above) |
| Mid Freq | Sag | Centre of the Mid knob, 150 Hz to 3 kHz |
| Q | Ripple | Width of the Mid peak: wide, medium, narrow |
| Polarity | Bias X | Inverts the phase above 5.0 |
| (unused) | Bias | Nothing |

### Capture names on the Model knob

Every NAM build includes them (on the command line, `--no-model-names` leaves them out). Model reads as the slot
and the IR's name, e.g. **18 Tweed Drive L**, instead of 1.7. Only the text changes: the
value, the sound, your presets and POD Go Edit are as before. Keep names short: the knob's space is narrow.
A value in [brackets] is under snapshot control (as on any POD Go knob): handy, since each snapshot can pick
a different capture. Save the preset after setting each snapshot's capture: the POD Go switches captures between
snapshots once the preset is saved. Under brackets the name is cut to 14 characters so the brackets fit.

### Six snapshots (experimental)

Tick **Six snapshots** on the setup page (or `--snapshots6` on the command line). Or choose **Six snapshots
only** at the top of the builder for stock 2.50 with six snapshots and nothing else: no NAM, Elektrik as it
was (`python3 podgo/snapshots6.py POD_Go_v2.50.0_0x6e984472.hxf` on the command line; MD5 e7000fe0, the same
six-snapshot code as the NAM builds).

- **Hold MODE** (top right) and the footswitches become six snapshot switches: bottom row **1 2 3**, top row
  **4 5 6** (Bank Up and Bank Down become 4 and 1). The screen shows six tiles, the LED rings follow and the
  top-right icon shows 5 and 6. Hold MODE again for the normal footswitches and banks.
- MIDI CC69 values 4 and 5 select snapshots 5 and 6.
- **Coloured tiles** (both views): each snapshot's tile takes its LED colour exactly as stomp mode shows a block
  of that colour: the deeper shade with white text when idle (as a bypassed block), the full colour with dark
  text when active (as an engaged block). Snapshots left on Auto look stock.
- **Saving:** 5 and 6 are saved inside the preset when you save on the POD Go, and survive a power-cycle. As
  with the stock snapshots, save while on each snapshot you change.

**POD Go Edit can't see 5 and 6.** The editor only knows four snapshots; the change lives in the POD Go. The
editor still connects, edits and saves normally, and saving from the editor keeps 5 and 6 (the POD Go writes
them). Anything that sends a whole preset from the computer replaces them:

| Action | 5 and 6 |
|---|---|
| Save on the POD Go, or save from POD Go Edit | kept |
| Save to another slot on the POD Go | kept |
| Copy/paste in POD Go Edit's preset list | lost |
| Export and import a .pgp | lost |
| Restore a backup | not tested: expect lost |

To copy or move a preset that uses 5 and 6, save it to the new slot on the POD Go itself. The tile and icon
images are drawn at build time from your own firmware's snapshot images (`podgo/snap6_ui.py`); the code is
`podgo/snap6/snap6.s` (committed assembled as `snap6_code.bin`). How it works: `docs/research/SNAPSHOTS_6.md`.

### Five more effects (experimental)

Tick **Five more effects** on the setup page (or `--hidden-blocks` on the command line). Five effects are already
complete in Line 6's POD Go 2.50 firmware but have no menu item; this adds them at the end of their lists. Every
stock block stays (`podgo/hidden_blocks.py`).

| Menu | Added |
|---|---|
| Distortion | Vital Dist (Gain, Filter, Level, Clipping, Octave), Vital Boost (Boost) |
| Delay | Cosmos Echo (16 knobs) |
| Reverb | Nonlinear (19 knobs), Dynamic Bloom (11 knobs) |

- They take the preset IDs of five Send/Return blocks the POD Go never offers in its menus (213, 214, 195, 196,
  217). Their DSP costs are the HX Stomp's plus 15%.
- **POD Go Edit doesn't know these five models.** Edit and save presets that use them on the POD Go, or with the
  HX-Companion 0.9.12 or later.
- Tested from RAM on a POD Go Wireless (with six snapshots and the ToneShift Edition): all five play, every
  knob works, presets keep them, and the stock blocks, Legacy ones included, still work.

### DSP use

NAM takes about **28%** of the POD Go's DSP (measured on the unit). The unit counts it as **2,850** of
its 9,000-unit budget, so it refuses presets that would not run, as it does for stock blocks. Drive +
NAM + delay + reverb fits easily; the heaviest preset the unit would accept around NAM played without a
crackle. POD Go Edit's DSP meter still shows Elektrik's figure (18.25) for the block; the unit's own
check is the one that counts.

## Freeing the fixed blocks

The POD Go's "fixed" blocks (volume, wah, FX loop, amp, cab, EQ) are only what stock presets contain. An edited
preset can leave any of them out, and the DSP they held goes to effects. Measured on firmware 2.50:

| Rule | Limit |
|---|---|
| Amp, cab or IR, fixed EQ, FX loop | one of each at most (two of any are refused) |
| Other effects (wah and volume count as ordinary effects) | up to 7 |
| DSP | blocks totalling about 8,000 cost units |

A preset over a limit is dropped whole by the unit. Leaving out volume, wah, FX loop, cab and fixed EQ frees
about 1,236 units. Five EQs (Simple EQ, Low and High Cut, Low/High Shelf, Tilt, 10 Band Graphic) are ordinary
effects already, in the EQ category of any empty block, so several can be used at once.

### Templates

Import with POD Go Edit (they overwrite the slot you import into):

| Template | Chain | DSP |
|---|---|---|
| [NAM Blank](templates/NAM%20Blank.pgp) | Volume, NAM; 9 empty blocks | 3,000 |
| [NAM Essentials](templates/NAM%20Essentials.pgp) | Volume, Wah, Minotaur, NAM, Simple Delay, Plate | 5,411 |
| [NAM Full Board](templates/NAM%20Full%20Board.pgp) | Volume, Deluxe Comp, Minotaur, NAM, Simple EQ, Chorus, Vintage Digital, Hall | 6,725 |
| [NAM No FX Loop](templates/NAM%20No%20FX%20Loop.pgp) | Stock layout without the FX loop: Wah, Volume, NAM, Cab (4x12 Cali V30), EQ (off); 5 empty blocks | 4,236 |
| [NAM No FX Loop or Cab](templates/NAM%20No%20FX%20Loop%20or%20Cab.pgp) | Stock layout without the FX loop or cab: Wah, Volume, NAM, EQ (off); 6 empty blocks | 3,636 |
| [NAM FX Loop](templates/NAM%20FX%20Loop.pgp) | Volume, Wah, NAM, FX Loop (off, footswitch 1); no cab or fixed EQ; 6 empty blocks | 3,536 |

NAM is on IR slot 4 (Model 0.3): set Model to your capture's slot. The expression pedal runs volume, with the
wah on the toe switch. Use **NAM No FX Loop** for amp-only captures (no cab in the capture), the others
for full-rig captures. `podgo/make_templates.py` makes your own from any POD Go Edit export.

### In HX-Companion

[HX-Companion](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/companion.html) does all of this on screen: click a
block and its × to take it out, click a gap to add any model, fixed kinds included. It checks the limits above first.

### The block helper

Once a fixed block is removed, neither the POD Go nor POD Go Edit offers Amp, Cab/IR or Send/Return on an
empty block. `podgo/blocks.py` puts any model into any empty block of the preset on the unit, over USB
(quit POD Go Edit first; press SAVE on the POD Go to keep the change):

```bash
python3 podgo/blocks.py status                    # blocks, effect count, DSP use
python3 podgo/blocks.py list cab 4x12             # amp | cab | ir | loop | eq | fx, and a word to filter
python3 podgo/blocks.py add "4x12 Greenback25"     # the modern cab (250 units); "add ir NAME" for the legacy one
python3 podgo/blocks.py add "Mono FX Loop" --at 5
python3 podgo/blocks.py remove 5
```

It checks the one-of-each rule first; a change the unit still refuses is undone. Each change keeps the preset
before it in `build/blocks_undo/` (`blocks.py restore FILE`).

## Your own boot screen

**ToneShift Edition**: tick *ToneShift Edition* on the setup page, or build with `--edition`.
ToneShift's lettering ([art/nam-a2-edition](art/nam-a2-edition/), CC BY 4.0) is drawn over your own POD Go's
boot screen; the repository holds only the lettering.


The splash screen with the Line 6 logo is a 480 x 272 app graphic (two of them: POD Go and POD Go Wireless).
`podgo/splash.py preview IMAGE OUT.png` shows what an image will look like on the unit (fitted to the screen,
16-bit colour), and the build takes it:

```bash
.venv/bin/python podgo/build_podgo.py POD_Go_v2.50.0_0x6e984472.hxf --splash wired.png --splash-wireless wireless.png
```

The unit writes "Firmware 2.50.0" over the bottom of the image. The bootloader's own brief red frame before
it is not changed. A build with an image based on Line 6's artwork is for your own unit only.

## Install

1. Turn the POD Go off and on, so it is running its installed firmware.
2. **Back up** with POD Go Edit (presets and IRs). Quit POD Go Edit.
3. Open **Line 6 Central**, choose your POD Go, install from a local file, and pick the built `.hxf`.
4. Don't unplug or power off until the update has finished and the unit has restarted.

Presets and IRs stay on the unit.

### Try it first without installing

The setup page's **Run from RAM** (Chrome or Edge, after a build) runs the new firmware from the POD Go's
memory for one session, installing nothing; a power-cycle brings back the installed firmware. Build from the
stock 2.50 file as always; if your POD Go already runs a NAM build, tick the box and choose the exact .hxf
you installed, so the run checks the unit against it. Tried on a POD Go Wireless with the ToneShift Edition
(names) installed. From the command line, `tools/hxf_ram.py` does the same. This is how every build was tested. See
[RAM_RUN.md](RAM_RUN.md) and the POD Go notes in `docs/PODGO_PORT_MAP.md`; the POD Go needs its own
loader, `tools/ramboot/firmware-ramboot-podgo.dfu` (`make podgo` in `src/ramboot`).

## Recovery

If the unit stops at the splash screen or an update fails:

1. Turn the POD Go off.
2. Hold **Page >** and turn it on: update mode.
3. In Line 6 Central, install the stock `POD_Go_v2.50.0_0x6e984472.hxf` from a local file.

On the HX Effects: hold **>** (the right arrow) at power-on instead, and install the stock
`HX_Effects_v3.80.0_0xd97239907.hxf`.

## Building

The easy way: the [setup page](https://tavishrox.github.io/pod-go-nam-lite/web/pod-go/#build) builds it in your browser
(Pyodide running these same tools; nothing is uploaded) and compares the result with the tested build. The
command line does the same, plus a run of the NAM code in a SHARC simulator:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python podgo/build_podgo.py POD_Go_v2.50.0_0x6e984472.hxf
```

It checks your file's MD5, builds the NAM code and runs it in a SHARC simulator against a reference
(bit for bit, including the 32-sample call test), then writes `build/PG250_NAM-NAMES.hxf`: `PG250_` and the features joined by `-` in the order `NAM`, `ED` (ToneShift Edition),
`NAMES` (on unless `--no-model-names`), `6SNAP`, `FX5`; for example `PG250_NAM-ED-NAMES-6SNAP-FX5.hxf`. Six snapshots only
writes `PG250_6SNAP.hxf`.
Every build carries the feature tag HX-Companion reads in its version string (`v2.01-19-g6e98f` plus two hex digits
of feature bits); every pinned MD5 is in [builds.json](builds.json).
`--donor plexi` builds the earlier variant that replaces Brit Plexi Brt instead of Elektrik.

### Every build

All 17 POD Go builds, from [builds.json](builds.json) (the source of truth). The setup page makes the ones with
capture names and `PG250_6SNAP.hxf`; the rest need `--no-model-names` on the command line. Labels: **tested**, that
exact file installed and played on a POD Go; **experimental**, run from RAM or only another combination installed.
Install every one as in [Install](#install); [Recovery](#recovery) is the same for all.

| File | Adds | Command | Label | Feature tag | MD5 |
|---|---|---|---|---|---|
| `PG250_NAM.hxf` | NAM A2 Lite | `podgo/build_podgo.py --no-model-names` | tested | `v2.01-19-g6e98f01` | `45f2b8ba63c325d101ce100b5faa2313` |
| `PG250_NAM-ED.hxf` | NAM A2 Lite, ToneShift Edition boot screen | `podgo/build_podgo.py --edition --no-model-names` | tested | `v2.01-19-g6e98f81` | `97e5bd337fbbfa1b37839c7ecc63dd13` |
| `PG250_NAM-NAMES.hxf` | NAM A2 Lite, capture names on the Model knob | `podgo/build_podgo.py` | tested | `v2.01-19-g6e98f41` | `69b2fb668f950322710a5ec56acd10dc` |
| `PG250_NAM-ED-NAMES.hxf` | NAM A2 Lite, ToneShift Edition boot screen, capture names on the Model knob | `podgo/build_podgo.py --edition` | tested | `v2.01-19-g6e98fc1` | `d49085a90cf480ba2338cef33bf64890` |
| `PG250_NAM-6SNAP.hxf` | NAM A2 Lite, six snapshots and hybrid mode | `podgo/build_podgo.py --snapshots6 --no-model-names` | experimental | `v2.01-19-g6e98f21` | `c5e9b06fd573e1c3c74c04cecc11652f` |
| `PG250_NAM-ED-6SNAP.hxf` | NAM A2 Lite, ToneShift Edition boot screen, six snapshots and hybrid mode | `podgo/build_podgo.py --edition --snapshots6 --no-model-names` | experimental | `v2.01-19-g6e98fa1` | `68f5aea88374faf331fd18eff4d1b50a` |
| `PG250_NAM-NAMES-6SNAP.hxf` | NAM A2 Lite, capture names on the Model knob, six snapshots and hybrid mode | `podgo/build_podgo.py --snapshots6` | experimental | `v2.01-19-g6e98f61` | `4a6380767b441211605b3e7cd0bb6d6f` |
| `PG250_NAM-ED-NAMES-6SNAP.hxf` | NAM A2 Lite, ToneShift Edition boot screen, capture names on the Model knob, six snapshots and hybrid mode | `podgo/build_podgo.py --edition --snapshots6` | tested | `v2.01-19-g6e98fe1` | `79310b77a1ee0eb590b718ca8982d5b4` |
| `PG250_6SNAP.hxf` | six snapshots and hybrid mode | `podgo/snapshots6.py` | experimental | `v2.01-19-g6e98f20` | `e7000fe0b8a92e862488f0b347787b41` |
| `PG250_NAM-FX5.hxf` | NAM A2 Lite, five more effects | `podgo/build_podgo.py --hidden-blocks --no-model-names` | experimental | `v2.01-19-g6e98f11` | `fc097cf8215e95fdf92208372c418c9b` |
| `PG250_NAM-6SNAP-FX5.hxf` | NAM A2 Lite, six snapshots and hybrid mode, five more effects | `podgo/build_podgo.py --snapshots6 --hidden-blocks --no-model-names` | experimental | `v2.01-19-g6e98f31` | `700603836e867a0f8eca2fbc8210529a` |
| `PG250_NAM-NAMES-FX5.hxf` | NAM A2 Lite, capture names on the Model knob, five more effects | `podgo/build_podgo.py --hidden-blocks` | experimental | `v2.01-19-g6e98f51` | `3f840e93cfc045fb937d839089df5961` |
| `PG250_NAM-NAMES-6SNAP-FX5.hxf` | NAM A2 Lite, capture names on the Model knob, six snapshots and hybrid mode, five more effects | `podgo/build_podgo.py --snapshots6 --hidden-blocks` | experimental | `v2.01-19-g6e98f71` | `d69c184594e485f58524f5a191fd68a6` |
| `PG250_NAM-ED-FX5.hxf` | NAM A2 Lite, ToneShift Edition boot screen, five more effects | `podgo/build_podgo.py --edition --hidden-blocks --no-model-names` | experimental | `v2.01-19-g6e98f91` | `074c3cd49276e174b719cfc178329c8a` |
| `PG250_NAM-ED-6SNAP-FX5.hxf` | NAM A2 Lite, ToneShift Edition boot screen, six snapshots and hybrid mode, five more effects | `podgo/build_podgo.py --edition --snapshots6 --hidden-blocks --no-model-names` | experimental | `v2.01-19-g6e98fb1` | `b08a653241aa6c119d3f057c726af798` |
| `PG250_NAM-ED-NAMES-FX5.hxf` | NAM A2 Lite, ToneShift Edition boot screen, capture names on the Model knob, five more effects | `podgo/build_podgo.py --edition --hidden-blocks` | experimental | `v2.01-19-g6e98fd1` | `e8e2480682278058867734b249fe2f68` |
| `PG250_NAM-ED-NAMES-6SNAP-FX5.hxf` | NAM A2 Lite, ToneShift Edition boot screen, capture names on the Model knob, six snapshots and hybrid mode, five more effects | `podgo/build_podgo.py --edition --snapshots6 --hidden-blocks` | experimental | `v2.01-19-g6e98ff1` | `9aa41c86f386fb9e71e4dce7d72e8b05` |

## Tested on the unit

| Check | Result |
|---|---|
| Sound | Recorded over USB and compared with the capture run offline on the same dry signal: matches. A capture cut to 1,024 samples would not (so POD Go Edit stores the whole file). |
| Names | NAM A2 Lite in the browser and on the block, NAM knob names on the unit |
| Presets | All 128 user presets selected in turn, NAM loaded after each: its output never moved (largest change 3×10⁻¹⁰) |
| DSP | NAM measured at 28.3% (median) of the 393.2 MHz DSP; heaviest admitted preset plays clean |
| Install | Installed with Line 6 Updater; presets intact, NAM loads and plays |
| Six snapshots | Installed: six-snapshot screen, LEDs, switches, MIDI, save and reload, power-cycle; POD Go Edit opens and saves. Coloured tiles and the return of snapshot 4 from RAM |
| Five more effects | From RAM: all five play, knobs work, presets keep them; stock blocks unchanged. Not yet installed |

## HX Effects

The [HX Effects page](https://tavishrox.github.io/pod-go-nam-lite/web/hx-effects/) builds the HX Effects 3.80.0 build
(`build.py`, `tools/effects.py`) from your own stock
`HX_Effects_v3.80.0_0xd97239907.hxf` (MD5 `7c2ebdf1bffb6bcc5f89dda97f91e40c`), always with the feature tag
HX-Companion reads (`tools/hxfx_tag.py`; `d972f` plus feature bits). Ticked, the Helix amps, preamps and classic
cabs option adds those as well, from Line 6's own `HX_Stomp_v3.80.0_0x103966115.hxf`
(`tools/hx_effects_amps.py`). The page checks the result against the pins in [builds.json](builds.json); the
command line gives the same bytes:

```bash
python3 build.py HX_Effects_v3.80.0_0xd97239907.hxf --tag
python3 build.py HX_Effects_v3.80.0_0xd97239907.hxf --amps HX_Stomp_v3.80.0_0x103966115.hxf
```

With no option, `build.py` makes the untagged build (MD5 `2efb98791581b67116ba82c5ecd30ea2`), the one first
installed.

| File | Adds | Command | Label | Feature tag | MD5 |
|---|---|---|---|---|---|
| `HXE380_NAM.hxf` | NAM A2 Lite and the feature tag | `build.py HX_Effects_v3.80.0_0xd97239907.hxf --tag` | experimental | `d972f01` | `253abc7aca603743f490030a2a24d533` |
| `HXE380_NAM-AMP-PRE-CAB.hxf` | NAM A2 Lite, Helix amps and preamps, the 41 classic cabs, and the feature tag | `build.py HX_Effects_v3.80.0_0xd97239907.hxf --amps HX_Stomp_v3.80.0_0x103966115.hxf` | experimental | `d972f0f` | `86ad250a60954aee2c38c4b5748ed511` |
| `HX_Effects_v3.80.0_NAM_A2_Lite.hxf` | NAM A2 Lite, no feature tag (HX-Companion sees stock firmware) | `build.py HX_Effects_v3.80.0_0xd97239907.hxf (no option)` | tested | `d972399` | `2efb98791581b67116ba82c5ecd30ea2` |

The installed amps image (`d972f07`, built outside the repository before the preamp bit existed) and the
research builds with extra effects are in [builds.json](builds.json) but are not offered here.

- **Tested:** installed with Line 6 Updater on an HX Effects and played (2026-11-16): NAM plays, Model switches
  captures, presets with NAM save and reopen from HX Edit. The first run of this build on an HX Effects.
- **Where:** Distortion > Mono, in Xenomorph Fuzz Mono's place (presets that used it open NAM). HX Edit shows the
  block as "Xenomorph Fuzz". Up to three NAM blocks a preset; DSP use not measured on this unit.
- **Captures:** the same `.wav` files as the POD Go, imported as User IRs in HX Edit.
- **Helix amps, preamps and classic cabs** *(experimental)*: the HX Stomp's 111 amps and its preamps under
  Wah > Amps + Preamps (up to three amps a preset), and the 41 classic cabs under EQ > Cabs. Installed with Line 6
  Central on an HX Effects and played (2026-12-20).
- **No run from RAM** (no RAM loader for this unit yet). Recovery: hold **>** at power-on, then install the stock
  file with Line 6 Central.

Notes and the plan: [docs/research/HX_EFFECTS_NAM.md](docs/research/HX_EFFECTS_NAM.md).

## Known limits

- **One NAM block per preset**: the POD Go has one amp block.
- **POD Go Edit** shows the block as Line 6 Elektrik with Elektrik's knob names and DSP figure.
- **Six snapshots** (option): POD Go Edit shows four; copying a preset in the editor, .pgp files and backups
  drop 5 and 6.
- **Five more effects** (option): POD Go Edit doesn't know the five models (HX-Companion 0.9.12 does).
- **Input calibration** uses 11.5 dBu at full scale, the Helix family's figure; the POD Go measured
  11.44 dBu, the same. If a drive capture still feels off, adjust Input.
- **Firmware 2.50 only.** Another firmware version needs the build updated.

## What was different from the HX Stomp

For anyone porting further, the full log is `docs/PODGO_PORT_MAP.md`. In short:

- **Block size.** The POD Go calls amp blocks with 32 samples; the Stomp with 16. A 16-sample kernel
  processed half of each buffer and let the dry signal through the other half. A small wrapper now
  runs the kernel on each half.
- **DSP clock.** 393.216 MHz, not 450 MHz.
- **Memory.** Growing the DSP's graph buffer or adding a model or block library entry hangs the POD Go,
  so NAM replaces an existing model in place and uses fixed external memory.
- **Same protocols.** The DFU route, the RAM loader (with an eMMC timing fix) and HX Edit's control
  protocol all work on the POD Go.

## Credits and licence

- POD Go port: this project, copyright (C) 2026 Mark Daniels (TavishRox, ToneShift), GPL-3.0-or-later.

GPL-3.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
