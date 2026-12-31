import CC2Lean
open CC2Lean
namespace D30
/-- One polynomial-division step for x^16 + x^12 + x^5 + 1, most significant bit first. -/
def step (c : BitVec 16) : BitVec 16 := if c.msb then (c <<< 1) ^^^ 0x1021#16 else c <<< 1
def crc (c : BitVec 16) (b : BitVec 8) : BitVec 16 := Nat.repeat step 8 (c ^^^ (b.zeroExtend 16 <<< 8))
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [c, b], [] => c.toNat < 2^16 && b.toNat < 2^8
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, o.regions with
  | [c, b], [] => o.ret == (crc (c.truncate 16) (b.truncate 8)).zeroExtend 64
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0xFFFF, 0x31], []⟩, by decide⟩
end D30
