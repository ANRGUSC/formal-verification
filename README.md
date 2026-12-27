# ANRG Formal Verification

[**Explore the research hub**](https://anrgusc.github.io/formal-verification/) · [Benchmarks and examples](https://anrgusc.github.io/formal-verification/#benchmarks) · [Publications](https://anrgusc.github.io/formal-verification/#publications)

The Autonomous Networks Research Group at USC Viterbi builds open-source tools for machine-checked proofs and temporal model checking.

[How the tools fit together and what each proof assumes](ARCHITECTURE.md)

| Research area | Projects |
| --- | --- |
| Lean 4 for software | [RV2Lean](https://github.com/ANRGUSC/rv2lean) · [ARM2Lean](https://github.com/ANRGUSC/arm2lean) · [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean) · [Wasm2Lean](https://github.com/ANRGUSC/wasm2lean) · [python-lean](https://github.com/ANRGUSC/python-lean) |
| Rattle and AnTT | [Rattle2Rust](https://github.com/ANRGUSC/rattle2rust) · [AnTT2Lean](https://github.com/ANRGUSC/antt2lean) · [rattlec](https://github.com/ANRGUSC/rattlec) |
| Hardware verification | [Verilog2Lean](https://github.com/ANRGUSC/verilog2lean) |
| Temporal model checking | [stateright-tl](https://github.com/ANRGUSC/stateright-tl) · [stateright-frontends](https://github.com/ANRGUSC/stateright-frontends) |
| Requirements and evidence | [property-scout](https://github.com/ANRGUSC/property-scout) |
| Mathematical formalization | [proof-rosetta](https://github.com/ANRGUSC/proof-rosetta) · [constrained-math-english](https://github.com/ANRGUSC/constrained-math-english) |
| Embedded protocols | [espnow-protocols-rust](https://github.com/ANRGUSC/espnow-protocols-rust) |
| Proof tools and studies | [cLEANsheet](https://github.com/ANRGUSC/cLEANsheet) · [Fast Lean Prove](https://github.com/ANRGUSC/fast-lean-prove) · [Identify Protocol Theorems](https://github.com/ANRGUSC/identify-protocol-theorems) · [Lean engineering study](https://github.com/ANRGUSC/lean-engineering-study) |
| Systems and contracts | [Kafka through Envoy](https://github.com/ANRGUSC/kafka-envoy-mc) · [Soroban escrow](https://github.com/ANRGUSC/sdde) · [Stellar Smart Contract Benchmark](https://github.com/ANRGUSC/stellar-smartcontract-benchmark) |
| Mathematical case studies | [Metropolis escape](https://github.com/ANRGUSC/metropolis-escape-proofs) · [Markov block hierarchy](https://github.com/ANRGUSC/markov-block-hierarchy-proof-atlas) · [Restless matchings](https://github.com/ANRGUSC/restless-matchings) |

## Recent highlights

- [ARM2Lean: new ARM64 verification project](https://github.com/ANRGUSC/arm2lean) — Launched December 23, 2026, to verify compiled AArch64 functions in Lean 4 and connect selected machine-level proofs with RV2Lean. Initial expression checks, instruction-level proofs and a loop proof have documented scope and assumptions.

- [Rattle2Rust: ESP32-C3 energy meter](https://github.com/ANRGUSC/rattle2rust/tree/main/programs/energy-meter) — Rattle2Rust is now public under BSD 3-Clause. Its flagship ESP32-C3 energy meter connects Rattle contracts to Rust and checked RV32 machine-code evidence, with QEMU validation and explicitly documented hardware assumptions.
- [Adaptive explicit–symbolic checking](https://github.com/ANRGUSC/stateright-tl/tree/research/adaptive-smt/integration/adaptive-smt) — Research prototype comparing explicit BFS, incremental SMT and an automatic backend race on bounded components from Malachite, Raft and TCP Reno. The relative performance depends on the input domain, bounds and component; no whole-protocol claim.
- [Rattle and HTTP/1.1](https://anrgusc.github.io/stateright-frontends/rattle/case-studies/rattle-http1/) — A loopback study demonstrates why verified protocol-engine functions do not by themselves establish end-to-end communication behavior. A separate model-checking and integration evaluation confirms the distinction.
- [Property Scout 2.1](https://github.com/ANRGUSC/property-scout/blob/main/docs/extended.md) — Check branching-time recovery questions for explicitly approved finite models and compare the same hypotheses across revisions. Results remain scoped to the model and assumptions.
- [Where did the carry go?](https://anrgusc.github.io/verilog2lean/) — Interactive Verilog2Lean tutorial comparing lint, SMT model checking and mathematical theorem proving through a two-bit adder. Shows how to state the intended arithmetic and compose checked claims.
- [Wasm2Lean development evidence](https://github.com/ANRGUSC/wasm2lean/blob/main/docs/ADOPTION.md) — A normalized build of uutils cat has a conditional startup-to-normal-return theorem relating input bytes to output bytes; the independent replay passed. Whole-guest unconditional correctness and production release remain open.

## Site development

Run `python3 -m http.server 8000` in the repository root and open http://localhost:8000/. Edit `index.html` for the research sections and `main.js` for the project directory and visualization. GitHub Pages serves the root of `main` directly.

## Contributing

We welcome contributions, including AI-assisted work. See [CONTRIBUTING.md](CONTRIBUTING.md) for project-specific starting points and review guidelines.

## License

The [BSD 3-Clause License](LICENSE) covers the original website code only. Publications, text, images, logos, and linked projects retain their own terms.
