import CC2Lean
open CC2Lean
namespace D23
def message (code : Int) : String :=
  if code == -1 then "Memory for processing UTF-8 data could not be allocated."
  else if code == -2 then "UTF-8 string is too long to be processed."
  else if code == -3 then "Invalid UTF-8 string"
  else if code == -4 then "Unassigned Unicode code point found in UTF-8 string."
  else if code == -5 then "Invalid options for UTF-8 processing chosen."
  else "An unknown error occurred while processing UTF-8 data."
def ascii (s : String) : List (BitVec 8) := s.toList.map fun c => BitVec.ofNat 8 c.toNat
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [e], [out] => e.toNat < 2^32 && out.length == 64
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [e], [out], [out'] =>
    let m := ascii (message (e.truncate 32).toInt)
    o.ret.toNat == m.length && out' == splice out 0 (m ++ [0])
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0], [List.replicate 64 0]⟩, by decide⟩
end D23
