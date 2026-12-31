import CC2Lean
open CC2Lean
namespace E00
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n], [buf, out] => n.toNat ≤ 16 && buf.length == n.toNat && out.length == 1
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [buf, _], [_, out] => o.ret.toNat == buf.count 0 && out == [buf.headD 0]
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0], [[], [0]]⟩, by decide⟩
end E00
