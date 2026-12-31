import CC2Lean
open CC2Lean
set_option maxRecDepth 10000
namespace D28
abbrev Bytes := List (BitVec 8)
def byte (l : Bytes) (k : Nat) : Nat := (l.getD k 0).toNat
def i64 (l : Bytes) (off : Nat) : Int := (BitVec.ofNat 64 (le (slice l off 8))).toInt
def records (size n : Nat) (l : Bytes) : List Bytes := (List.range n).map fun k => slice l (size * k) size
def b8 (n : Nat) : BitVec 8 := BitVec.ofNat 8 n
def pad (n : Nat) (l : Bytes) : Bytes := (l ++ List.replicate n 0).take n
/-- A set of small numbers as a bit mask. -/
def mask (l : List Nat) : BitVec 8 := b8 (l.map (2 ^ ·)).sum
def insertBy (lt : α → α → Bool) (x : α) : List α → List α
  | [] => [x]
  | y :: l => if lt x y then x :: y :: l else y :: insertBy lt x l
def sortBy (lt : α → α → Bool) (l : List α) : List α := l.foldl (fun s x => insertBy lt x s) []

/-! ## Input -/
structure Sub where
  kind : Nat
  port : Nat
  timeout : Int
def sub (r : Bytes) : Sub := ⟨byte r 0, le (slice r 1 2), i64 r 3⟩
structure Session where
  owner : Nat
  node : Nat
  /-- when the last transfer was admitted, the least number if none was -/
  last : Int
  /-- priority and start time of each transfer being received -/
  slots : List (Nat × Int)
def never : Int := -2^63
def session (r : Bytes) : Session :=
  let last := i64 r 2
  ⟨byte r 0, byte r 1, last, (List.range 8).filterMap fun p =>
    let age := le (slice r (10 + 4 * p) 4)
    if age == 2^32 - 1 then none else some (p, last - age)⟩
structure Frame where
  dlc : Nat
  tag : Nat
  /-- references the application holds already -/
  extra : Nat
structure Transfer where
  id : Nat
  deadline : Int
  fd : Nat
  /-- a frame has departed already -/
  departed : Bool
  /-- how many of the last frames each interface has yet to send -/
  left : List Nat
  frames : List Frame
def transfer (r : Bytes) : Transfer :=
  let left := [byte r 13, byte r 14]
  ⟨le (slice r 0 4), i64 r 4, byte r 12 % 2, byte r 12 / 2 == 1, left,
    (records 3 (max (byte r 13) (byte r 14)) (r.drop 15)).map fun f => ⟨byte f 0, byte f 1, byte f 2⟩⟩
def portLimit (kind : Nat) : Nat := if kind == 0 || kind == 4 then 0xFFFF else if kind == 1 then 8191 else if kind ≤ 3 then 511 else 255
def distinct [BEq α] (l : List α) : Bool := l.all (l.count · == 1)
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [now, ready, node, cap, flags, a0, a1, nsub, nses, ntx], [subs, sessions, transfers, out] =>
    now.toNat < 2^63 && ready.toNat < 256 && node.toNat < 128 && cap.toNat ≤ 8 && flags.toNat < 16 && a0.toNat < 256 && a1.toNat < 256 &&
    nsub.toNat ≤ 4 && nses.toNat ≤ 2 && ntx.toNat ≤ 4 && out.length == 534 &&
    subs.length == 11 * nsub.toNat && sessions.length == 42 * nses.toNat && transfers.length == 24 * ntx.toNat &&
    (let subs := (records 11 nsub.toNat subs).map sub
     let sessions := (records 42 nses.toNat sessions).map session
     subs.all (fun s => s.kind < 7 && s.port ≤ portLimit s.kind && 0 ≤ s.timeout) && distinct (subs.map fun s => (s.kind, s.port)) &&
     sessions.all (fun s => s.owner < nsub.toNat && s.node < 128 && (0 ≤ s.last || (s.last == never && s.slots.isEmpty)) &&
       s.slots.all (0 ≤ ·.2)) && distinct (sessions.map fun s => (s.owner, s.node))) &&
    ((records 24 ntx.toNat transfers).all fun r =>
      let t := transfer r
      t.id < 2^22 && byte r 12 ≤ 3 && t.left.all (· ≤ 3) && t.left.any (· > 0) &&
        t.frames.all fun f => 1 ≤ f.dlc && f.dlc ≤ (if t.fd == 1 then 15 else 8) && f.extra ≤ 100)
  | _, _ => false

/-! ## Acceptance filters -/
abbrev Filter := BitVec 32 × BitVec 32  -- identifier and mask
/-- The filter for one subscription. Kinds: 0 message (16-bit id), 1 message (13-bit id), 2 response, 3 request, and the
legacy 4 message, 5 response, 6 request. -/
def filterFor (node : Nat) (kind port : Nat) : Filter :=
  let n (x : Nat) := BitVec.ofNat 32 x
  match kind with
  | 0 => (n (port * 2^8 + 2^7), 0x03FFFF80)
  | 1 => (n (port * 2^8), 0x029FFF80)
  | 2 => (n (2^25 + port * 2^14 + node * 2^7), 0x03FFFF80)
  | 3 => (n (2^25 + 2^24 + port * 2^14 + node * 2^7), 0x03FFFF80)
  | 4 => (n (port * 2^8), if port ≤ 3 then 0x380 else 0x00FFFF80)
  | 5 => (n (port * 2^16 + node * 2^8 + 2^7), 0x00FFFF80)
  | _ => (n (port * 2^16 + 2^15 + node * 2^8 + 2^7), 0x00FFFF80)
/-- The strongest filter that passes all that either passes. -/
def fuse (a b : Filter) : Filter := let m := a.2 &&& b.2 &&& ~~~(a.1 ^^^ b.1); (a.1 &&& m, m)
def rank (f : Filter) : Nat := ((List.range 32).filter f.2.getLsbD).length
def covers (a b : Filter) : Bool := a.2 &&& ~~~b.2 == 0 && b.1 &&& a.2 == a.1
/-- Add a filter. When all `cap` places are taken, fuse the pair that stays strongest, the last such pair in order. -/
def addFilter (cap : Nat) (l : List Filter) (f : Filter) : List Filter :=
  if l.length < cap then l ++ [f] else
  let all := l ++ [f]
  let n := l.length
  let at_ (k : Nat) := all.getD k (0, 0)
  let pairs := (List.range n).flatMap fun i => ((List.range (n + 1)).filter (i < ·)).map fun j => (i, j)
  let (i, j) := pairs.foldl (fun best p => if rank (fuse (at_ p.1) (at_ p.2)) ≥ rank (fuse (at_ best.1) (at_ best.2)) then p else best) (0, 1)
  ((all.set i (fuse (at_ i) (at_ j))).set j f).take n
def filters (node cap : Nat) (subs : List Sub) : List Filter :=
  let ordered := sortBy (fun a b => a.kind < b.kind || (a.kind == b.kind && a.port < b.port)) subs
  let l := (ordered.map fun s => filterFor node s.kind s.port).foldl (addFilter cap) []
  -- Heartbeat and NodeStatus must always pass
  [filterFor node 1 7509, filterFor node 4 341].foldl (fun (l : List Filter) (f : Filter) => if l.any (fun g => covers g f) then l else addFilter cap l f) l

/-! ## Received transfers -/
/-- What becomes of the session that was idle longest: priorities dropped, priorities kept, session dropped. -/
def tidy (now : Int) (timeout : Int) (s : Session) : List Nat × List Nat × Bool :=
  let (old, kept) := s.slots.partition fun x => x.2 < now - max 30000000 timeout
  (old.map (·.1), kept.map (·.1), kept.isEmpty && s.last < now - timeout)

/-! ## Transmission -/
/-- What an interface has to send: transfer and frame numbers, smallest identifier first, then oldest transfer first. -/
def queue (ts : List (Transfer × Nat)) (iface : Nat) : List (Transfer × Nat × Nat) :=
  (sortBy (fun (a b : Transfer × Nat) => a.1.id < b.1.id || (a.1.id == b.1.id && a.2 < b.2)) ts).flatMap fun (t, k) =>
    let n := t.frames.length
    ((List.range n).filter (n - t.left.getD iface 0 ≤ ·)).map fun j => (t, k, j)
def sizes : List Nat := [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]
def call (node iface : Nat) (x : Transfer × Nat × Nat) : Bytes :=
  let (t, k, j) := x
  let f := t.frames.getD j ⟨0, 0, 0⟩
  [b8 iface, b8 k, b8 t.fd, b8 (sizes.getD f.dlc 0), b8 f.tag] ++ bytes 4 (t.id * 2^7 + node) ++ bytes 8 (BitVec.ofInt 64 t.deadline).toNat

/-! ## Outcome -/
def outcome (now : Int) (ready node cap flags : Nat) (accept : List Nat) (subs : List Sub) (sessions : List Session)
    (transfers : List Transfer) : Bytes :=
  let run := flags.testBit 3
  let ts := transfers.zipIdx
  -- filters
  let dirty := flags.testBit 0
  let try_ := run && dirty && cap != 0
  let applied := try_ && flags.testBit 1
  let fl := if applied then filters node cap subs else []
  let still := dirty && (!run || (try_ && !(applied && flags.testBit 2)))
  -- sessions
  let ses : List (List Nat × List Nat × Bool) := sessions.zipIdx.map fun (s, k) =>
    if run && k == 0 then tidy now ((subs.getD s.owner ⟨0, 0, 0⟩).timeout) s else ([], s.slots.map Prod.fst, false)
  let sesLeft := (ses.zipIdx.filter (!·.1.2.2)).map (·.2)
  -- transfers
  let expired (t : Transfer) : Bool := run && t.deadline < now
  let live := ts.filter (!expired ·.1)
  let sent (i : Nat) := if run && ready.testBit i then (queue live i).take (accept.getD i 0) else []
  let tried (i : Nat) := if run && ready.testBit i then (queue live i).take (accept.getD i 0 + 1) else []
  let calls := (tried 0).map (call node 0) ++ (tried 1).map (call node 1)
  let sentOf (i k : Nat) : List Nat := ((sent i).filter (·.2.1 == k)).map (·.2.2)
  let left (i : Nat) (t : Transfer) (k : Nat) : Nat := if expired t then 0 else t.left.getD i 0 - (sentOf i k).length
  let gone (t : Transfer) (k : Nat) : Bool := left 0 t k == 0 && left 1 t k == 0
  -- references to a frame: the application's old ones, those of interfaces still to send it, and one per accepted send if the tag is odd
  let refs (t : Transfer) (k j : Nat) (f : Frame) : Nat :=
    f.extra + ((List.range 2).map fun i => (if t.frames.length - left i t k ≤ j then 1 else 0) + (if f.tag % 2 == 1 && (sentOf i k).contains j then 1 else 0)).sum
  let allRefs := ts.map fun (t, k) => t.frames.zipIdx.map fun (f, j) => refs t k j f
  let showT := (ts.zip allRefs).flatMap fun ((t, k), r) =>
    (if gone t k then [1, 0, 0, 0] else [0, if t.departed || !(sentOf 0 k ++ sentOf 1 k).isEmpty then 1 else 0, b8 (left 0 t k), b8 (left 1 t k)]) ++
      pad 3 (r.map fun n => if n == 0 then 128 else b8 n)
  let kept := ts.filter fun (t, k) => !gone t k
  let names (l : List (Transfer × Nat)) : Bytes := pad 4 (l.map fun x => b8 (x.2 + 1))
  let byId := sortBy (fun (a b : Transfer × Nat) => a.1.id < b.1.id || (a.1.id == b.1.id && a.2 < b.2)) kept
  let byDeadline := sortBy (fun (a b : Transfer × Nat) => a.1.deadline < b.1.deadline || (a.1.deadline == b.1.deadline && a.2 < b.2)) kept
  [0, if still then 1 else 0, if try_ && !applied then 1 else 0, b8 (ts.filter (expired ·.1)).length, b8 ((allRefs.flatten.filter (· != 0)).length),
    b8 calls.length, if applied then 1 else 0, b8 fl.length] ++
  pad 64 (fl.flatMap fun f => bytes 4 f.1.toNat ++ bytes 4 f.2.toNat) ++
  pad 28 showT ++
  names (byId.filter fun (t, k) => left 0 t k != 0) ++ names (byId.filter fun (t, k) => left 1 t k != 0) ++ names byDeadline ++ names kept ++
  pad 6 (ses.flatMap fun (old, left, dropped) => [if dropped then 1 else 0, mask old, mask left]) ++
  pad 2 (sesLeft.map fun k => b8 (k + 1)) ++ pad 2 (ses.map fun x => if x.2.2 then 0 else 1) ++
  pad 408 calls.flatten
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [now, ready, node, cap, flags, a0, a1, nsub, nses, ntx], [subs, sessions, transfers, _], [subs', sessions', transfers', out'] =>
    o.ret == 0 && subs' == subs && sessions' == sessions && transfers' == transfers &&
    out' == outcome now.toInt ready.toNat node.toNat cap.toNat flags.toNat [a0.toNat, a1.toNat]
      ((records 11 nsub.toNat subs).map sub) ((records 42 nses.toNat sessions).map session) ((records 24 ntx.toNat transfers).map transfer)
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[0, 3, 1, 0, 8, 1, 1, 0, 0, 0], [[], [], [], List.replicate 534 0]⟩, by decide⟩
end D28
