import CC2Lean
open CC2Lean
namespace D18
/-- Consecutive pairs of bytes: (type, extra references) for a node, (parent, member) for a link. -/
def pairs : List (BitVec 8) → List (Nat × Nat)
  | a :: b :: r => (a.toNat, b.toNat) :: pairs r
  | _ => []
/-- Object or array. -/
def container (t : Nat) : Bool := t ≤ 1
/-- `true`, `false` and `null` are static. -/
def static (t : Nat) : Bool := 5 ≤ t
/-- Which nodes are freed, given the answers for all earlier ones: the root, and each node whose every reference comes from a
freed container. -/
def freed (links : List (Nat × Nat)) : List (Nat × Nat) → List Bool → List Bool
  | [], acc => acc
  | (type, extra) :: r, acc =>
    let k := acc.length
    freed links r (acc ++ [!static type && (k == 0 || (extra == 0 &&
      links.all fun (p, c) => c != k || acc.getD p false))])
/-- Number of references that stay: the extra ones and those of containers that stay. -/
def remaining (links : List (Nat × Nat)) (gone : List Bool) (k extra : Nat) : Nat :=
  extra + links.countP fun (p, c) => c == k && !gone.getD p false
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n, m], [ns, ls, out] =>
    let vs := pairs ns
    let links := pairs ls
    n.toNat ≤ 8 && m.toNat ≤ 10 && ns.length == 2 * n.toNat && ls.length == 2 * m.toNat && out.length == 2 * n.toNat &&
    -- every link goes from a container to a later node, and every node after the root is a member of something
    (links.all fun (p, c) => p < c && c < n.toNat && ((vs[p]?).any fun v => container v.1)) &&
    (vs.zipIdx.all fun ((type, extra), k) => type ≤ 7 && extra ≤ 200 &&
      if k == 0 then extra == 0 else links.any fun (_, c) => c == k)
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.regions with
  | [ns, ls, _] =>
    let vs := pairs ns
    let links := pairs ls
    let gone := freed links vs []
    o.ret == 0 && o.regions == [ns, ls, vs.zipIdx.flatMap fun ((type, extra), k) =>
      if static type then [1, 255] else if gone.getD k false then [0, 0]
      else [1, BitVec.ofNat 8 (remaining links gone k extra)]]
  | _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[2, 2], [[0, 0, 2, 1], [0, 1, 0, 1], [0, 0, 0, 0]]⟩, by decide⟩
end D18
