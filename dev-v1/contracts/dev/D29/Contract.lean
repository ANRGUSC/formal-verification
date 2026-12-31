import CC2Lean
open CC2Lean
namespace D29
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [a, b], [ctx, log] => a.toNat < 2^32 && b.toNat < 2^32 && ctx.length == 20 && log.length == 12
  | _, _ => false
/-- The descriptor is negative exactly when the top bit of its last byte is set. -/
def isOpen (s : List (BitVec 8)) : Bool := le s < 2^31
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [ctx, log], [ctx', log'] =>
    let s := slice ctx 4 4
    if isOpen s then o.ret == 2 && ctx' == splice ctx 4 [0xFF, 0xFF, 0xFF, 0xFF] && log' == [1] ++ s ++ [2] ++ [2] ++ s ++ [0]
    else o.ret == 0 && ctx' == ctx && log' == log
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 0], [List.replicate 20 0, List.replicate 12 0]⟩, by decide⟩
end D29
