import CC2Lean
open CC2Lean
namespace D44
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [_, nbytes], [] => 1 ≤ nbytes.toNat && nbytes.toNat ≤ 8
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [val, nbytes] => o.ret.toNat == val.toNat % 256 ^ nbytes.toNat && o.regions == []
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 1], []⟩, by decide⟩
end D44
