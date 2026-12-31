import CC2Lean
open CC2Lean
namespace D35
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [ctx, mode], [state] => ctx.toNat < 256 && mode.toNat < 2^32 && state.length == 24
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [ctx, mode], [state], [state'] =>
      -- The mode is negative as an int exactly from 2^31 on. The manual promises EINVAL there.
      if ctx == 0 || 2^31 ≤ mode.toNat then o.ret.toNat == 2^32 - 1 && state' == splice state 0 (bytes 4 22)
      else o.ret == 0 && state' == splice state 16 (bytes 4 (mode.toNat % 256))
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 2], [List.replicate 24 0]⟩, by decide⟩
end D35
