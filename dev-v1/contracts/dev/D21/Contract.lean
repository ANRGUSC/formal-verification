import CC2Lean
open CC2Lean
set_option maxRecDepth 10000
namespace D21
structure Value where
  kind : Nat
  members : List Nat
  refs : Nat
def value (r : List (BitVec 8)) : Value :=
  ⟨(r.getD 0 0).toNat, ((slice r 1 2).map (·.toNat)).filter (· != 255), le (slice r 4 4)⟩
def valuesOf (m : Nat) (r : List (BitVec 8)) : List Value := (List.range m).map fun i => value (slice r (8 * i) 8)
/-- true, false and null are never counted or freed. -/
def Value.constant (v : Value) : Bool := 5 ≤ v.kind
def allRefs (vs : List Value) (items : List Nat) : List Nat := items ++ vs.flatMap (·.members)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [m, n], [values, items] => m.toNat ≤ 8 && n.toNat ≤ 16 && values.length == 8 * m.toNat && items.length == n.toNat &&
      let vs := valuesOf m.toNat values
      let refs := allRefs vs (items.map (·.toNat))
      items.all (·.toNat < m.toNat) &&
      vs.zipIdx.all fun (v, k) => v.kind < 8 && (v.kind < 2 || v.members.isEmpty) && v.members.all (fun c => k < c && c < m.toNat) &&
        if v.constant then v.refs == 2^32 - 1 else 1 ≤ v.refs && refs.count k ≤ v.refs && v.refs < 2^32 - 1
  | _, _ => false
/-- The values that die with the array, by index. Members come after their containers, so one pass in order settles it:
a value dies when the references dropped by the items and by dead containers are all it had. -/
def dead (vs : List Value) (items : List Nat) : List Nat :=
  vs.zipIdx.foldl (fun d (v, k) => if !v.constant && lost vs items d k == v.refs then d ++ [k] else d) []
where
  lost (vs : List Value) (items d : List Nat) (k : Nat) : Nat :=
    items.count k + ((d.filterMap (vs[·]?)).flatMap (·.members)).count k
def blocks (v : Value) : Nat :=
  if v.kind == 0 then 2 + v.members.length else if v.kind ≤ 2 then 2 else 1
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [m, _], [values, items], [values', items'] =>
    let vs := valuesOf m.toNat values
    let its := items.map (·.toNat)
    let d := dead vs its
    let after := vs.zipIdx.flatMap fun (v, k) =>
      slice values (8 * k) 3 ++ [if d.contains k then 1 else 0] ++
        bytes 4 (if v.constant then v.refs else v.refs - dead.lost vs its d k)
    o.ret.toNat == 2 + ((d.filterMap (vs[·]?)).map blocks).sum && values' == after && items' == items
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[1, 1], [[3, 255, 255, 0, 1, 0, 0, 0], [0]]⟩, by decide⟩
end D21
