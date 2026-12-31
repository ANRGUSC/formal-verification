import CC2Lean
open CC2Lean
namespace D42
/-- `src` holds `count` two-byte values, `count ≤ 32`; `dst` has room for them and at most 64 bytes. -/
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [count], [src, dst] => count.toNat ≤ 32 && src.length == 2 * count.toNat &&
      2 * count.toNat ≤ dst.length && dst.length ≤ 64
  | _, _ => false
/-- Value `k` of a list of big-endian 16-bit values. -/
def value (src : List (BitVec 8)) (k : Nat) : Nat := le (slice src (2 * k) 2).reverse
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [count], [src, dst], [src', dst'] => o.ret == 0 && src' == src &&
      dst' == splice dst 0 ((List.range count.toNat).flatMap fun k => bytes 2 (value src k))
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0], [[], []]⟩, by decide⟩
end D42
