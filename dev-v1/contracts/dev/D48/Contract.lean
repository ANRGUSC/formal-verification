import CC2Lean
open CC2Lean
namespace D48
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len, n, nbytes], [buf] => len.toNat ≤ 64 && buf.length == len.toNat &&
      1 ≤ nbytes.toNat && nbytes.toNat ≤ 8 && nbytes.toNat ≤ len.toNat && n.toNat < 256 ^ nbytes.toNat
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [_, n, nbytes], [buf], [buf'] => o.ret == 0 && buf' == splice buf 0 (bytes nbytes.toNat n.toNat)
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 0, 1], [[0]]⟩, by decide⟩
end D48
