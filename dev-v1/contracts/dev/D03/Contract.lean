import CC2Lean
open CC2Lean
namespace D03
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [err], [] => err.toNat ≤ 255
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, o.regions with
  | [err], [] => o.ret == if 20 ≤ err.toNat && err.toNat ≤ 39 then 1 else 0
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[20], []⟩, by decide⟩
end D03
