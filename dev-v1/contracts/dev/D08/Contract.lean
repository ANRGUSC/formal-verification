import CC2Lean
open CC2Lean
namespace D08
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len, cursor, error, depth, alloc, cxt], [out] =>
    cursor.toNat ≤ len.toNat && len.toNat ≤ 2^32 - 3 && error.toNat ≤ 255 && depth.toNat ≤ 35 && alloc.toNat ≤ 1 &&
    cxt.toNat < 2^32 && out.length == 19
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, o.regions with
  | [len, cursor, error, depth, alloc, cxt], [out] =>
    o.ret.toNat == (if error != 0 then error.toNat else if depth != 0 then 23 else if cursor != len then 21 else 0) &&
    out == bytes 4 alloc.toNat ++ bytes 4 (if alloc == 1 then cxt.toNat else 0) ++ [0] ++
      bytes 4 len.toNat ++ bytes 4 cursor.toNat ++ bytes 1 error.toNat ++ bytes 1 depth.toNat
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1, 0, 0, 1, 9], [List.replicate 19 0]⟩, by decide⟩
end D08
