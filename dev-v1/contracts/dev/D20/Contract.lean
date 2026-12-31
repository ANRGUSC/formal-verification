import CC2Lean
open CC2Lean
namespace D20
/-- Byte 15 of the header is `window_sz2`. -/
def window (h : List (BitVec 8)) : Nat := (h.getD 15 0).toNat
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [], [h] => h.length == 17 && 4 ≤ window h && window h ≤ 15
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions with
  | [h] => o.ret.toNat == 2 ^ window h && o.regions == [h]
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[], [[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,4]]⟩, by decide⟩
end D20
