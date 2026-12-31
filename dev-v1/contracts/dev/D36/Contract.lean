import CC2Lean
open CC2Lean
namespace D36
def int32 (x : BitVec 64) : Int := (x.truncate 32).toInt
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [val, div], [] => val.toNat < 2^32 && div.toNat < 2^32 && 0 < int32 div
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [val, div] => o.regions.isEmpty &&
      (o.ret.truncate 32).toInt == int32 val / int32 div && ((o.ret >>> 32).truncate 32).toInt == int32 val % int32 div
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[7, 400], []⟩, by decide⟩
end D36
