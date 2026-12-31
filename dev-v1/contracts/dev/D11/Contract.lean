import CC2Lean
open CC2Lean
namespace D11
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n], [msg, c] => n.toNat < 2 ^ 32 && msg.length ≤ 260 && c.length == 20
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [n] => o.ret == n && o.regions == i.regions
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0], [[], List.replicate 20 0]⟩, by decide⟩
end D11
