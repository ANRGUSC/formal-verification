import CC2Lean
open CC2Lean
namespace D16
/-- Cut `data` into pieces of the given lengths. -/
def pieces : List Nat → List (BitVec 8) → List (List (BitVec 8))
  | [], _ => []
  | n :: r, d => d.take n :: pieces r (d.drop n)
def total (lens : List (BitVec 8)) : Nat := (lens.map (·.toNat)).sum
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [argc, seplen], [lens, data, sep, out] =>
    argc.toNat ≤ 8 && seplen.toNat ≤ 16 && lens.length == argc.toNat && total lens ≤ 128 &&
    data.length == total lens && sep.length == seplen.toNat && out.length == 256
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions with
  | [lens, data, sep, out] =>
    let joined := sep.intercalate (pieces (lens.map (·.toNat)) data)
    o.ret.toNat == joined.length && o.regions == [lens, data, sep, splice out 0 (joined ++ [0])]
  | _ => false
def contract : Contract := ⟨pre, post⟩
set_option maxRecDepth 100000 in
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 0], [[], [], [], List.replicate 256 0]⟩, by decide⟩
end D16
