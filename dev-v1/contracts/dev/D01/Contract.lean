import CC2Lean
open CC2Lean
namespace D01
/-- Big-endian value of a byte list. -/
def be (l : List (BitVec 8)) : Nat := le l.reverse
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [seed, cur, init, wait, other, fd, nread, sec, usec, pid], [data, out] =>
    data.length == 4 && out.length == 8 && seed.toNat < 2^32 && cur.toNat < 2^32 && other.toNat < 2^32 &&
    init.toNat ≤ 1 && wait.toNat < 256 && (fd.toNat < 2^31 || fd.toNat == 2^32 - 1) &&
    (nread.toNat ≤ 4 || nread.toNat == 2^32 - 1) && sec.toNat < 2^63 && usec.toNat < 1000000 &&
    0 < pid.toNat && pid.toNat < 2^31 &&
    (cur != 0 || init == 0 || (wait != 0 && other != 0))
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [seed, cur, init, wait, other, fd, nread, sec, usec, pid], [data, _], [data', out] =>
    let opened := fd.toNat < 2^31
    let random := opened && nread == 4
    let raw := if random then be data else (sec ^^^ usec ^^^ pid).toNat % 2^32
    let ours := cur == 0 && init == 0
    let generate := ours && seed == 0
    let flag (b : Bool) : BitVec 8 := if b then 1 else 0
    data' == data &&
    o.ret.toNat == (if cur != 0 then cur.toNat else if init != 0 then other.toNat
      else if seed != 0 then seed.toNat else if raw == 0 then 1 else raw) &&
    out == [flag (cur == 0 || init != 0), flag generate, flag (generate && opened), flag (generate && opened),
      flag (generate && !random), flag (generate && !random),
      if cur == 0 && init != 0 then wait.setWidth 8 else 0, 0]
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[1, 0, 0, 0, 0, 3, 4, 0, 0, 1], [[1, 2, 3, 4], [0, 0, 0, 0, 0, 0, 0, 0]]⟩, by decide⟩
end D01
