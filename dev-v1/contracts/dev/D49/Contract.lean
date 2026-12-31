import CC2Lean
open CC2Lean
namespace D49
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len, nbytes], [buf] => len.toNat ≤ 64 && buf.length == len.toNat &&
      1 ≤ nbytes.toNat && nbytes.toNat ≤ 8 && nbytes.toNat ≤ len.toNat
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions with
  | [_, nbytes], [buf] => o.ret.toNat == le (buf.take nbytes.toNat) && o.regions == i.regions
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1], [[0]]⟩, by decide⟩
end D49
