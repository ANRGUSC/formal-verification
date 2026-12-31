import CC2Lean
open CC2Lean
namespace D17
/-! Boundary classes: START 0, OTHER 1, CR 2, LF 3, CONTROL 4, EXTEND 5, L 6, V 7, T 8, LV 9, LVT 10,
REGIONAL_INDICATOR 11, SPACINGMARK 12, PREPEND 13, ZWJ 14, EXTENDED_PICTOGRAPHIC 19, E_ZWG 20. -/
/-- GB4 and GB5: always a break beside one of these. -/
def control : List Nat := [2, 3, 4]
/-- GB6 to GB8 (Hangul syllables), GB11 (emoji ZWJ sequence) and GB12/13 (flags): pairs that stay together. -/
def pairs : List (Nat × Nat) :=
  [(6, 6), (6, 7), (6, 9), (6, 10), (9, 7), (9, 8), (7, 7), (7, 8), (10, 8), (8, 8), (20, 19), (11, 11)]
/-- No break between classes `l` and `t`. -/
def joined (l t : Nat) : Bool :=
  (l, t) == (2, 3) ||                                             -- GB3, CR LF
  (l != 0 && !control.contains l && !control.contains t &&        -- GB1, GB4, GB5
    (pairs.contains (l, t) || [5, 14, 12].contains t || l == 13)) -- GB6-8, GB9, GB9a, GB9b, GB11-13
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [l, t], [] => l.toNat ≤ 20 && t.toNat ≤ 20
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars with
  | [l, t] => o.ret.toNat == (if joined l.toNat t.toNat then 0 else 1) && o.regions == []
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[2, 3], []⟩, by decide⟩
end D17
