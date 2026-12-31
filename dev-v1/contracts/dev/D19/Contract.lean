import CC2Lean
open CC2Lean
namespace D19
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [_, _, _, old, new], [data, out] =>
    old.toNat ≤ 64 && new.toNat ≤ 64 && data.length == old.toNat && out.length == 70
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions with
  | [native, hasPtr, fail, _, new], [data, out] =>
    let ptr := hasPtr != 0
    -- without a native realloc, size 0 means "free" and does not go to the allocator
    let release := native == 0 && new == 0
    let calls := if release then 0 else if native == 0 then 1 else 16
    let block := !release && fail == 0
    let freed := ptr && (release || block)
    let owned := if !ptr || release then [] else if block then data.take new.toNat else data
    o.ret.toNat == (if block then 1 else 0) &&
    o.regions == [data, splice out 0 (bytes 1 (if freed then 1 else 0) ++ bytes 1 calls ++ bytes 4 new.toNat ++ owned)]
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1, 0, 1, 2], [[7], List.replicate 70 0]⟩, by decide⟩
end D19
