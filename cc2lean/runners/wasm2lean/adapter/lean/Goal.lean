import Wasm2Lean
import CC2Lean
/-! The shape of a requested contract over a Wasm module. No proofs. -/
open Wasm2Lean
namespace Goal
/-- the outcome is a normal return that satisfies `P` -/
def Meets {σ : Type} (r : FRes σ) (P : List Value → Store σ → Prop) : Prop := match r with | .ok vs st => P vs st | _ => False
def bytesAt (m : Mem) (a n : Nat) : List (BitVec 8) := (List.range n).map fun k => BitVec.ofNat 8 (m.bytes.get! (a + k)).toNat
def ret (n : Nat) : List Value → BitVec 64 | [.i32 v] => (v.setWidth n).setWidth 64 | [.i64 v] => v | _ => 0
end Goal
