# One build package: survey, compatibility matrix and proposal (20 Dec 2026)

Status: **proposal; step 1 and the tag bits done (20 Dec).** Nothing has been moved or renamed. Every other step waits for the owner's go.

**Owner's decisions (20 Dec 2026):**
- Keep the POD Go names, so the published guide and video still match.
- Add the tag bits: 8 = preamps, 16 = extras.
- Start step 1.

Open: decisions 3–8 in part 5, and whether the HX names follow 3d.

**Done (20 Dec, nothing committed):**
- **Step 1.** `builds.json` (repo root) holds every pin from part 1, plus the HX Effects tag scheme. `tools/builds.py` reads it.
  - `podgo/build_podgo.py`, `podgo/snapshots6.py`, `build.py` and `tests/test_firmware.py` take their pins from it.
  - The worker loads it too (added to `SOURCES`), but its own JS copies of the pins stay until step 2. `tests/test_builds_manifest.py` checks that they agree.
  - Every constant equals its old value. Real builds from the POD Go, HX Effects and HX Stomp stock files still match their pins (40 passed, 1 skipped: no XL stock file). The rest of the suite passes (108 passed).
- **Tag bits.** `notes/hx-effects-amps/retag.py` retags an image from `builds.json`. It produced:
  - `Res/amps/HXE380_NAM-AMP-PRE-CAB.hxf` (`d972f0f`, `86ad250a…`): the installed AmpsPre image, with only the tag and CRCs changed.
  - `Res/amps/HXE380_NAM-AMP-PRE-CAB-XTR.hxf` (`d972f1f`, `658b880b…`): HXE_Full, retagged.

  Both pass l6ia_verify, and neither is installed. HX-Companion (both copies) offers preamps with bit 8 and counts amps and preamps together against the limit of 3. Extras (16) are parsed but not listed yet.
- **Companion bug** (not part of the plan): removing the last block on path B now ends path B, as moving it off already did. Without that, the unit refused the preset and the app put the block back.
Sources: the project memory, this repo (`build.py`, `podgo/build_podgo.py`, `podgo/snapshots6.py`,
`web/pod-go/firmware-worker.js`, both setup pages), `notes/` (hx-effects-amps, podgo-hidden-blocks,
helix-floor-hidden, hx-effects-usb, COMPANION-HX-PLAN.md), `POD Go MODS/companion` and `editor-patch/`.
I hashed the MD5s below from the files on disk today.

---

## 1. Survey: what exists

### 1a. Firmware mods

| # | Mod | Device / stock file (MD5) | Build script | Output name today | Pinned MD5 | Where the pin lives | Tested | Lives in |
|---|---|---|---|---|---|---|---|---|
| P1 | **NAM A2 Lite** (Elektrik's place) | POD Go 2.50, `POD_Go_v2.50.0_0x6e984472.hxf` (`e0ea3e1e…`) | `podgo/build_podgo.py` (+ browser worker) | `POD_Go_v2.50.0_NAM.hxf` | `61920a6c…` | build_podgo.py + firmware-worker.js | Installed on a unit (Nov) | repo, public |
| P2 | + **ToneShift Edition** (boot screens) | POD Go 2.50 | `--edition` | `…_NAM_TS.hxf` | `70cfd341…` | both | Installed | repo, public |
| P3 | + **Model-knob names** (default on) | POD Go 2.50 | default (`--no-model-names` turns it off) | `…_Names.hxf` | `82c4cb95…` / TS `5d1d4ffa…` | both | Installed | repo, public |
| P4 | + **Six snapshots + hybrid mode** | POD Go 2.50 | `--snapshots6` | `…_6Snap.hxf` | 4 combos, e.g. TS+Names `bf170727…` | both (`BUILT_MD5_SNAP6`) | TS+Names installed (12-10 build); 12-13 names fix ran from RAM, **unit runs bf170727** | repo, local commits |
| P5 | **Six snapshots only** (no NAM) | POD Go 2.50 | `podgo/snapshots6.py` | `POD_Go_v2.50.0_6Snap.hxf` | `8b430a28…` | snapshots6.py + worker | Setup page says "tested on a POD Go" (same code as P4) | repo |
| P6 | **POD Go hidden blocks** ("Five more effects") | POD Go 2.50 | `--hidden-blocks` (`podgo/hidden_blocks.py`) | `…_FX5.hxf` | 8 combos, tested TS+Names+6Snap `102867dc…` | both (`BUILT_MD5_HIDDEN`) | **RAM run only** (16 Dec), not installed | repo commit f2908ed, local only |
| H1 | **HX Effects NAM** (Distortion > Mono, Xenomorph's place) | HX Effects 3.80.0 (`7c2ebdf1…`) | `build.py` (+ worker, `tools/effects.py`) | `HX_Effects_v3.80.0_NAM_A2_Lite.hxf` | `2efb9879…` (upstream's pin) | build.py docs, worker, tests | Installed (16 Nov) | repo, public |
| H2 | **HX Effects amps + preamps + cabs** (Wah > Amps + Preamps, EQ > Cabs, 4 code patches), tag `d972f07` | HX Effects 3.80.0, on the H1 image | `notes/hx-effects-amps/build_amps_pre.py` (chain of build_amps_wah → build_amps_cali → build_amps_pre, then build_tag) | `HX_Effects_v3.80.0_NAM_Cabs41_AmpsPre_WahAmps_Tag07.hxf` | `4d303348…` | memory + notes only | **Installed, "all working"** (20 Dec), the unit's current image | notes/ + Res/amps (outside the repo) |
| H3 | **HX Effects hidden effects** (Transient Shaper ×2, HX Room, Poly Bass Wham in Legacy lists) on H2 | HX Effects 3.80.0 | `notes/hx-effects-amps/build_fx.py` | `HXE_Full.hxf` (first short name) | `b30ff644…` | memory only | Built, **not installed** | notes/ + Res/amps |
| H4 | **Feature tag** rule (`d972f` + bits 1 NAM, 2 amps, 4 cabs) | HX Effects | `notes/hx-effects-amps/build_tag.py` | (applied to H2, H3) | n/a | memory + COMPANION-HX-PLAN | Tag read back from the unit (d972f07) | notes/ |
| H5 | HX Effects amp test images (AmpTest1–9, Cabs41, Amps110, AmpCab, Amps111) | HX Effects | `notes/hx-effects-amps/build_amptest*.py` etc. | long names in Res/amps | in memory | memory | Mixed: history only; AmpCab does **not** work | notes/ + Res/amps |
| U1 | **HX Effects USB audio** (Stomp M0 transplant, graph tests) | HX Effects | `notes/hx-effects-usb/*.py` | `Res/usbaudio/*.hxf` | none | none | M0 step installed: 8x8 device enumerates, **no audio** | notes/ + `docs/research/HX_EFFECTS_USB_AUDIO.md` (untracked) — **research only** |
| S1 | **HX Stomp / Stomp XL NAM** (upstream) | Stomp `a2cd8f4a…`, XL `329e3a26…` | `build.py` | `HX_Stomp[_XL]_v3.80.0_NAM_A2_Lite.hxf` | in `tests/test_firmware.py` (upstream) | upstream | Stomp: upstream tested; XL untried; **not tested by this project** | repo (upstream code) |
| F1 | **Helix Floor hidden features** (HX Room pid 606, demo-mode combo) | Helix Floor 3.80 (`805caa03…`) | survey scripts only, `notes/helix-floor-hidden/` | none built | none | — | Read-only survey | notes/ |

### 1b. Tools

| Tool | Devices | Version / where | Tested on a unit |
|---|---|---|---|
| **Setup pages** (in-browser builder) | POD Go page: P1–P6; HX Effects page: H1 only | `web/pod-go/index.html`, `web/hx-effects/index.html`, one worker `firmware-worker.js` | Browser build matches every pinned MD5 |
| **RAM run** (`tools/hxf_ram.py`, `web/ramrun.js`) | POD Go only (no RAM loader on HX units) | repo | Yes, the POD Go test route |
| **HX-Companion** (was POD Go Companion) | POD Go, Helix Floor, HX Effects; Stomp/XL listed `untested` | `POD Go MODS/companion`, 0.9.12, local, not published (Companion was pulled 18 Nov) | POD Go full; Helix Floor 0x15/0x46 on scratch slots; HX Effects knobs/blocks/save on 23A only |
| **HX-Companion UIv2** | same | `POD Go MODS/companion-uiv2`, 2.0.0-dev | HX Effects 23A (path B, save) |
| **MORF-X** | POD Go (device list has the HX IDs) | `github/morf-x`, 0.4.0 public | POD Go |
| **HX Edit patch** (MORF-X Edition, MORF-X NAM Edition) | any HX unit / flashed HX Effects | `editor-patch/`, private, `out/` never published | HX Effects and Helix Floor, 6 Dec |
| **Converter** (`.nam` → IR slot) | POD Go, HX Effects | `web/pod-go/converter.html`, `nam2ir` | Yes |

### 1c. How things are named and pinned today (the problems)

- **Three naming styles.** POD Go suffixes (`_NAM_TS_Names_6Snap_FX5`), HX Effects history names
  (`_NAM_Cabs41_AmpsPre_WahAmps_Tag07`) and the new short name `HXE_Full`. Date-stamped copies sit in `build/`.
- **Pins live in five places.** build_podgo.py, snapshots6.py, firmware-worker.js (copied by hand; test_web_parity keeps
  them equal), build.py/tests for HX Effects NAM, and memory/notes only for every HX Effects mod after NAM.
- **Stale or unpinned files.** `build/POD_Go_v2.50.0_NAM_TS_Names_6Snap.hxf` (`7bdca910…`) and
  `POD Go MODS/POD_Go_v2.50.0_NAM_TS_Names_6Snap.hxf` (`22d63d13…`, an earlier pin) have the same name with
  different bytes. Neither is what the unit runs now (`bf170727…`).
- **Two build systems for one device.** HX Effects NAM is built by `build.py` in the repo. Everything after it is a
  chain of scripts in `notes/`, each reading the previous output from `Res/amps/`.
- **No "what is installed" record**, apart from memory lines.

---

## 2. Compatibility matrix: companion features × firmware builds

Key: **U** = tested on a unit · **R** = RAM run only · **O** = offline / app tests only · **—** = not applicable ·
**✗** = doesn't work / not offered · **!** = mismatch (see 2b).

### 2a. POD Go 2.50 (HX-Companion 0.9.12)

| Companion feature | Stock | P1–P3 NAM (+TS, Names) | P4 + 6Snap/Hybrid | P5 6Snap only | P6 + FX5 |
|---|---|---|---|---|---|
| Open/edit/save presets, backups | U | U | U | O | O |
| Live knobs (0x1e), block changes (0x15), save (0x46) | U | U | U | O | O |
| NAM block named, Model = capture name | — (plays Elektrik; app warns) | U | U | — (app would still show NAM !) | R |
| Snapshots 5 & 6 | ✗ (app refuses to send) | ✗ | U | O | R |
| Hybrid footswitch view | view only | view only | U (view only; mode isn't in the preset) | O | R |
| Five more effects | ✗ (probe says no) | ✗ | ✗ | ✗ | R |
| **How the app detects the build** | — | **not detected** ! | key 14 read, or an edit-buffer probe | same as P4 | edit-buffer probe (Vital Boost value count) |
| MORF-X pad | U | U (NAM Master guarded) | U | O | O |

### 2b. HX Effects 3.80.0 (HX-Companion 0.9.12 / UIv2)

| Companion feature | Stock (`d972399`) | H1 NAM (public, untagged) | H2 AmpsPre `d972f07` (installed) | H3 HXE_Full `d972f07` |
|---|---|---|---|---|
| Read presets, chain | U | U | U | O |
| Knobs / block changes / save (23A only) | O | U | U | O |
| NAM block shown as NAM A2 Lite | — | ✗ shows **Xenomorph Fuzz** ! | ✗ same ! | ✗ same ! |
| Amps (Wah > Amps) | ✗ | ✗ | U (110 offered) | O |
| **Cali 400 Ch1** (pid 768) | ✗ | ✗ | **in firmware, app hides it** ! | ! |
| **112 preamps** | ✗ | ✗ | **in firmware, app hides them** (code says "never preamps") ! | ! |
| Classic cabs (EQ > Cabs) | ✗ | ✗ | U (add from the app hit the DSP limit: correct refusal) | O |
| Max 3 amps, DSP cap 75 % | — | — | U | O |
| Hidden effects (Transient Shaper, HX Room, Poly Bass Wham) | ✗ | ✗ | ✗ | **no tag bit, app doesn't know them** ! |
| **Detection** | tag d972399 | **same tag as stock** ! (bit 1 never seen) | tag bits 07 | tag bits 07: can't tell H3 from H2 ! |

### 2c. Other devices

| Feature | Helix Floor 3.80 (stock only) | HX Stomp / XL 3.80 (S1 untried here) |
|---|---|---|
| HX-Companion read / 0x15 / 0x46 | U (scratch slots 04B/04C) | listed `untested` |
| NAM block | — (no build) | ✗ app doesn't know Stomp NAM's model (555 in Amp > NAM) ! |
| HX Room (F1) | not built | — |
| HX Edit MORF-X Edition | U | O |

### 2d. Mismatches

**The companion offers more than a build supports:**
1. POD Go: the NAM block is always named NAM, whatever the firmware. On stock it only warns. It never checks.
2. HX Edit MORF-X NAM Edition names model 555 as NAM. On a stock HX Effects that would be wrong. Today only the owner's unit uses it.

**Builds the companion doesn't know about:**

3. H2: preamps (112) and Cali 400 Ch1 are in the installed firmware, but the app filters them out. The tag has no preamp bit.
4. H3: the four hidden effects have no tag bit, and the app doesn't list them.
5. H1 (the public HX Effects NAM build) carries the stock tag, so the app can't tell it from stock. Every HX Effects build shows NAM as Xenomorph Fuzz.
6. S1 (Stomp NAM, upstream) is unknown to the app. The Stomp itself is untested.
7. POD Go builds have no build tag. The app infers six snapshots and FX5 by probing the edit buffer, and it can't infer NAM, names or Edition at all.
8. Tools in the USB audio images are untagged. That's fine while they stay research.

---

## 3. Proposal: one package

### 3a. One entry point
`python3 make.py <stock.hxf> [--with nam,names,snap6,fx5,…] [--out DIR]`, plus the setup page as its browser face.
- It reads the stock file's MD5 and picks the device: POD Go 2.50, HX Effects 3.80.0, HX Stomp, HX Stomp XL or Helix Floor (refused until a build exists).
- It runs the device's steps in a fixed order and checks the result against the manifest (3c).
- `build.py` and `podgo/build_podgo.py` stay as thin wrappers, so old commands and docs keep working.
- The HX Effects chain in `notes/hx-effects-amps/` becomes repo modules: `hxfx/amps.py`, `hxfx/cabs.py`, `hxfx/hidden.py` and `hxfx/tag.py`. They're ported from build_amps_pre.py and build_fx.py, and must reproduce `4d303348…` and `b30ff644…` byte for byte before the old scripts are retired.

### 3b. One options model per device (named features, not flags)

| Device | Features (order of application) | Defaults |
|---|---|---|
| POD Go 2.50 | `nam` → `edition` → `names` → `snap6` → `fx5` (`snap6` alone = six-snapshot-only build) | nam + names |
| HX Effects 3.80.0 | `nam` → `amps` → `preamps` → `cabs` → `extras` → tag | nam |
| HX Stomp / XL 3.80.0 | `nam` | nam |
| Helix Floor 3.80 | (none yet; `extras` = HX Room later) | — |

Each feature declares which devices it applies to, its dependencies (`names` needs `nam`; `amps`/`cabs` on HX
Effects keep the 4 code patches together) and its label (3e).

### 3c. One place for pins: `builds.json` (repo root)
One record per pinned build: device, stock MD5, the sorted feature list, output name, output MD5, label, and date tested on a unit.
Build_podgo.py, snapshots6.py, build.py, the worker and the tests all read it. The worker loads it at run time, so the hand-copied JS tables go away. The parity test becomes "every record builds to its MD5".
HX Effects mod pins (H2, H3) move here from memory. Feature sets that aren't pinned still build, but they say "not a project build".

### 3d. Consistent output names and tags
- **Name:** `<DEV>_<fw>_<features>.hxf`, using short codes in a fixed order. DEV is `PG`, `HXE`, `HXS`, `HXSXL` or `HLXF`. Features are joined with `-`, and stock is `stock`. Examples:
  - `PG250_NAM-TS-NM-6S.hxf` (what the POD Go runs now)
  - `PG250_6S.hxf`
  - `HXE380_NAM-AMP-PRE-CAB.hxf` (H2)
  - `HXE380_NAM-AMP-PRE-CAB-XTR.hxf` (H3)
  - `HXS380_NAM.hxf`

  This follows the owner's "short names" wish. The manifest maps old long names to new ones so nothing is lost.
- **Feature tag:** one bit set per device, kept in the manifest:
  - HX family: keep `d972f` + two hex digits and extend the bits: 1 NAM, 2 amps, 4 cabs, **8 preamps, 0x10 extras (hidden effects)**. H2 becomes `d972f0f` and H3 `d972f1f`. The Stomp gets the same scheme on its own build string.
  - POD Go: a tag of the same kind. It needs research first: find the POD Go's build string and check that the unit copies it into presets, as the HX Effects does with section 7 key 37.

### 3e. How the companion detects the build
1. **Tag first.** It reads the build tag from any preset the unit sends, parses the bits, and enables features from a table shipped next to `builds.json`, which records each feature's companion support.
2. **Probes second**, for builds without a tag: the existing six-snapshot and FX5 edit-buffer probes, the public HX Effects NAM build, and old POD Go builds.
3. **Unknown means stock.** It offers nothing extra, and shows "firmware: <name> (<label>)" in the connect line.
4. HX Edit patch: the NAM Edition says which tag it expects. It warns if a connected unit's tag lacks bit 1, if the patch can read that.

### 3f. Label scheme: three words, used everywhere (manifest, setup pages, app, release notes)
- **Tested**: this exact MD5 was installed and played on a unit.
- **Experimental**: ran from RAM, or installed only in a different combination of the same steps.
- **Research**: builds, but not for users, such as USB audio and the AmpCab images. It's never on the setup page or in the companion.

Proposed now: P1–P3, P4 (TS+Names), H1 and H2 are **Tested**. P4's other combos, P5 and P6 are **Experimental**. H3 is Experimental once installed, and Research until then. U1, H5 and F1 are **Research**. S1 is Experimental (upstream tested, not us).

### 3g. Where files live (proposed, nothing moved yet)
- Repo: code, `builds.json`, docs. Never firmware.
- `POD GO NAM/firmware/stock/`: Line 6 stock files, one per device (today they're split between `firmware/` and `Res/`).
- `POD GO NAM/firmware/built/<DEV>/`: pinned outputs, named as in 3d.
- `POD GO NAM/firmware/research/`: AmpTest*, USB audio and debug images.
- `POD GO NAM/firmware/INSTALLED.md`: what each unit runs now (name, MD5, date, how it was installed: Updater or Central).

---

## 4. Migration plan (each step needs the owner's go; nothing touches a unit)

1. **Manifest only.** Add `builds.json` with every pin from part 1. Make build_podgo.py, snapshots6.py and build.py read it, and add a test that the old constants equal the manifest. Outputs unchanged, so all MD5s stay the same.
2. **Worker reads the manifest.** Remove the hand-copied JS pins. The setup pages show the label word. The parity test proves the browser MD5s are unchanged.
3. **Port the HX Effects mods into the repo** (`hxfx/`), private-by-default, using the same rule as FX5 (commit locally, push only on the owner's word). Reproduce `4d303348…` and `b30ff644…` byte for byte. Then the notes scripts become history.
4. **`make.py` entry point** with the feature model. The old scripts become wrappers. Do the CLI first, then the setup pages: one page per device, same layout, a feature tick box list from the manifest.
5. **Tag v2.** Add preamps (8) and extras (0x10) bits. Rebuild H2/H3 with the new tag, which gives new MD5s. These need an install via Line 6 Central on the owner's go. Until then the companion treats `07` as "amps + preamps + cabs", because that's what the installed image really holds.
6. **Companion alignment** (both copies; protocol fixes go to both):
   - read the feature table
   - offer preamps and Cali 400 Ch1 on H2
   - name model 555 as NAM A2 Lite on tagged HX Effects
   - list the H3 extras when the bit is set
   - show the build name and label on connect
   - no NAM naming on a POD Go it hasn't confirmed (optional: a NAM probe)
7. **POD Go tag** (research, then a RAM run). If the POD Go has a usable build string, tag POD Go builds and drop the probes for new builds.
   Found 2026-12-20: Entry 0 of POD Go 2.50 holds "v2.01-19-g6e98447" three times (0x7875 and 0xaa6f0 as
   "GitVersion:..." log banners, 0xa69e9 as a plain string). The unit copies it into presets (section 7 key 37): read
   from the owner's POD Go Wireless, HX-Companion's buildTag() returns it. Still to do: pick the bits, find which copy
   the presets come from (a RAM run), then pin and install-test every tagged POD Go build.
   DONE 2026-12-20: a RAM run with a different marker in each copy showed the presets take the plain copy (0xa69e9).
   Bits (builds.json tags.podgo): 1 NAM, 16 the five extra effects, 32 six snapshots, 64 capture names, 128 Edition.
   build_podgo.py and snapshots6.py tag every build (tools/podgo_tag.py); all 17 pins are new (old MD5s kept as
   untagged_md5). The tagged build is the untagged one with only that string changed (retagging bf170727 gives
   79310b77). Labels carried over from the untagged builds. HX-Companion (live.js podTag) reads the bits first.
   Not yet installed on a unit.
8. **Renames and the folder tidy** (3d, 3g). Move the files, then write `INSTALLED.md`. Old names stay listed in the manifest's `aka` field.
9. **Docs:** one README table, device × feature × label, generated from the manifest.

---

## 5. Open decisions for the owner

1. **Names:** adopt the short scheme in 3d (`PG250_NAM-TS-NM-6S.hxf`, `HXE380_NAM-AMP-PRE-CAB.hxf`)? Or keep the POD Go's public names (`POD_Go_v2.50.0_NAM_TS_Names_6Snap.hxf`), which are in the published guide and video, and shorten only HX names?
2. **Tag bits:** add 8 = preamps and 0x10 = extras? That changes H2's tag from `07` to `0f`, which means a reinstall to see it. The alternative is to have the companion read `07` as including preamps.
3. **HX Effects mods in the public repo?** Today they live in notes/ only. Options:
   - port to the repo but keep them local (like FX5)
   - keep them out of the repo entirely
4. **Should the HX Effects setup page offer amps/cabs** once they're ported, labelled Experimental? Or keep it NAM only?
5. **Companion scope:** should both copies (0.9.12 and UIv2) get the alignment, or only UIv2?
6. **POD Go tag research (step 7):** worth a RAM run, or are the probes enough?
7. **Stomp / Stomp XL / Helix Floor:** keep them in the package as "not tested here", or leave them out until a unit is tried?
8. **Stale files:** the two `…_TS_Names_6Snap.hxf` copies with different bytes, and the dated copies in `build/`. Archive them under research names in step 8?

## Go-live checklist (owner, 2026-12-20)

Everything goes live together (the owner: no "coming soon"). The new start page and README go live with the HX-Companion release that has HX Effects IRs, NAM captures
and TONE3000 working, not before. Before pushing the site:

1. POD Go regression check on the new HX-Companion (NAM Model list, Add captures, From TONE3000, blocks, snapshots).
2. Decide HX Effects writes beyond 23A (a backup first, as on the POD Go).
3. Build and publish the HX-Companion installers (Mac, Windows) as the latest release; set its version in builds.json `apps`.
4. DONE 2026-12-20: the HX Effects page and build.py build the tagged NAM (--tag, 253abc7a) and the amps, preamps
   and classic cabs (--amps with the HX Stomp file, 86ad250a), both verified byte for byte in the browser and on the
   command line. HXE380_NAM-AMP-PRE-CAB.hxf is installed on the owner's unit; it reports d972f0f.
5. Commit and push the site.
