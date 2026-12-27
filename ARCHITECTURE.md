# What each verification result covers

Start with the artifact you have. A solid arrow shows an input or transformation. A dotted arrow marks a comparison or a separate modeling step that needs its own justification.

```mermaid
flowchart TB
  r[Rattle subset] --> rr[Rattle2Rust]
  rr --> rs[no_std Rust]
  rs --> cc{Compiler and linker}
  c[C or Rust] --> cc
  cc --> rv[RV32 ELF]
  cc --> arm[AArch64 ELF]
  cc --> cm[Thumb ELF]
  rv --> rvl[RV2Lean]
  arm --> arml[ARM2Lean]
  cm --> cml[CortexM2Lean]
  an[AnTT fragment] --> atl[AnTT2Lean]
  wa[WebAssembly] --> wl[Wasm2Lean]
  sv[Verilog / SystemVerilog] --> yos[Yosys and lowering]
  yos --> vl[Verilog2Lean]
  rvl --> lean[Lean checks statements about a model]
  arml --> lean
  cml --> lean
  atl --> lean
  wl --> lean
  vl --> lean
  r -. separate finite model .-> fe[Stateright Frontends]
  h[Language harnesses] --> fe
  fe --> mc[Stateright or Stateright-TL]
  mc -. compare witnesses with the implementation .-> h
```

The compiler node shows possible target formats. Rattle2Rust's machine-code validation path uses RV32. Compiling a program for a different target requires new evidence. AnTT checking and finite-state exploration have independent inputs. A trace from one path does not automatically supply a theorem on another.

## Trust Boundary & Known Limitations

| Tool | What to check before reusing a result |
| --- | --- |
| [Rattle2Rust](https://github.com/ANRGUSC/rattle2rust) | Record the accepted source fragment, compiler, target, flags and final bytes. A no_std build can abort. Check arithmetic preconditions, divisor guards and index bounds in the theorem for the selected function. |
| [RV2Lean](https://github.com/ANRGUSC/rv2lean) | Trace ELF segment selection separately from the byte-to-dispatch argument. Match the load address, entry point, reachable instruction boundaries and machine assumptions. |
| [ARM2Lean](https://github.com/ANRGUSC/arm2lean) | Separate straight-line execution from ROM fetch. Check the N, Z, C and V flags, operand widths and addressing rules in the selected semantics. RV32 branches compare registers directly. |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean) | Select the ARMv6-M or ARMv7-M profile. Check halfword order, wide instruction boundaries, PC alignment, IT state and memory assumptions. An AArch64 proof cannot establish Thumb execution. |
| [AnTT2Lean](https://github.com/ANRGUSC/antt2lean) | Inspect the source fragment, exported statement and interpreted dependencies before replaying the generated declarations in Lean. Kernel acceptance alone cannot validate the exporter. |
| [Wasm2Lean](https://github.com/ANRGUSC/wasm2lean) | Identify the supported instructions, validation assumptions, host imports and memory model. A differential run checks its actual inputs. |
| [Verilog2Lean](https://github.com/ANRGUSC/verilog2lean) | Check the synthesized netlist, clock and reset model, initial state and sampling instant. Exercise the antecedent of each conditional assertion. Timing closure and physical clock crossings need separate analysis. |
| [Stateright Frontends](https://github.com/ANRGUSC/stateright-frontends) | Record bounds, fairness, environment choices and state identity. Equal fingerprints must preserve observations and future behavior. Replay a witness in the implementation when possible. |

## Combining results

For a claim about a real program, link each source revision to the exact binary digest, entry state, input domain and postcondition. Check that the next stage assumes only what the previous stage guarantees. Record external calls, unmodeled devices, and any error paths left outside the theorem. A theorem about a translated model and a successful differential test answer different questions.

For a change to the proof boundary, follow the [contributor guidance](CONTRIBUTING.md). Report theorem names and assumptions, kernel replay outcomes and empirical checks separately. Include a failing example that would expose a weakened claim.
