import Wasm2Lean.Run
import Contracts
/-! Runs the frozen calls in the tool's reference semantics on the decoded file and prints result, memory size and every
changed byte. The last column has the frozen contract decide the same run. Not part of any proof. -/
open Wasm2Lean
def hx (n : Nat) : Char := if n < 10 then Char.ofNat (48 + n) else Char.ofNat (87 + n)
def diff (a b : ByteArray) : String := Id.run do
  let mut s := ""; let mut open' := false
  for i in [0:b.size] do
    let y := b.get! i
    if y != (if i < a.size then a.get! i else 0) then
      if !open' then s := s ++ (if s.isEmpty then "" else " ") ++ s!"{i}:"
      open' := true; s := (s.push (hx (y.toNat / 16))).push (hx (y.toNat % 16))
    else open' := false
  return s
def readAt (b : ByteArray) (w : String) : List (BitVec 8) := match w.splitOn ":" with
  | [a, n] => (List.range n.toNat!).map fun k => BitVec.ofNat 8 (b.get! (a.toNat! + k)).toNat
  | _ => []
def main (args : List String) : IO UInt32 := do
  let [id, wasm, cases, cps] := args | return 2
  let some c := contracts.lookup id | return 2
  let data ← IO.FS.readBinFile wasm
  let some m := decode (data.toList.map (·.toNat)) | IO.println "decode failed"; return 1
  if m.start.isSome || !m.imports.isEmpty then IO.println "start function or imports"; return 1
  let st0 := m.initStore ()
  let nm := (s!"cc2lean_{id}").toUTF8.toList.map (·.toNat)
  let some e := m.exports.find? (fun e => e.kind = 0 ∧ e.name = nm) | IO.println "no export"; return 1
  for l in (← IO.FS.readFile cases).splitOn "\n" |>.filter (· ≠ "") do
    let [av, addr, hex, scal, regs, bits] := l.splitOn "|" | IO.println "bad line"; return 1
    let before := applyWrite st0.mem.bytes s!"{addr}:{hex}"
    let regions := fun b => (regs.splitOn " ").filter (· ≠ "") |>.map (readAt b)
    let i : CC2Lean.In := ⟨(scal.splitOn " ").filter (· ≠ "") |>.map (fun x => BitVec.ofNat 64 x.toNat!), regions before⟩
    let st : Store Unit := ⟨⟨applyWrite before "0:", st0.mem.maxPages⟩, st0.globals, st0.world⟩
    let r := runInvoke (cps == "cps") (trapHost nanX86) m e.idx ((av.splitOn " ").filter (· ≠ "") |>.filterMap parseValue) st
    let show' (s : String) (st' : Store Unit) (post : String) := s!"{s}|{st'.mem.bytes.size}|{diff before st'.mem.bytes}|{if c.pre i then "pre" else "nopre"} {post}"
    IO.println <| match r with
      | .ok vs st' =>
        let ret := match vs with | [.i32 v] => v.toNat | [.i64 v] => v.toNat | _ => 0
        show' ("ok " ++ " ".intercalate (vs.map Value.show)) st' (if c.post i ⟨BitVec.ofNat 64 (ret % 2 ^ bits.toNat!), regions st'.mem.bytes⟩ then "post" else "nopost")
      | .trap st' => show' "trap " st' "nopost"
      | .exit .. => "exit" | .oof => "oof" | .invalid => "invalid" | .unsupported => "unsupported"
  return 0
