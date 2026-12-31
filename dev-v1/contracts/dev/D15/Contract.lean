import CC2Lean
open CC2Lean
namespace D15
/-- `errno` values: `112345678` is `MODBUS_ENOBASE`. -/
def EINVAL : Nat := 22
def ECONNRESET : Nat := 104
def ETIMEDOUT : Nat := 110
def ENOBASE : Nat := 112345678
def EMBXILVAL : Nat := ENOBASE + 3
def EMBBADDATA : Nat := ENOBASE + 13
def EMBBADEXC : Nat := ENOBASE + 14

def byte (l : List (BitVec 8)) (k : Nat) : Nat := (l.getD k 0).toNat
def be (n : Nat) : List (BitVec 8) := [BitVec.ofNat 8 (n / 256), BitVec.ofNat 8 n]

/-- The request: transaction, protocol 0, length 6, unit, function 4, address, count (big-endian). -/
def request (tid slave addr nb : Nat) : List (BitVec 8) :=
  be tid ++ be 0 ++ be 6 ++ [BitVec.ofNat 8 slave, 4] ++ be addr ++ be nb

/-- Length of the fixed part of a response with function code `f`: header 7, function 1, and the fields before any data. -/
def fixed (f : Nat) : Nat := if [5, 6, 15, 16].contains f then 12 else if f == 22 then 14 else 9
/-- Length of the data that follows: only read functions, report-id and write-and-read have a byte count. -/
def data (rx : List (BitVec 8)) : Nat := if byte rx 7 ≤ 4 || [17, 23].contains (byte rx 7) then byte rx 8 else 0

/-- Bytes taken from the connection, and the `errno` (or 0) of receiving one frame. `ending` is the `errno` if the bytes run out. -/
def receive (rx : List (BitVec 8)) (ending : Nat) : Nat × Nat :=
  let stop := (rx.length, ending)
  let a := fixed (byte rx 7)
  if rx.length < 8 || rx.length < a then stop
  else if a + data rx > 260 then (a, EMBBADDATA)
  else if rx.length < a + data rx then stop
  else (a + data rx, 0)

/-- `errno` (or 0) for a whole frame as the answer to a request for `nb` input registers under transaction `tid`. -/
def verdict (rx : List (BitVec 8)) (tid nb : Nat) : Nat :=
  if slice rx 0 4 != be tid ++ be 0 then EMBBADDATA
  else if byte rx 7 ≥ 128 then
    if byte rx 7 == 132 && byte rx 8 < 12 then ENOBASE + byte rx 8 else EMBBADEXC
  else if byte rx 7 == 4 && byte rx 8 == 2 * nb then 0 else EMBBADDATA

/-- Registers are big-endian on the wire and little-endian in `dest`. -/
def swap : List (BitVec 8) → List (BitVec 8)
  | a :: b :: r => b :: a :: swap r
  | _ => []

def pre (i : In) : Bool := match i.scalars, i.regions with
  | [_, _, addr, nb, slave, tid, sent, err, closed, chunk, debug, n], [rx, dest, out] =>
    addr.toNat < 2 ^ 16 && nb.toNat < 2 ^ 32 && slave.toNat < 256 && tid.toNat < 2 ^ 16 &&
    ((1 ≤ sent.toNat && sent.toNat ≤ 12) || sent.toNat == 2 ^ 32 - 1) && err.toNat < 2 ^ 31 &&
    closed.toNat ≤ 2 && (closed != 2 || err != 0) && debug.toNat < 256 &&
    1 ≤ chunk.toNat && chunk.toNat < 2 ^ 32 &&
    rx.length == n.toNat && n.toNat ≤ 300 && dest.length == 250 && out.length == 23
  | _, _ => false

def post (i : In) (o : Out) : Bool := match i.scalars, i.regions with
  | [noCtx, noDest, addr, nb, slave, tid, sent, err, closed, _, _, _], [rx, dest, out] =>
    let nb := nb.toNat
    let tid' := (tid.toNat + 1) % 2 ^ 16
    let fail := fun (e : Nat) (req : List (BitVec 8)) (t got sends : Nat) =>
      o.ret.toNat == 2 ^ 32 - 1 &&
      o.regions == [rx, dest, bytes 4 e ++ req ++ bytes 2 t ++ bytes 4 got ++ bytes 1 sends]
    if noCtx != 0 || noDest != 0 || nb < 1 || nb ≥ 2 ^ 31 then fail EINVAL (slice out 4 12) tid.toNat 0 0
    else if nb > 125 then fail EMBXILVAL (slice out 4 12) tid.toNat 0 0
    else
      let req := request tid' slave.toNat addr.toNat nb
      if sent.toNat > 12 then fail err.toNat req tid' 0 1
      else if sent.toNat < 12 then fail EMBBADDATA req tid' 0 1
      else
        let (got, e) := receive rx (if closed == 0 then ETIMEDOUT else if closed == 1 then ECONNRESET else err.toNat)
        if e != 0 then fail e req tid' got 1
        else if verdict rx tid' nb != 0 then fail (verdict rx tid' nb) req tid' got 1
        else o.ret.toNat == nb &&
          o.regions == [rx, splice dest 0 (swap (slice rx 9 (2 * nb))),
            bytes 4 0 ++ req ++ bytes 2 tid' ++ bytes 4 got ++ bytes 1 1]
  | _, _ => false
def contract : Contract := ⟨pre, post⟩
set_option maxRecDepth 100000 in
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[0, 0, 0, 1, 1, 0, 12, 0, 0, 1, 0, 0], [[], List.replicate 250 0, List.replicate 23 0]⟩, by decide⟩
end D15
