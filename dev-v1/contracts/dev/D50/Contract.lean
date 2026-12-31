import CC2Lean
open CC2Lean
namespace D50
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [year], [] => year.toNat < 2 ^ 32
  | _, _ => false
/-- The Gregorian leap-year rule. -/
def leap (y : Int) : Bool := y % 400 == 0 || (y % 4 == 0 && y % 100 != 0)
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [year] => o.ret.toNat == (if leap (year.setWidth 32).toInt then 1 else 0) && o.regions == []
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[2000], []⟩, by decide⟩
end D50
