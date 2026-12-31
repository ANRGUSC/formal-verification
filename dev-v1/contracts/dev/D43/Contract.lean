import CC2Lean
open CC2Lean
namespace D43
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len], [buf] => 8 ≤ len.toNat && len.toNat ≤ 64 && buf.length == len.toNat
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions with
  | [buf] => o.ret.toNat == le (buf.take 8).reverse && o.regions == i.regions
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[8], [[0,0,0,0,0,0,0,0]]⟩, by decide⟩
end D43
