import CC2Lean
open CC2Lean
namespace D07
/-- The (type, reference count) pairs of the elements. -/
def elements : List (BitVec 8) → List (Nat × Nat)
  | k :: c :: r => (k.toNat, c.toNat) :: elements r
  | _ => []
/-- Memory blocks owned by an element of each JSON type. -/
def blocks (kind : Nat) : Nat := [2, 3, 2, 1, 1].getD kind 0
/-- The element whose value slot `j` holds: itself, or the earlier one that a kind of 8 or more names. -/
def owner (es : List (Nat × Nat)) (j : Nat) : Nat := let k := (es.getD j (0, 0)).1; if k < 8 then j else k - 8
/-- The number of array slots that hold element `o`. -/
def slots (es : List (Nat × Nat)) (o : Nat) : Nat := (List.range es.length).countP (owner es · == o)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [self, rc, cap, n], [elems, out] =>
    self.toNat ≤ 8 && 0 < rc.toNat && rc.toNat < 2^32 && n.toNat ≤ cap.toNat && cap.toNat ≤ 16 &&
    elems.length == 2 * n.toNat && out.length == 16 + n.toNat &&
    let es := elements elems
    (List.range es.length).all fun j => let (k, c) := es.getD j (0, 0)
      if k ≤ 4 then slots es j ≤ c && c ≤ 254 else if k ≤ 7 then c == 255
      else c == 0 && k - 8 < j && (es.getD (k - 8) (8, 0)).1 < 8
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [self, rc, cap, n], [elems, _], [elems', out] =>
    let isArray := self == 1
    let es := elements elems
    let js := List.range es.length
    let count (j : Nat) := (es.getD j (0, 0)).2
    let released := js.filter fun j => owner es j == j && count j == slots es j
    elems' == elems && o.ret.toNat == (if isArray then 0 else 2^32 - 1) &&
    out == bytes 4 (if isArray then 0 else n.toNat) ++ bytes 4 cap.toNat ++ bytes 4 rc.toNat ++
      bytes 4 (if isArray then (released.map fun j => blocks (es.getD j (0, 0)).1).sum else 0) ++
      js.map fun j => let o := owner es j
        BitVec.ofNat 8 (if isArray && count o != 255 then count o - slots es o else count o)
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[1, 1, 8, 2], [[3, 1, 7, 255], List.replicate 18 0]⟩, by decide⟩
end D07
