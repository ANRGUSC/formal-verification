import CC2Lean
open CC2Lean
namespace D32
/-- EMBBADSLAVE: the libmodbus error base 112345678 plus 17. -/
def badSlave : Nat := 112345695
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [debug, n], [req, rsp, out] => debug.toNat < 2^32 && 1 ≤ n.toNat && n.toNat ≤ 256 && rsp.length == n.toNat &&
      1 ≤ req.length && req.length ≤ 256 && out.length == 16
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [debug, _], [req, rsp, out], [req', rsp', out'] =>
      let asked := (req.headD 0).toNat
      let answered := (rsp.headD 0).toNat
      let accept := asked == 0 || answered == asked
      req' == req && rsp' == rsp &&
      o.ret.toNat == (if accept then 0 else 2^32 - 1) &&
      out' == (if accept then slice out 0 4 else bytes 4 badSlave) ++
        (if accept || debug == 0 then bytes 12 0 else bytes 4 1 ++ bytes 4 answered ++ bytes 4 asked)
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 1], [[1], [1], List.replicate 16 0]⟩, by decide⟩
end D32
