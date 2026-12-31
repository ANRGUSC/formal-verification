import CC2Lean
open CC2Lean
namespace D02
/-- Payload length for each CAN FD data length code. -/
def lengths : List Nat := [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [null, dlc, rc, queue, cap], [payload, out] =>
    null.toNat ≤ 1 && dlc.toNat ≤ 15 && payload.length == lengths.getD dlc.toNat 0 && out.length == 21 &&
    0 < rc.toNat && rc.toNat < 2^28 && queue.toNat < 2^32 && cap.toNat < 2^32 && (null == 1 || queue != 0)
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [null, _, rc, queue, cap], [payload, _], [payload', out] =>
    let live := null == 0
    let freed := live && rc == 1
    payload' == payload &&
    out == bytes 4 (if freed then queue.toNat - 1 else queue.toNat) ++ bytes 4 cap.toNat ++
      bytes 4 (if freed then 1 else 0) ++ bytes 4 (if freed then payload.length else 0) ++
      bytes 4 (if live then rc.toNat - 1 else rc.toNat) ++ [1]
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[0, 1, 1, 1, 8], [[7], List.replicate 21 0]⟩, by decide⟩
end D02
