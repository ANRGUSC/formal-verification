import CC2Lean
open CC2Lean
namespace D47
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

def pre (i : In) : Bool := match i.scalars, i.regions with
  | [], [state] => state.length == 24
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [state], [state'] => o.ret.toNat == (if output (load state) % 2 == 0 then 1 else 0) && state' == store (next (load state))
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[], [[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0]]⟩, by decide⟩
end D47
