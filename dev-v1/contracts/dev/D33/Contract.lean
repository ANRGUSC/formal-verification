import CC2Lean
open CC2Lean
namespace D33
/-- The subscriptions of the tree at `k` from left to right, as (port-ID, number). `none` if a node does not exist or the tree is deeper than `fuel`. -/
def inorder (nodes : List (BitVec 8)) : Nat → Nat → Option (List (Nat × Nat))
  | 0, k => if k == 255 then some [] else none
  | fuel + 1, k =>
    if k == 255 then some []
    else match slice nodes (4 * k) 4 with
      | [p0, p1, l, r] =>
        match inorder nodes fuel l.toNat, inorder nodes fuel r.toNat with
        | some a, some b => some (a ++ (p0.toNat + 256 * p1.toNat, k) :: b)
        | _, _ => none
      | _ => none
def increasing : List (Nat × Nat) → Bool
  | a :: b :: r => a.1 < b.1 && increasing (b :: r)
  | _ => true
/-- The subscriptions of one kind. -/
def subs (roots nodes : List (BitVec 8)) (kind : Nat) : Option (List (Nat × Nat)) := inorder nodes 16 (roots.getD kind 255).toNat
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [node, dst, kind, port, n], [roots, nodes] =>
      let trees := (List.range 7).map (subs roots nodes)
      node.toNat < 256 && dst.toNat < 256 && kind.toNat < 7 && port.toNat < 65536 && n.toNat ≤ 16 &&
      roots.length == 7 && nodes.length == 4 * n.toNat &&
      trees.all (fun t => match t with | some l => increasing l | none => false) &&
      decide ((trees.flatMap fun t => (t.getD []).map (·.2)).Nodup)
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions with
  | [node, dst, kind, port, _], [roots, nodes] =>
      let hit := if dst == 255 || dst == node then ((subs roots nodes kind.toNat).getD []).find? (·.1 == port.toNat) else none
      o.regions == i.regions && o.ret.toNat == (match hit with | some s => s.2 | none => 2^32 - 1)
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 255, 0, 7, 0], [List.replicate 7 255, []]⟩, by decide⟩
end D33
