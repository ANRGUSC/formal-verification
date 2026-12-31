import CC2Lean
open CC2Lean
namespace D05
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [cxt, mem, size, rptr, rlen], [out] =>
    cxt.toNat < 2^32 && mem.toNat < 2^32 && size.toNat < 2^32 && rptr.toNat < 2^32 && rlen.toNat < 2^32 && out.length == 24
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, o.regions with
  | [cxt, mem, size, rptr, rlen], [out] =>
    out == ([1, cxt.toNat, mem.toNat, size.toNat, rptr.toNat, rlen.toNat].map (bytes 4)).flatten
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 2, 3, 4, 5], [List.replicate 24 0]⟩, by decide⟩
end D05
