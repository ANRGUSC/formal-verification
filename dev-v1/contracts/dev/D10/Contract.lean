import CC2Lean
open CC2Lean
namespace D10
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [major], [[_, depth], types] => major.toNat ≤ 255 && depth.toNat ≤ 35 && types.length == 36 && types.headD 0 == 4
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [major], [[error, depth], types], [state', types'] =>
    let error' : BitVec 8 :=
      if error != 0 then error else if depth == 0 then 7
      else if (types.getD depth.toNat 0).toNat != major.toNat then 5 else 0
    o.ret == (if error' == 0 then 0 else 1) && state' == [error', depth] && types' == types
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[5], [[0, 1], 4 :: List.replicate 35 5]⟩, by decide⟩
end D10
