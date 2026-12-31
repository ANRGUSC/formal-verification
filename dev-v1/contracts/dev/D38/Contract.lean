import CC2Lean
open CC2Lean
namespace D38
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n, padded], [] => n.toNat < 2^32 && padded.toNat < 256
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [n, padded] =>
      let full := 4 * ((n.toNat + 2) / 3)
      let len := if padded == 0 then (4 * n.toNat + 2) / 3 else full
      -- None is right if the length does not fit in 32 bits, and allowed if only the padded length does not.
      o.regions.isEmpty && ((len < 2^32 && o.ret.toNat == len) || (2^32 ≤ full && o.ret.toNat == 2^64 - 1))
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1], []⟩, by decide⟩
end D38
