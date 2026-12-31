import CC2Lean
open CC2Lean
namespace D40
/-- Position of a character in `./0123456789A..Za..z`. -/
def digit (b : BitVec 8) : Option Nat :=
  let c := b.toNat
  if 46 ≤ c ∧ c ≤ 57 then some (c - 46)
  else if 65 ≤ c ∧ c ≤ 90 then some (c - 65 + 12)
  else if 97 ≤ c ∧ c ≤ 122 then some (c - 97 + 38)
  else none
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n], [src, dst] => src.length == 4 && 3 ≤ n.toNat && n.toNat ≤ 32 && dst.length == n.toNat
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [src, dst], [src', dst'] =>
      let ds := src.map digit
      let value := ds.foldr (fun d v => d.getD 63 + 64 * v) 0
      let out := List.zipWith (fun d b => if d.isNone then 255 else b) ds (bytes 3 value)
      src' == src && dst' == splice dst 0 out && o.ret == (if ds.all Option.isSome then 0 else 1)
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[3], [[46, 46, 46, 46], [0, 0, 0]]⟩, by decide⟩
end D40
