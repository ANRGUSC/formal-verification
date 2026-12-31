import CC2Lean
open CC2Lean
namespace D39
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len, n], [buf] => 2 ≤ len.toNat && len.toNat ≤ 64 && buf.length == len.toNat && n.toNat < 65536
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [_, n], [buf], [buf'] => o.ret == 0 && buf' == splice buf 0 (bytes 2 n.toNat).reverse
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[2, 0x1234], [[0, 0]]⟩, by decide⟩
end D39
