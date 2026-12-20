// firmware-worker.js (POD Go) - podgo/build_podgo.py in the browser: the stock POD Go 2.50 .hxf in, the
// .hxf with NAM A2 Lite out. Pyodide runs the repository's own Python tools: the kernel (nam_multi.py,
// without --check: the simulator run takes minutes here), build_podgo.make_image (the same function the
// desktop build calls), l6ia_verify.py and hxf.py pack. The result's MD5 is compared with the build the
// project tested (build_podgo.BUILT_MD5): a match means these are the very bytes that ran on a POD Go.
//
// Messages in:  { stock: ArrayBuffer, edition: bool, names: bool, snap6: bool, hidden: bool }   (names: the Model knob shows the IR's name,
//   podgo/model_names.py; snap6: hold MODE for six snapshots, podgo/snapshots6.py)
//               { stock: ArrayBuffer, hxfx: true }   NAM A2 Lite for the HX Effects 3.80.0 (build.py, tools/effects.py)
//               { stock: ArrayBuffer, only6: true }   six snapshots on stock 2.50, no NAM (snapshots6.make_image)
//   (edition: the ToneShift Edition boot screens, art/nam-a2-edition/,
//                                                       drawn over the boot screens of the user's own file)
//               { plan: true, installed: ArrayBuffer | null }   after a build: the RAM run of the built file
//                 (tools/hxf_ram.py plan) against what the POD Go has installed: stock 2.50 (null) or
//                 the .hxf given (an earlier build from this page)
// Messages out: { type: "progress", step, of, text } | { type: "log", text }
//               { type: "done", file, bytes: ArrayBuffer, md5, pinned } | { type: "error", text }
//               { type: "plan", regions: [{ addr, label, bytes: ArrayBuffer }], checks } | { type: "planError", text }
"use strict";

var PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";

// tests/test_podgo_build.py keeps these equal to podgo/build_podgo.py.
var STOCK_MD5 = "e0ea3e1ed32f0f353b79f6ad39631838";
var BUILT_MD5 = "61920a6cdb5342cecffcd968e1ae6ad1";
var KERNEL_ARGS = ["--mid-sweep", "--podgo", "--plexi", "--static-sdram", "--block32"];
var OUT_NAME = "POD_Go_v2.50.0_NAM.hxf";
var BUILT_MD5_EDITION = "70cfd341bb4bf00422f7ea19c5b49e95";
var OUT_NAME_EDITION = "POD_Go_v2.50.0_NAM_TS.hxf";
var BUILT_MD5_NAMES = "82c4cb95a1f2825120f6dc5504393cd3";
var BUILT_MD5_EDITION_NAMES = "5d1d4ffa6e3d2fe4a793e43b5b017cd5";
// --snapshots6: "edition,names" -> MD5 (build_podgo.BUILT_MD5_SNAP6)
var BUILT_MD5_SNAP6 = {"false,false": "5bf33f8fe1e53f8eccca31f422bdc2eb", "true,false": "b90cd8183c1b3fb9db0253d0a3c58b5d",
  "false,true": "ace8e0037b28ebf317303fd9b7cd734c", "true,true": "bf170727aa8c48b1986c80801385b507"};
// --hidden-blocks: "edition,names,snap6" -> MD5 (build_podgo.BUILT_MD5_HIDDEN)
var BUILT_MD5_HIDDEN = {"false,true,false": "158c8cf22e75af66c9381bf32c41b17c", "false,true,true": "a426ae3e274ebf1153cab1c1f71e7e8b",
  "false,false,false": "e9dd569c1d35a8ec69bd0fc41cce24b4", "false,false,true": "628526479306c95a52a522f62bb77763",
  "true,true,false": "9ed00ec58d33150f2d050f6ab5d788c0", "true,true,true": "102867dcb8d13734bc3230206abb8e58",
  "true,false,false": "fe679c5880ad449afa37e3c635737664", "true,false,true": "69d49d3dc7ff5357dc8d84aeabc5546c"};
// six snapshots only: podgo/snapshots6.py's OUT_NAME and BUILT_MD5
var OUT_NAME_ONLY6 = "POD_Go_v2.50.0_6Snap.hxf";
var BUILT_MD5_ONLY6 = "8b430a283861ef6a1cc7b7d632d1c604";
// The HX Effects 3.80.0 (upstream's build.py, unit HX_Effects): its own stock file, kernel and steps.
// tests/test_podgo_build.py keeps these equal to build.py, tools/effects.py and tests/test_firmware.py.
var HXFX_STOCK_MD5 = "7c2ebdf1bffb6bcc5f89dda97f91e40c";
var HXFX_BUILT_MD5 = "2efb98791581b67116ba82c5ecd30ea2";
var HXFX_KERNEL_ARGS = ["--mid-sweep", "--effects"];
var HXFX_OUT_NAME = "HX_Effects_v3.80.0_NAM_A2_Lite.hxf";
var EDITION_SOURCES = ["podgo/splash.py", "art/nam-a2-edition/wired.png", "art/nam-a2-edition/wireless.png"];

// What the build needs, relative to the repository root.
var SOURCES = [
  "builds.json",
  "tools/builds.py",
  "tools/hxf.py",
  "tools/l6ia.py",
  "tools/l6ia_verify.py",
  "tools/patch_amp.py",
  "tools/effects.py",
  "tools/kit_patch_amp.py",
  "tools/sharc/entry4_blob.py",
  "tools/sharc/nam_lite.py",
  "tools/sharc/nam_multi.py",
  "tools/sharc/nam_multi_kernel.asm",
  "tools/sharc/nam_pack.py",
  "tools/sharc/recips_table.json",
  "tools/sharc/sasm.py",
  "tools/sharc/ssim.py",
  "podgo/build_podgo.py",
  "podgo/podgo_model.py",
  "podgo/podgo_e2.py",
  "podgo/model_names.py",
  "podgo/snapshots6.py",
  "podgo/hidden_blocks.py",
  "podgo/snap6_ui.py",
  "podgo/snap6/snap6_code.bin",
  "podgo/snap6/snap6_syms.json",
  "podgo/emmc_layout_podgo_2.50.json",
  "tools/hxf_ram.py",
  "tools/ramboot/ramboot-hook.bin",
];

var DRIVER = [
  "import contextlib, io, os, runpy, sys",
  "os.chdir('/repo')",
  "sys.path[:0] = ['/repo/podgo', '/repo/tools', '/repo/tools/sharc']",
  "def run(argv):",
  "    out = io.StringIO()",
  "    sys.argv = list(argv)",
  "    try:",
  "        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):",
  "            runpy.run_path(argv[0], run_name='__main__')",
  "    except SystemExit as e:",
  "        if e.code not in (None, 0):",
  "            raise RuntimeError(out.getvalue() + str(e.code))",
  "    return out.getvalue()",
  "def make(edition=False, names=False, snap6=False, hidden=False):",
  "    import build_podgo, patch_amp",
  "    out = io.StringIO()",
  "    with contextlib.redirect_stdout(out):",
  "        data, _ = patch_amp.load_l6ia_from_any('/repo/build/stock.hxf')",
  "        image = build_podgo.make_image(data, open('/repo/build/nam_lite.asm').read(),",
  "                                       splashes=build_podgo.EDITION if edition else None, model_names=names,",
  "                                       snapshots6=snap6, hidden_blocks=hidden)",
  "    open('/repo/build/nam_lite.l6ia', 'wb').write(image)",
  "    return out.getvalue()",
  "def make6():",
  "    import patch_amp, snapshots6",
  "    out = io.StringIO()",
  "    with contextlib.redirect_stdout(out):",
  "        data, _ = patch_amp.load_l6ia_from_any('/repo/build/stock.hxf')",
  "        image = snapshots6.make_image(data)",
  "    open('/repo/build/nam_lite.l6ia', 'wb').write(image)",
  "    return out.getvalue()",
].join("\n");

var py = null, editionLoaded = false, built = null;   // built: the last build's file name in /repo/build

function post(msg, transfer) { self.postMessage(msg, transfer || []); }
function progress(step, of, text) { post({ type: "progress", step: step, of: of, text: text }); }

async function boot() {
  if (py) return py;
  importScripts(PYODIDE + "pyodide.js");
  var p = await loadPyodide({ indexURL: PYODIDE });
  await p.loadPackage("numpy");
  var root = new URL("../../", self.location.href).href;
  var files = await Promise.all(SOURCES.map(async function (path) {
    var r = await fetch(root + path, { cache: "no-cache" });
    if (!r.ok) throw new Error("Could not load " + path + " (" + r.status + ").");
    return [path, new Uint8Array(await r.arrayBuffer())];
  }));
  ["/repo", "/repo/tools", "/repo/tools/sharc", "/repo/tools/ramboot", "/repo/podgo", "/repo/podgo/snap6", "/repo/build", "/repo/art", "/repo/art/nam-a2-edition"].forEach(function (d) {
    try { p.FS.mkdir(d); } catch (e) { /* exists */ }
  });
  files.forEach(function (f) { p.FS.writeFile("/repo/" + f[0], f[1]); });
  p.runPython(DRIVER);
  py = p;
  return p;
}

async function loadEdition(p) {
  if (editionLoaded) return;
  await p.loadPackage("pillow");
  var root = new URL("../../", self.location.href).href;
  for (var i = 0; i < EDITION_SOURCES.length; i++) {
    var r = await fetch(root + EDITION_SOURCES[i], { cache: "no-cache" });
    if (!r.ok) throw new Error("Could not load " + EDITION_SOURCES[i] + " (" + r.status + ").");
    p.FS.writeFile("/repo/" + EDITION_SOURCES[i], new Uint8Array(await r.arrayBuffer()));
  }
  editionLoaded = true;
}

async function build(stock, edition, names, snap6, only6, hxfx, hidden) {
  if (hxfx) return buildHxfx(stock);
  var of = only6 ? 5 : 6;
  var outName = edition ? OUT_NAME_EDITION : OUT_NAME;
  if (names) outName = outName.replace(".hxf", "_Names.hxf");
  if (snap6) outName = outName.replace(".hxf", "_6Snap.hxf");
  if (hidden && !only6) outName = outName.replace(".hxf", "_FX5.hxf");
  var pinnedMd5 = names ? (edition ? BUILT_MD5_EDITION_NAMES : BUILT_MD5_NAMES) : (edition ? BUILT_MD5_EDITION : BUILT_MD5);
  if (snap6) pinnedMd5 = BUILT_MD5_SNAP6[!!edition + "," + !!names];
  if (hidden) pinnedMd5 = BUILT_MD5_HIDDEN[!!edition + "," + !!names + "," + !!snap6];
  if (only6) { edition = names = hidden = false; snap6 = true; outName = OUT_NAME_ONLY6; pinnedMd5 = BUILT_MD5_ONLY6; }
  progress(1, of, "Loading the build tools (about 15 MB, once)…");
  var p = await boot();
  if (edition) await loadEdition(p);

  if (built) { try { p.FS.unlink("/repo/build/" + built); } catch (e) { /* gone */ } built = null; }
  progress(2, of, "Checking your firmware file…");
  p.FS.writeFile("/repo/build/stock.hxf", new Uint8Array(stock));
  stock = null;
  var md5 = p.runPython("import hashlib; hashlib.md5(open('/repo/build/stock.hxf','rb').read()).hexdigest()");
  if (md5 !== STOCK_MD5) {
    try { p.FS.unlink("/repo/build/stock.hxf"); } catch (e) { /* gone */ }
    throw new Error((md5 === HXFX_STOCK_MD5 ? "HXFX_FILE " : "WRONG_FILE ") + md5);
  }
  post({ type: "log", text: "stock firmware: POD Go 2.50 (MD5 " + md5 + ")\n" });

  var run = p.globals.get("run"), make = p.globals.get(only6 ? "make6" : "make");
  function step(n, text, argv) {
    progress(n, of, text);
    post({ type: "log", text: "$ " + argv.join(" ") + "\n" });
    var out = run(p.toPy(argv));
    post({ type: "log", text: out });
    return out;
  }
  try {
    var n = 3;
    if (only6) {
      progress(n++, of, "Adding six snapshots…");
      post({ type: "log", text: "$ snapshots6.make_image\n" });
      post({ type: "log", text: make() });
    } else {
      step(n++, "Building the NAM kernel…", ["tools/sharc/nam_multi.py"].concat(KERNEL_ARGS, ["-o", "build/nam_lite.asm"]));
      progress(n++, of, "Adding NAM A2 Lite to the model list…");
      post({ type: "log", text: "$ build_podgo.make_image\n" });
      post({ type: "log", text: make(!!edition, !!names, !!snap6, !!hidden) });
    }
    var report = step(n++, "Checking every checksum…", ["tools/l6ia_verify.py", "build/nam_lite.l6ia"]);
    if (report.indexOf("ALL OK") < 0) throw new Error("The built image failed its checksum check.");
    step(n++, "Packing the file…", ["tools/hxf.py", "pack", "build/nam_lite.l6ia", "build/" + outName, "--donor", "build/stock.hxf"]);
  } finally {
    run.destroy();
    make.destroy();
  }
  built = outName;                            // kept, with stock.hxf, for a RAM run plan
  var bytes = p.FS.readFile("/repo/build/" + outName);
  var outMd5 = p.runPython("import hashlib; hashlib.md5(open('/repo/build/" + outName + "','rb').read()).hexdigest()");
  ["nam_lite.l6ia", "nam_lite.asm"].forEach(function (f) {
    try { p.FS.unlink("/repo/build/" + f); } catch (e) { /* gone */ }
  });
  var buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  post({ type: "done", file: outName, bytes: buf, md5: outMd5, pinned: outMd5 === pinnedMd5, edition: !!edition, names: !!names, snap6: !!snap6, only6: !!only6, hidden: !!hidden }, [buf]);
}

// NAM A2 Lite for the HX Effects 3.80.0: build.py's steps for that unit (no simulator check, as above).
// No RAM run: the RAM loader is the HX Stomp's and the POD Go's, so `built` stays unset.
async function buildHxfx(stock) {
  var of = 7;
  progress(1, of, "Loading the build tools (about 15 MB, once)…");
  var p = await boot();
  if (built) { try { p.FS.unlink("/repo/build/" + built); } catch (e) { /* gone */ } built = null; }
  progress(2, of, "Checking your firmware file…");
  p.FS.writeFile("/repo/build/stock.hxf", new Uint8Array(stock));
  stock = null;
  var md5 = p.runPython("import hashlib; hashlib.md5(open('/repo/build/stock.hxf','rb').read()).hexdigest()");
  if (md5 !== HXFX_STOCK_MD5) {
    try { p.FS.unlink("/repo/build/stock.hxf"); } catch (e) { /* gone */ }
    throw new Error((md5 === STOCK_MD5 ? "PODGO_FILE " : "WRONG_HXFX ") + md5);
  }
  post({ type: "log", text: "stock firmware: HX Effects 3.80.0 (MD5 " + md5 + ")\n" });
  var run = p.globals.get("run");
  function step(n, text, argv) {
    progress(n, of, text);
    post({ type: "log", text: "$ " + argv.join(" ") + "\n" });
    var out = run(p.toPy(argv));
    post({ type: "log", text: out });
    return out;
  }
  try {
    step(3, "Building the NAM kernel…", ["tools/sharc/nam_multi.py"].concat(HXFX_KERNEL_ARGS, ["-o", "build/nam_lite.asm"]));
    step(4, "Adding NAM A2 Lite to Distortion > Mono…", ["tools/patch_amp.py", "effects-eq", "build/stock.hxf", "build/nam_lite_0.l6ia"]);
    step(5, "Adding the NAM kernel to the DSP program…", ["tools/patch_amp.py", "patch", "build/nam_lite_0.l6ia", "build/nam_lite.l6ia", "--asm", "build/nam_lite.asm"]);
    var report = step(6, "Checking every checksum…", ["tools/l6ia_verify.py", "build/nam_lite.l6ia"]);
    if (report.indexOf("ALL OK") < 0) throw new Error("The built image failed its checksum check.");
    step(7, "Packing the file…", ["tools/hxf.py", "pack", "build/nam_lite.l6ia", "build/" + HXFX_OUT_NAME, "--donor", "build/stock.hxf"]);
  } finally {
    run.destroy();
  }
  var bytes = p.FS.readFile("/repo/build/" + HXFX_OUT_NAME);
  var outMd5 = p.runPython("import hashlib; hashlib.md5(open('/repo/build/" + HXFX_OUT_NAME + "','rb').read()).hexdigest()");
  ["nam_lite_0.l6ia", "nam_lite.l6ia", "nam_lite.asm", "stock.hxf", HXFX_OUT_NAME].forEach(function (f) {
    try { p.FS.unlink("/repo/build/" + f); } catch (e) { /* gone */ }
  });
  var buf = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  post({ type: "done", file: HXFX_OUT_NAME, bytes: buf, md5: outMd5, pinned: outMd5 === HXFX_BUILT_MD5, hxfx: true }, [buf]);
}

// The RAM run of the last build: what tools/hxf_ram.py run would send. It checks the unit's eMMC
// against the base given (stock or the installed build) before anything starts.
async function plan(installed) {
  var p = py, dir = "/repo/build/ram";
  if (!p || !built) throw new Error("Build the firmware first.");
  var base = "build/stock.hxf";
  if (installed) { p.FS.writeFile("/repo/build/installed.hxf", new Uint8Array(installed)); base = "build/installed.hxf"; }
  var run = p.globals.get("run");
  try {
    var argv = ["tools/hxf_ram.py", "plan", "build/" + built, "--stock", base, "--out", "build/ram"];
    post({ type: "log", text: "$ " + argv.join(" ") + "\n" });
    post({ type: "log", text: run(p.toPy(argv)) });
    var meta = JSON.parse(new TextDecoder().decode(p.FS.readFile(dir + "/plan.json")));
    var bufs = [];
    var regions = meta.regions.map(function (r) {
      var b = p.FS.readFile(dir + "/" + r.file), buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
      bufs.push(buf);
      return { addr: r.addr, label: r.label, bytes: buf };
    });
    post({ type: "plan", regions: regions, checks: meta.checks }, bufs);
  } finally {
    run.destroy();
    try { p.FS.unlink("/repo/build/installed.hxf"); } catch (e) { /* none */ }
    try {
      p.FS.readdir(dir).forEach(function (f) { if (f !== "." && f !== "..") p.FS.unlink(dir + "/" + f); });
      p.FS.rmdir(dir);
    } catch (e) { /* not made */ }
  }
}

self.onmessage = function (e) {
  if (e.data.plan) {
    plan(e.data.installed).catch(function (err) {
      post({ type: "planError", text: err && err.message ? err.message : String(err) });
    });
    return;
  }
  build(e.data.stock, e.data.edition, e.data.names, e.data.snap6, e.data.only6, e.data.hxfx, e.data.hidden).catch(function (err) {
    post({ type: "error", text: err && err.message ? err.message : String(err) });
  });
};
