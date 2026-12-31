import CC2Lean
open CC2Lean
namespace D45
/-- The MWC192X multiplier. -/
def a2 : Nat := 0xff4e24dd418f5433
/-- Generator state: the digits x and y, then the carry c. -/
abbrev State := Nat × Nat × Nat
def load (s : List (BitVec 8)) : State := (le (slice s 0 8), le (slice s 8 8), le (slice s 16 8))
def store (s : State) : List (BitVec 8) := bytes 8 s.1 ++ bytes 8 s.2.1 ++ bytes 8 s.2.2
/-- The 64-bit number that the generator gives in a state. -/
def output (s : State) : Nat := s.2.1 ^^^ s.2.2
/-- One multiply-with-carry step: the new digit is `a2 * x + c` modulo 2^64, the rest is the carry. -/
def next (s : State) : State := (s.2.1, (a2 * s.1 + s.2.2) % 2 ^ 64, (a2 * s.1 + s.2.2) / 2 ^ 64)

/-- The low `w` bits of the output. -/
def number (w : Nat) (s : State) : Nat := output s % 2 ^ w
/-- Lemire's test, which makes the 52 letters equally likely. -/
def accepted (w : Nat) (s : State) : Bool := 2 ^ w % 52 ≤ 52 * number w s % 2 ^ w
/-- The first state, of the next `n`, whose number is accepted. -/
def draw (w : Nat) : Nat → State → Option State
  | 0, _ => none
  | n + 1, s => if accepted w s then some s else draw w n (next s)
/-- The code of letter `k` of A-Z a-z. -/
def letter (k : Nat) : Nat := if k < 26 then 65 + k else 97 + (k - 26)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [], [state, usize] => state.length == 24 && usize.length == 1 &&
      (draw 32 8 (load state)).isSome && (draw 64 8 (load state)).isSome
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [state, _], [state', [size]] => (size == 4 || size == 8) &&
      match draw (8 * size.toNat) 8 (load state) with
      | some s => o.ret.toNat == letter (52 * number (8 * size.toNat) s / 2 ^ (8 * size.toNat)) && state' == store (next s)
      | none => false
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[], [[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0], [0]]⟩, by decide⟩
end D45
