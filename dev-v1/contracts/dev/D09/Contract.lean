import CC2Lean
open CC2Lean
namespace D09
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [dict, len], [s] => dict.toNat < 2^32 && len.toNat < 2^32 && s.length == 62 && (s.getD 60 0).toNat ≤ 1
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [dict, len], [s], [s'] =>
    s' == splice (splice s 0 (([0, 2^32 - 1, 0, 0, dict.toNat, len.toNat, 0].map (bytes 4)).flatten)) 60 [0]
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 0], [List.replicate 62 0]⟩, by decide⟩
end D09
