import CC2Lean
open CC2Lean
namespace D37
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [a, b], [] => a.toNat < 2^32 && b.toNat < 2^32
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [a, b] => o.regions.isEmpty && o.ret.toNat == a.toNat * b.toNat / 2^32
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[3, 5], []⟩, by decide⟩
end D37
