import CC2Lean
open CC2Lean
set_option maxRecDepth 10000
namespace D26
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [_, id, fd, user, _, _, ok, junk], [out] => id.toNat < 2^32 && fd.toNat < 256 && user.toNat < 2^32 &&
      ok.toNat < 256 && junk.toNat < 256 && out.length == 48
  | _, _ => false
def flag (b : Bool) : BitVec 8 := if b then 1 else 0
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [deadline, id, fd, user, seqno, oom, ok, _], [out], [out'] =>
    let got := ok != 0
    let self := bytes 8 (if got then seqno + 1 else seqno).toNat ++ bytes 8 (if got then oom else oom + 1).toNat ++ [1, 1, 1]
    let transfer := bytes 8 deadline.toNat ++ bytes 8 seqno.toNat ++ bytes 4 (id.toNat / 2^7 % 2^22) ++
      bytes 4 user.toNat ++ [flag (fd != 0), 0, 0, 0, 1]
    o.ret == (if got then 1 else 0) && out' == splice out 0 (if got then self ++ transfer else self)
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 0, 0, 0, 0, 0, 1, 0], [List.replicate 48 0]⟩, by decide⟩
end D26
