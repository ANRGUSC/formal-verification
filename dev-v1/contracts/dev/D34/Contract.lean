import CC2Lean
open CC2Lean
namespace D34
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [type, len, alloc, oom], [data, out] => type.toNat ≤ 4 && oom.toNat < 256 && len.toNat ≤ alloc.toNat && alloc.toNat ≤ 64 &&
      (type != 0 || len.toNat ≤ 31) && data.length == len.toNat && out.length == 74
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [_, len, _, oom], [data, out], [data', out'] =>
      let n := len.toNat
      let flags := if 1 ≤ n ∧ n ≤ 31 then 8 * n else 1
      data' == data &&
      if oom != 0 then o.ret == 0 && out' == out
      else o.ret == 1 && out' == splice out 0 (bytes 1 flags ++ bytes 4 n ++ bytes 4 n ++ data ++ [0])
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 0, 0, 0], [[], List.replicate 74 0]⟩, by decide⟩
end D34
