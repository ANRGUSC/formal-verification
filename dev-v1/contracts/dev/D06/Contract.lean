import CC2Lean
open CC2Lean
namespace D06
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n, idx, nb], [src] =>
    src.length == n.toNat && n.toNat ≤ 64 && nb.toNat < 2^32 && (nb == 0 || idx.toNat + min nb.toNat 8 ≤ n.toNat) && src.all (·.toNat ≤ 1)
  | _, _ => false
/-- Value of a list of bits, lowest first. -/
def value (l : List (BitVec 8)) : Nat := l.foldr (fun b v => b.toNat + 2 * v) 0
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [_, idx, nb], [src], [src'] => src' == src && o.ret.toNat == value (slice src idx.toNat (min nb.toNat 8))
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[3, 1, 2], [[0, 1, 1]]⟩, by decide⟩
end D06
