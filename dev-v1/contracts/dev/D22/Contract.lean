import CC2Lean
open CC2Lean
set_option maxRecDepth 10000
namespace D22
def ones : List (BitVec 8) := [0xFF, 0xFF, 0xFF, 0xFF]
/-- What the source field shows of a name: all of it if it fits, otherwise dots and its end. -/
def shown (name : List (BitVec 8)) : List (BitVec 8) :=
  if name.length < 80 then name else [0x2E, 0x2E, 0x2E] ++ name.drop (name.length - 76)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [e, s], [source, error] => e.toNat < 256 && s.toNat < 256 && error.length == 252 &&
      1 ≤ source.length && source.length ≤ 128 && source.idxOf 0 + 1 == source.length
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [e, s], [source, error], [source', error'] =>
    let name := if s == 0 then [] else shown source.dropLast
    let new := splice (splice (splice error 0 (ones ++ ones ++ [0, 0, 0, 0])) 12 (name ++ [0])) 92 [0]
    o.ret == 0 && source' == source && error' == if e == 0 then error else new
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1], [[0x61, 0], List.replicate 252 0]⟩, by decide⟩
end D22
