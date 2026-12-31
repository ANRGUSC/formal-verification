# Third-party notices

The contracts in `dev-v1/` are written about functions taken from the public projects below, each at the pinned commit recorded in `dev-v1/dev.json`. Some files in `dev-v1/` (the Rust shims `shim.rs`, the C shims and the headers under `inc/` and `include/`) contain or adapt source text of those functions and their declarations. That text remains under its project's own license, and each project's license files are copied unchanged into `third-party-licenses/`. The full sources are not included here; `dev-v1/fetch_sources.py` fetches them from the projects.

| Project | Repository | Commit | License | Functions | License files |
|---|---|---|---|---|---|
| base64ct | https://github.com/RustCrypto/formats | `5c1cd0e4565d18f5dec08143a086a9011a97f390` | Apache-2.0 OR MIT | D38, D40, D46 | `third-party-licenses/base64ct/` (LICENSE-APACHE, LICENSE-MIT) |
| byteorder | https://github.com/BurntSushi/byteorder | `26fab7072f690578170fec7dc1563d8a7b0e15a6` | Unlicense OR MIT | D39, D41, D42, D43, D44, D48, D49 | `third-party-licenses/byteorder/` (COPYING, LICENSE-MIT, UNLICENSE) |
| chrono | https://github.com/chronotope/chrono | `e7742ad343abc486d11655b2b8e1a6520e6e82ec` | MIT OR Apache-2.0 | D36, D50 | `third-party-licenses/chrono/` (LICENSE.txt) |
| fastrand | https://github.com/smol-rs/fastrand | `3ec0158cfee9bba43dccd3132fa07f1388f6b6cd` | Apache-2.0 OR MIT | D37, D45, D47 | `third-party-licenses/fastrand/` (LICENSE-APACHE, LICENSE-MIT) |
| heatshrink | https://github.com/atomicobject/heatshrink | `7d419e1fa4830d0b919b9b6a91fe2fb786cf3280` | ISC | D04, D20 | `third-party-licenses/heatshrink/` (LICENSE) |
| jansson | https://github.com/akheron/jansson | `f45949628af4dedf148f3d806407f44eb17d8872` | MIT | D01, D07, D18, D19, D21, D22, D24 | `third-party-licenses/jansson/` (LICENSE) |
| libcanard | https://github.com/OpenCyphal/libcanard | `ca285a4426ac51ad96fad2b64e9db52ba36bfee5` | MIT | D02, D26, D28, D30, D33 | `third-party-licenses/libcanard/` (LICENSE) |
| libmodbus | https://github.com/stephane/libmodbus | `a9b025d12289855490b10d77461c99e001abfc0f` | LGPL-2.1-or-later | D06, D11, D15, D27, D29, D32, D35 | `third-party-licenses/libmodbus/` (COPYING.LESSER) |
| qcbor | https://github.com/laurencelundblade/QCBOR | `d38b27141766c17f1a2e85747277d5c9af578452` | BSD-3-Clause (see the project file for the exact terms of each source file) | D03, D05, D08, D10, D12, D13, D14 | `third-party-licenses/qcbor/` (LICENSE) |
| sds | https://github.com/antirez/sds | `5347739b1581fcba74fd5cab1fc21d2aef317d71` | BSD-2-Clause | D16, D34 | `third-party-licenses/sds/` (LICENSE) |
| utf8proc | https://github.com/JuliaStrings/utf8proc | `f72a4023617e2d879f2ca93086fd02bc7e3149fe` | MIT, with Unicode data terms (see the project file) | D17, D23, D25, D31 | `third-party-licenses/utf8proc/` (LICENSE.md) |
| uzlib | https://github.com/pfalcon/uzlib | `6d60d651a4499a64f2e5b21b4cc08d98cb84b5c1` | Zlib (see the project file) | D09 | `third-party-licenses/uzlib/` (LICENSE) |

The two libmodbus headers in `dev-v1/` keep their upstream notices; the license text is also at `dev-v1/LGPL-2.1.txt`.

Everything else in `dev-v1/` (contract statements, sample generators, the checker and its guide) is by the CC2Lean authors; see `dev-v1/README.md`.
