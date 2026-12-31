import CC2Lean
open CC2Lean
namespace D46
/-- The crypt alphabet: `.`, `/`, 0-9, A-Z, a-z. -/
def alphabet : List Nat :=
  [46, 47] ++ (List.range 10).map (48 + ·) ++ (List.range 26).map (65 + ·) ++ (List.range 26).map (97 + ·)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [len], [src, dst] => src.length == 3 && 4 ≤ len.toNat && len.toNat ≤ 64 && dst.length == len.toNat
  | _, _ => false
/-- Character for base-64 digit `k` of the little-endian value of `src`. -/
def char (src : List (BitVec 8)) (k : Nat) : BitVec 8 := BitVec.ofNat 8 (alphabet.getD (le src / 64 ^ k % 64) 0)
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [src, dst], [src', dst'] => o.ret == 0 && src' == src && dst' == splice dst 0 ((List.range 4).map (char src))
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[4], [[0,0,0], [0,0,0,0]]⟩, by decide⟩
end D46
