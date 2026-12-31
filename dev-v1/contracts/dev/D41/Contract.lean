import CC2Lean
open CC2Lean
namespace D41
/-- `numbers` holds `count` values, `count ≤ 32`, in a region of at most 64 bytes. -/
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [count], [numbers] => count.toNat ≤ 32 && 2 * count.toNat ≤ numbers.length && numbers.length ≤ 64
  | _, _ => false
/-- The memory of the slice is the little-endian encoding of the values, which is what the region held. -/
def post (i : In) (o : Out) : Bool := o.ret == 0 && o.regions == i.regions
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0], [[]]⟩, by decide⟩
end D41
