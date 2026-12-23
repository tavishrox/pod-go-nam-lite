# Changelog

Major changes, newest first. The repository has no version numbers, so each entry is dated and names its commit. Status labels follow the README: "ran on" means a person ran that build on that unit.


## 2026-12-23: HX Stomp and Stomp XL setup page is back

- **[HX Stomp page](web/hx-stomp/)**: builds NAM A2 Lite for the HX Stomp or HX Stomp XL 3.80.0 in the browser, from your own
  stock file, and can run it from RAM first. The page was removed on 2026-11-11; `build.py` never lost the two units, and
  the firmware is unchanged: Derek Bui's build, byte for byte.
- One browser builder for every unit: the page uses `web/pod-go/firmware-worker.js`, which reads the Stomp steps from
  `build.py` and the pins from `builds.json`.
- Derek Bui's project ran the HX Stomp file on a real Stomp, from RAM. This project hasn't run it on a Stomp, and nobody has
  reported this build on an XL. Reports are welcome.

## 2026-12-22: HX Stomp test version 0.1.0 (look-only, testers wanted)

- A separate app, HX-Companion Stomp Test, connects to an HX Stomp or Stomp XL and shows its presets, blocks, snapshots
  and footswitches. It writes nothing: only reading, preset names and picking a preset or snapshot can reach the pedal.
- Copy test report gathers the device type, firmware, layout and block numbers for a GitHub issue; no preset names.
- Checked with 122 real Stomp presets and a pretend pedal. Not tried on a real Stomp or Stomp XL yet, nor the Windows
  version on a PC. The normal HX-Companion is unchanged.

## 2026-12-22: HX-Companion 1.0.8 (tells you about new versions)

- **Settings > Updates**: the app asks GitHub for the newest HX-Companion release once a day when it opens (a switch
  turns that off), or when you click Check for updates. If there is one, an Update button shows at the top and Get opens
  its download page. Nothing about you, your unit or your presets is sent, and nothing installs by itself.
- The built-in guide now says that the POD Go's fixed blocks (amp, cab, preset EQ, FX loop, wah, volume) can be
  removed and added back, and what the limits are. The app could already do this.
- **Site**: an HX Stomp card asking for testers. The MORF-X app is tested on the HX Stomp but not the XL, and
  HX-Companion 1.0.8 doesn't connect to either.
- Checked with automated tests and in the running app against GitHub's real list, a made-up newer version, and no
  connection. Nothing changes in how the app talks to a unit.

## 2026-12-22: HX-Companion 1.0.7 (save to any preset on the HX Effects)

- On the HX Effects, knob and block changes, Paste and Save to device now work on any preset, 01A to 32D. Until now
  they were limited to 23A while saving was being tested. Swap, Rename, Duplicate and Delete are still off there.
- Pasting on the HX Effects now always keeps a copy of what was in the slot, also when it is called New Preset: the
  unit gives that name to presets that can have blocks in them.
- Checked on the owner's HX Effects (writes to 22D and 23B, both backed up first, no errors), and with a self-test
  against a pretend unit. Nothing changes for the POD Go or the Helix.

## 2026-12-21: HX-Companion 1.0.6 (is my capture calibrated?)

- The NAM block now shows whether its capture is calibrated, under the capture picker: the level the capture was
  made at (its `input_level_dbu`), read once from the IR slot on the unit. Calibrated captures: Input 5.0 hits the
  model as hard as the capture's own rig hit the amp. Captures without a level: set Input by ear. The IRs window
  shows the same for a picked slot.
- Checked on the owner's POD Go: 42 IRs read; 39 calibrated (8.0 and 15.0 dBu), 3 without a level.

## 2026-12-21: HX-Companion 1.0.5 (snapshots 5 and 6 follow the POD Go)

- Snapshots 5 and 6 now follow the POD Go. The POD Go's "which snapshot is playing" reply stops at 4, even on the
  six-snapshot firmware, so after a switch to 5 or 6 the app thought the unit was on 4 and opened presets on 4. When
  that reply says 4 and the preset has six snapshots, the app now goes by the preset the unit sends, which is right.
- Checked on the owner's POD Go: picking 5 and 6 in the app switches the unit, and reopening a preset opens on the
  snapshot playing. Switching with the pedal's own footswitch wasn't tested.

## 2026-12-21: HX-Companion 1.0.4 (steadier connection, copy on the HX Effects)

- Stays connected when the unit is briefly busy: it asks the unit up to three times (about 20 s) before giving up,
  and after any IR change it waits for the unit to answer before sending anything else. Seen on the HX Effects: a
  preset load straight after IR deletes got no answer, and the app disconnected.
- Copy works on the HX Effects (it only reads). Paste there goes to 23A only for now; other slots say why.
- The loaded preset can be copied even when it is called New Preset.
- Known issue: Move in the IRs window doesn't work for the owner yet; use Add and Delete for now.

## 2026-12-21: HX-Companion 1.0.3 (IRs, copy and paste, firmware flags)

- **IRs on your unit** (POD Go and HX Effects): an IRs… window lists all 128 slots. Add .wav IRs (any sample rate,
  converted) or .nam captures, rename, move to a free slot or delete. A move reads the IR back and checks it before
  writing anything. NAM blocks pick captures by slot number, so the app warns before moving or deleting one.
- **POD Go IR block**: IR 1024 is in the model browser; its IR is picked by name, and it follows the IR if it moves.
- **Copy and paste presets**: no more paste mode. Right-click a preset to copy it, right-click a slot (or use the
  Paste button, or Cmd/Ctrl+C and V) to paste. Fewer USB round trips per paste. After a swap the editor shows the
  slot the unit ends on.
- **POD Go firmware flags**: on connect, and above the preset list, every mod in the build tag is shown (NAM, the
  five extra effects, six snapshots, capture names, Edition).
- Checked on the owner's POD Go and HX Effects (IR add, rename, read-back, move and delete in free slots; IR block
  sent live), and with self-tests against a pretend unit.
- HX-Companion page: new HX Effects screenshots.

## 2026-12-21: HX-Companion 1.0.2 (tidier blocks)

- **Tidier signal flow**: block tiles drop the on/off dots and the NAM label; NAM blocks show the TONE3000 mark
  only, centred above the tile.
- **Block names wrap** within their column, in every theme and text size.
- Checked by the owner on the app.

## 2026-12-21: HX-Companion 1.0.1 (MORF-X point names)

- **Name your MORF-X points**: double-click a point's name on the pad, docked or popped out, and type. Enter saves,
  Esc cancels. Renaming alone keeps Line 6's knobs; clearing the name or Restore brings the original back.
- **Save to MORF-X** has a Point name field, filled with the picked point's name. Favourites keep your names.
- **Enter saves** in the Save to MORF-X and ★ Save as favourite dialogs.
- Self-tested on POD Go, Helix and HX Effects presets, and checked by the owner on the app.

## 2026-12-20: HX-Companion 1.0.0, HX Effects amps, feature tags, short build names

- **HX-Companion 1.0.0** (was POD Go Companion): one editor for the POD Go, the HX Effects and the Helix. New look;
  opens on a plain "Connect your unit" screen. Settings, favourites, backups and the TONE3000 sign-in stay where
  POD Go Companion kept them.
- **MORF-X always in view**, sized to the window. **Save to MORF-X…** keeps a block's knobs on one of the pad's five
  points, in this preset only; **This preset / Originals** and **Restore…** bring back Line 6's tones at any time.
  **MORF-X favourites** keep a whole five-point set on your computer (never on the unit), for any block of that
  model, from the block card or the Models list. Tested on POD Go, Helix and HX Effects preset files.
- **HX Effects: Helix amps, preamps and cabs** (`build.py --amps`, a tick box on the HX Effects page): installed and
  played on an HX Effects. Experimental.
- **Feature tags**: every new build says what it adds in its version string (POD Go `v2.01-19-g6e98f` + 2 hex
  digits, HX Effects `d972f` + 2), so HX-Companion knows your firmware. The POD Go tag was proven from RAM on a POD
  Go Wireless. All 17 POD Go pins changed (only the tag and its CRCs differ; the old MD5s are kept in builds.json).
- **Short build names**: `PG250_` and `HXE380_` then the features, e.g. `PG250_NAM-ED-NAMES-6SNAP-FX5.hxf`.
- **Site**: one menu on every page with a Home button, a new HX-Companion page with a MORF-X demo, the HX Stomp card
  removed, every build listed in the guide, and Line 6 Central for installing on every system.

- **Five more effects:** on a POD Go running the "Five more effects" firmware option, the Companion offers Vital
  Dist, Vital Boost, Cosmos Echo, Nonlinear and Dynamic Bloom, with their knobs, list settings and DSP cost. It
  checks the connected unit's firmware first; elsewhere they are greyed, and presets using them aren't sent to a
  unit that can't play them. Ran on a POD Go Wireless: each added, changed live, saved and reloaded identical.
- The MORF-X pad has Line 6's Focus tones for Cosmos Echo.
- **Snapshot on/off saves in every snapshot** (0.9.10): the app tracked the wrong snapshot as the playing one, so
  an on/off or SNAP change in snapshots 2 to 4 could be undone by Save to POD Go. Fixed; checked on a POD Go Wireless.
- Save to POD Go keeps the selected block and snapshot.

## 2026-12-16: Five more effects (POD Go option)

- **Five more effects** (`--hidden-blocks`, a tick box on the setup page; `podgo/hidden_blocks.py`): Vital Dist and
  Vital Boost (Distortion), Cosmos Echo (Delay), Nonlinear and Dynamic Bloom (Reverb). They are complete in the
  stock POD Go 2.50 firmware but have no menu item; this adds them at the end of their lists and keeps every stock
  block. Entry 0 only, no code changes. Ran from RAM on a POD Go Wireless: all five play, presets keep them, and
  the stock blocks still work. POD Go Edit doesn't know the five models. Experimental.

## 2026-12-13: POD Go Companion 0.9.9 (bug fixes)

- **Remove 5 and 6** takes a preset back to four snapshots, with snapshots 1 to 4 unchanged, including when the
  six-snapshot firmware has moved snapshot 4 into its store; hybrid switches set to 5 or 6 become stomps. Tested
  on a POD Go Wireless (0.9.8).
- No cut-off "6-snap" tag on the snapshots; the live bar is gone (the top bar names the live slot); the
  six-snapshot firmware note moved to the start screen; On/off grid sits with the signal chain.
- Lost USB connections are logged with their reason in `connection.log` in the app's data folder.

## 2026-12-13: POD Go Companion 0.9.7 (bug fixes)

- A wah added to an empty block (also after removing one) goes on EXP 1 and the toe switch, as in the POD Go's
  own presets, and starts off next to a volume pedal so the toe switch swaps them; a volume pedal goes on EXP 2.
  Before, it came back with no pedal or toe switch. Checked on a POD Go Wireless.
- Text size no longer squeezes the layout: it grows only as far as the window has room for, chain names don't
  break mid-word, and the Settings sections no longer overlap (0.9.6, released with 0.9.7).

## 2026-12-13: POD Go Companion 0.9.3 to 0.9.5

- **Frozen snapshot switching fixed.** A preset keeps a count of its controller assignments (pedals and snapshot
  knobs) and expects them at the top of each snapshot's list. Companion 0.9.2 could leave that out of step when a
  wah lost its pedal, and the first snapshot change then stopped footswitch snapshot switching in every preset
  until a restart (stock 2.50 firmware too; tested on a POD Go Wireless). 0.9.3 kept wahs on their pedals; 0.9.4
  keeps the count and lists in step on every save, and flags presets that are out of step when opened.
- **Preset list:** paste in one click (Copy, then click the slot), and **Delete**, which makes a slot a free
  "New Preset" again after backing it up (0.9.5).
- **Steady layout:** the window no longer shrinks per preset; bigger text, and Settings > Text size (0.9.4, 0.9.5).
- Downloads: the Releases page; the Companion page links to the latest.

## 2026-12-10: The pages split by device

- A start page at the site's root (it used to redirect to the POD Go page) with three cards: POD Go, HX Effects
  and MORF-X (its own site).
- The POD Go pages (Firmware, Guide, Converter, Companion) share a tab bar under the menu. Their addresses are
  unchanged.
- The HX Effects build has its own page, `web/hx-effects/`, with its own builder (the same
  `web/pod-go/firmware-worker.js`, unchanged), install steps and recovery. The HX Effects option, notes and
  recovery text moved there from the POD Go setup page and guide.

## 2026-12-13: Capture names under snapshot control; a capture per snapshot

- The Model knob's names no longer show stray characters when Model is under snapshot control ("[11 65
  PrinceVerb]((" before): the name stops at 14 characters, so the unit's brackets fit
  (`tools/arm/model_names_cave.s`, two bytes in `podgo/model_names.py`). Ran from RAM on a POD Go Wireless.
- Each snapshot can play its own capture: put Model under snapshot control (it always could be) and save the
  preset; the POD Go switches captures between snapshots once the preset is saved. Tested on the unit with the
  POD Go Companion's new SNAP button on the capture menu.
- New pinned MD5s for the builds with names: `82c4cb95` (names), `5d1d4ffa` (Edition and names), `ace8e003`
  (six snapshots and names), `bf170727` (Edition, names and six snapshots: the one RAM-run). Builds without
  names are unchanged.

## 2026-12-10: Hybrid mode, capture names always on, POD Go Companion

- **Hybrid mode** joins six snapshots (`podgo/snap6/snap6.s`, `podgo/snapshots6.py`): in stomp footswitch mode,
  hold MODE and the bottom row (▼ A B) selects snapshots 1 2 3 while the top row stays stomps, with snapshot tiles
  and LED colours and no stomp-tile flash. Per-preset layouts: any of the six switches can be a stomp or snapshot
  1–6, saved in the preset's six-snapshot store (set from POD Go Companion). The setup page's option is now
  **Six snapshots and hybrid mode**; "Six snapshots only" carries it too.
- The NAM build's Model knob always shows the capture's slot and name (`--no-model-names` turns it off); the
  setup page no longer offers it as an option.
- New pinned MD5s for every six-snapshot build: `284b022c` (Edition and names: installed and played on a POD Go
  Wireless), `f3574eef` (names), `b90cd818` (Edition), `5bf33f8f` (neither), `8b430a28` (six only). The plain NAM
  builds are unchanged.
- POD Go Companion 0.9.0 for Mac (early test) is on the Releases page; `web/pod-go/companion.html` is its page.


## 2026-11-16: HX Effects on the setup page

- The setup page's builder has a third option, **HX Effects: NAM A2 Lite**: upstream's HX Effects 3.80.0 build
  (`build.py`, `tools/effects.py`), built in the browser from the user's stock `HX_Effects_v3.80.0_0xd97239907.hxf`
  and verified against upstream's pinned MD5 `2efb9879…` (`web/pod-go/firmware-worker.js`, `buildHxfx`;
  `tests/test_podgo_build.py` keeps the values equal to `build.py`). Installed and played on an HX Effects: the
  first run of this build on that unit. No RAM run on the HX Effects.
- A "Now including HX Effects, fully tested" badge and the HX Effects in the eyebrow line; HX Effects recovery
  (hold > at power-on) on the setup page, in the guide, `README.md` and `POD_GO.md`.
- `docs/research/HX_EFFECTS_NAM.md`: what upstream provides, the firmware file, where the block goes, risks,
  the test, and a first look at six snapshots on the HX Effects.

## 2026-11-16: Neon theme for the pages

- The setup, converter and guide pages use the ToneShift neon theme (`web/pod-go/neon.css`): night background,
  pink and cyan, poster headings, a nav bar. Printing stays plain and light; the guide PDF is reprinted from it.
- The NAM No FX Loop template costs 4,236 units, not 3,886: its legacy 4x12 Cali V30 cab is 600, not 250.
  The figure is corrected on the setup page, in `POD_GO.md` and in `podgo/make_templates.py`; the file is unchanged.

## 2026-11-15: POD Go six snapshots (experimental)

- `--snapshots6` (a tick box on the setup page): hold MODE for six snapshots on the footswitches (bottom row
  1 2 3, top row 4 5 6, Bank Up/Down as 4 and 1), six tiles on screen, LEDs and the top-right icon; 5 and 6
  saved inside the preset; MIDI CC69 values 4 and 5. POD Go Edit sees four: editor copy/paste, .pgp files and
  backups drop 5 and 6 (`POD_GO.md` "Six snapshots").
- `podgo/snapshots6.py`, `podgo/snap6/snap6.s` (committed assembled: `snap6_code.bin`, `snap6_syms.json`), and
  `podgo/snap6_ui.py`, which draws the tiles and icons from the user's own firmware at build time: no Line 6
  artwork in the repository. Notes: `docs/research/SNAPSHOTS_6.md`.
- Installed on a POD Go Wireless (ToneShift Edition with names and six snapshots): six-snapshot screen, LEDs,
  switches, MIDI, save and reload, and a power-cycle all passed.
- Companion-app access (for a coming WebUSB page): an editor read (command 0x16) sent with the parameters
  {0x7a: 1} carries snapshots 5 and 6 (key 14, as saved); POD Go Edit sends none, so its reads stay stock. A
  preset sent back with set edit buffer (0x15) puts them back. Ran on a POD Go Wireless from RAM: read with and
  without the marker, snapshot 5 renamed from the computer and shown on the unit (`podgo/snap6/app_probe.py`).
  MD5s 61c901e7 (Elektrik), d66c946d (Edition), 2326e4d5 (names), 0a9d63e4 (Edition and names).
- **Coloured snapshot tiles** (four and six snapshots): a tile takes its snapshot's LED colour from Line 6's own
  stomp tile images, exactly as stomp mode shows a block of that colour: the deeper shade with white text and a
  white camera when idle (as a bypassed block), the full colour with dark text when active (as an engaged
  block); Auto stays stock. The tiles are drawn as the screen reads them from
  the badges and a colour table (`podgo/snap6_ui.py`, `snap6.s` `ff_tile`), so the six-snapshot images went from
  243 KB to 38 KB. Leaving six-snapshot mode puts snapshot 4 back in the fourth slot (unless that slot is
  playing), so the four-snapshot view's 4 shows snapshot 4. Ran on a POD Go Wireless from RAM; MD5s 07c56e5a
  (Elektrik), 3011fce6 (Edition), 8ec7f3f0 (names), 22d63d13 (Edition and names), e96852fe (six only).
- **Six snapshots only**: a choice at the top of the builder (or `podgo/snapshots6.py` alone) for stock 2.50 with
  six snapshots and nothing else, MD5 d4fde819 (the same six-snapshot code as the builds above).
- Setup page: hidden boxes now hide (the boot-screen preview showed even when its option was off).
- Shorter firmware file names: `POD_Go_v2.50.0_NAM.hxf`, `_NAM_TS` for the ToneShift Edition, then `_Names` and
  `_6Snap` for those options; `POD_Go_v2.50.0_6Snap.hxf` for six snapshots only. Same bytes as before.

## 2026-11-11: NAM FX Loop template

- `templates/NAM FX Loop.pgp`: volume, wah, NAM and the FX loop (after NAM, off, on footswitch 1), no cab or
  fixed EQ; 3,536 units. Generated by `podgo/make_templates.py`; the other five templates are unchanged.

## 2026-11-09: POD Go Model-knob names (experimental)

- `--model-names` (a tick box on the setup page): the NAM block's Model knob shows the slot and its IR's name
  (`podgo/model_names.py`, `tools/arm/model_names_cave.s`; `docs/PODGO_PORT_MAP.md` "Model names"). Ran on a
  POD Go Wireless from RAM. MD5s 2cb12144 (Elektrik) and 0b27b025 (ToneShift Edition).
- The Edition release is now called the **ToneShift Edition** (`..._ToneShift_Edition.hxf`); the boot-screen
  lettering still reads "NAM A2 Edition". Same bytes, new file name.
- Converter: a Name box per capture (about 20 characters show in POD Go Edit).

## 2026-11-08: POD Go and POD Go Wireless (2.50)

- `podgo/`: NAM A2 Lite for the POD Go, on Line 6 Elektrik's slot (`podgo/build_podgo.py`; guide `POD_GO.md`,
  findings `docs/PODGO_PORT_MAP.md`). The kernel runs on each half of the POD Go's 32-sample calls
  (`nam_multi.py --block32`); DSP cost measured on the unit (2,850 units; the DSP runs at 393.216 MHz).
- RAM runs on the POD Go: `tools/hxf_ram.py` (POD Go layout and app), loader `firmware-ramboot-podgo.dfu`
  (`make podgo`; CMD7 waits for its R1b busy on this unit's eMMC). `tools/l6ia.py` takes the POD Go's marker.
- Firmware builder in the browser (`web/pod-go/firmware-worker.js`): the stock file in, the NAM firmware out,
  compared with the tested build (MD5 61920a6c, the build that ran on a POD Go Wireless); `tests/test_podgo_build.py`.
- NAM A2 Edition boot screens (`--edition`, a tick box on the setup page): ToneShift's lettering
  (`art/nam-a2-edition/`, CC BY 4.0) drawn over the user's own boot screens; MD5 70cfd341.
- Converter page for the POD Go (`web/pod-go/`), NAM preset templates (`templates/`, `podgo/make_templates.py`),
  a block helper for amps, cabs, IRs and FX loops in freed blocks (`podgo/blocks.py`), boot-screen images
  (`podgo/splash.py`), and the preset sweep (`podgo/preset_sweep.py`).

## 2026-11-06

- **Loudness normalisation.** The converter (`tools/nam2ir.py` and the web page) stores a capture's loudness in the `.wav`, and the amp brings its output to −18 dB, as the NAM plugin's Normalized mode does. `.wav` files from older converters play as before. A capture converted again plays at a new volume. The converter also refuses captures not trained at 48 kHz and models that aren't the A2 shape. Builds: HX Stomp a37659d0 (ran on an HX Stomp from RAM; test suite 48 pass, 0 fail, 1 skip), HX Stomp XL 8918ab60 (not run on an XL), HX Effects 2efb9879 (not run on an HX Effects).
- **HX Effects: the capture's name in overview mode** (`26271c2`, PR #9). The scribble strip shows "Model: name" while Model turns, and the strips and parameter view show Model as a slot number (1..128). This build (MD5 4d2a4a8a) ran on an HX Effects.
- **README and setup page name all three units** (HX Stomp, HX Stomp XL, HX Effects), with a table of what differs between them.

## 2026-11-05

- **On-unit QA tools** (`eecdc60`, [QA.md](QA.md)). `tools/hx_smoke.py` runs a build from RAM and tests it over USB: NAM blocks, knobs, presets, the DSP budget, a stock block of each category, and the recorded audio. It also adds the USB control (`hx_ctl.py`), a one-step RAM run (`hx_ramrun.sh`), a reamp tool and the factory-preset sweep. The suite from this repository ran on an HX Stomp against the Stomp build (MD5 e6431a5f): 48 pass, 0 fail, 1 skip.
- **Research notes** (`388ecc3`, [docs/research/](docs/research/README.md)). Measurements and studies from the work: DSP load, the two-amp limit, why HX Edit dropped NAM blocks, input calibration, the factory-preset sweep. They also cover NAM A2 Full and the Helix Floor, both stopped.
- **HX Effects: NAM under Distortion → Mono** (`675c333`, PR #6). NAM now sits in Xenomorph Fuzz Mono's own place in the list, and Mid Freq and Q make room for the capture's name. This build ran on an HX Effects. The scribble strips still show the Model number, not the name.

## 2026-11-04

- **Ten knobs and a tone stack** (`f88f347`). Bass, a sweepable Mid with Q, Treble and High Cut come after the model, each ±12 dB and flat at 5.0. The knobs are in live order, with Input, Treble and Output on page 1.
  - NAM moves to Xenomorph Fuzz Mono's preset ID (555), so HX Edit keeps the blocks. MM4 Frequency Shifter is back.
  - **Presets saved with an earlier build don't open NAM in this one:** re-add the block.
- **HX Effects support** (`f88f347`), under Distortion → NAM. There is no RAM run for the HX Effects.

## 2026-11-03

- **HX Edit keeps NAM blocks** (`e091746`). HX Edit rewrites a whole preset for some edits and leaves out any model it doesn't know. NAM therefore took MM4 Frequency Shifter's preset ID (461), with four knobs: Model, Polarity, Input and Output. It moved from 147/148 to 461, so older presets need the block re-added.
- **No tone bands, DSP cost 2220** (`90f5ab5`). The four-knob layout came to the HX Stomp XL too.

## 2026-10-31

- **23.1% of the DSP a block** (`0ebc830`, `b59c8a0`). The far layers' rings moved into the block's own DM and PM memory. DSP cost is now 2275, and three NAM blocks leave room for a stereo Simple Delay.

## 2026-10-30

- **Up to three NAM blocks** (`0f31004`, `362ad2e`). The third goes under Distortion → NAM (preset ID 148), so the two-amp limit doesn't stop it. The kernel dropped from 26.9% to 24% a block.

## 2026-10-29

- **Several NAM blocks, each with its own capture, and the IR name in the block title** (`d5e3010`). The Model knob picks the User IR slot.
- **Knob changes** (`aedc853`, `7f3c9a7`, `387954e`). A Polarity knob was added, and Drive is shown as Input. The built-in model is gone: captures come only from the User IR slots.

## 2026-10-28

- **Run a build from RAM** (`6b340c3`, [RAM_RUN.md](RAM_RUN.md)). You can try a build from the setup page (WebUSB) or from `tools/hxf_ram.py`, and nothing is written to the eMMC. It ran on an HX Stomp, and on an XL from the setup page.
- **Input level from the capture** (`4cd7f15`, `1b280ef`). The kernel trims the input by 11.5 dBu minus the capture's `input_level_dbu`.

## 2026-10-27

- **Setup page** (`4508be0`, `a4f30e3`). It builds the firmware in the browser and guides you through the whole setup, in 10 languages.
- **HX Stomp XL build** (`6e42562`).
- **Smooth model changes** (`358a04f`, `b2d0b6e`). Changing the model crossfades with no gap, and there's no pop when you change it in silence.
- **Tests and CI** (`ba8e0b7`): a pytest suite, run by GitHub Actions.

## 2026-10-26

- **First release** (`9703157`, `3a77d6f`). NAM A2 Lite is built into the stock HX Stomp 3.80.0 firmware, and a web converter turns a `.nam` capture into a User IR.
