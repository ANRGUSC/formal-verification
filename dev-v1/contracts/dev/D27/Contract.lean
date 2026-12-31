import CC2Lean
open CC2Lean
namespace D27
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [b, n, s], [frees] => b.toNat < 256 && n.toNat < 256 && s.toNat < 256 && frees.length == 5
  | _, _ => false
def once (exists_ : Bool) : BitVec 8 := if exists_ then 1 else 0
def post (i : In) (o : Out) : Bool := match i.scalars, o.regions with
  | [b, n, s], [frees] => o.ret == 0 && frees == [once (b != 0 && n != 0), once (b != 0 && s != 0), once (b != 0), 1, 0]
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1, 1], [[0, 0, 0, 0, 0]]⟩, by decide⟩
end D27
