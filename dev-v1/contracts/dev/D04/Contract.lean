import CC2Lean
open CC2Lean
namespace D04
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n], [f, buf] =>
    let w := le (slice f 13 1); let la := le (slice f 14 1); let ibs := le (slice f 15 2)
    f.length == 17 && buf.length == n.toNat && n.toNat ≤ 112 && 4 ≤ w && w ≤ 6 && 3 ≤ la && la < w &&
    1 ≤ ibs && ibs ≤ 32 && ibs + 2^w ≤ n.toNat
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions, o.regions with
  | [f, buf], [f', buf'] =>
    f' == splice f 0 (List.replicate 13 0) &&
    buf' == splice buf 0 (List.replicate (le (slice f 15 2) + 2^(le (slice f 13 1))) 0)
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[17], [[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 4, 3, 1, 0], List.replicate 17 5]⟩, by decide⟩
end D04
