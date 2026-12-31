import CC2Lean
open CC2Lean
namespace D12
/-! ## Reading CBOR
A pre-order reader of RFC 8949 data with the limits and error codes of QCBOR: 4 tag numbers an item, 4 distinct tag
numbers above 65530, 35 levels, 65534 array items, 32767 map entries, no string allocator and no float hardware.
Offsets are not stored; `s` is always the unread input, so an offset is the input's length minus `s.length`. -/

/-- Error codes of `QCBORError`. Codes 20 to 39 mean "not well-formed", codes 30 to 59 end any traversal. -/
def badType7 := 20
def unsupported := 22
def badInt := 24
def hitEnd := 31
def badBreak := 32
def nestingTooDeep := 41
def tooLong := 42
def stringTooLong := 43
def badExpMant := 44
def noAllocator := 45
def labelType := 47
def badTagContent := 48
def tooManyTags := 60
def unexpectedType := 61
def duplicateLabel := 62
def intOverflow := 64
def dateOverflow := 65
def noMoreItems := 67
def labelNotFound := 68
def signConversion := 69
def rangeError := 70
def noFloatHw := 75
def fatal (c : Nat) : Bool := 30 ≤ c && c ≤ 59
def notWellFormed (c : Nat) : Bool := 20 ≤ c && c ≤ 39

/-- The data types used below, numbered as `QCBOR_TYPE_...`: 2 int64, 3 uint64, 4 array, 5 map, 6 byte string, 7 text,
9 and 10 positive and negative bignum, 12 epoch date, 13 simple, 14 to 16 decimal fraction with an integer, positive
bignum and negative bignum mantissa, 17 to 19 the same for big floats, 27 double, 31 break, 78 epoch days, 254 tag. -/
structure Item where
  typ : Nat := 0
  int : Int := 0                         -- integer, tag number, exponent
  str : List (BitVec 8) := []            -- string or bignum mantissa
  after : Nat := 0                       -- unread bytes after a string
  count : Option Nat := some 0           -- members of an array or map, `none` if of indefinite length
  tags : List Nat := []                  -- innermost first
  label : Option (Int ⊕ (Nat × List (BitVec 8))) := none  -- integer, or string with its type
  level : Nat := 0                       -- number of open arrays and maps around it
  mant : Int := 0                        -- integer mantissa
  short : Bool := false                  -- an exponent/mantissa array had fewer than two members

/-- An open array or map: is it a map, how many members are left, was it entered with QCBORDecode_EnterMap/EnterArray? -/
structure Level where
  map : Bool
  left : Option Nat
  entered : Bool := false
structure St where
  s : List (BitVec 8)
  open_ : List Level := []               -- innermost first
  seen : List Nat := []                  -- distinct tag numbers above 65530
  broken : Bool := false                 -- the item after the last one read, not that one, is in error

def isAgg (t : Nat) : Bool := t == 4 || t == 5
def bigEndian (l : List (BitVec 8)) : Nat := l.foldl (fun a b => 256 * a + b.toNat) 0

/-- One head, with the content of a definite-length string. `sizeMax` is the target's SIZE_MAX.
Gives an error code (0 for none), the item, and the input after it. -/
def atom (sizeMax : Nat) : List (BitVec 8) → Nat × Item × List (BitVec 8)
  | [] => (hitEnd, {}, [])
  | b :: r =>
    let major := b.toNat / 32
    let ai := b.toNat % 32
    let k := if 24 ≤ ai && ai ≤ 27 then 2 ^ (ai - 24) else 0
    let indef := ai == 31
    if 28 ≤ ai && ai ≤ 30 then (unsupported, {}, r)
    else if r.length < k then (hitEnd, {}, [])
    else
      let arg := if k == 0 then ai else bigEndian (r.take k)
      let r := r.drop k
      match major with
      | 0 => if indef then (badInt, {}, r) else (0, { typ := if arg < 2 ^ 63 then 2 else 3, int := arg }, r)
      | 1 => if indef then (badInt, {}, r) else if arg < 2 ^ 63 then (0, { typ := 2, int := -1 - arg }, r) else (intOverflow, {}, r)
      | 6 => if indef then (badInt, {}, r) else (0, { typ := 254, int := arg }, r)
      | 7 =>
        if ai == 24 && arg < 32 then (badType7, {}, r)
        else (0, { typ := if 25 ≤ ai && ai ≤ 27 then 27 else if 20 ≤ ai && ai != 24 then ai else 13 }, r)
      | 4 => if indef then (0, { typ := 4, count := none }, r)
             else if arg > 65534 then (tooLong, {}, r) else (0, { typ := 4, count := some arg }, r)
      | 5 => if indef then (0, { typ := 5, count := none }, r)
             else if arg > 32767 then (tooLong, {}, r) else (0, { typ := 5, count := some arg }, r)
      | _ => if indef then (0, { typ := major + 4, count := none }, r)
             else if arg > sizeMax - 4 then (stringTooLong, {}, r)
             else if r.length < arg then (hitEnd, {}, r)
             else (0, { typ := major + 4, str := r.take arg, after := r.length }, r.drop arg)

/-- An item with its tag numbers. Too many tags are reported only once the item itself is read. -/
def tagged (sizeMax : Nat) : Nat → List (BitVec 8) → List Nat → List Nat → Nat → Nat × Item × List (BitVec 8) × List Nat
  | 0, s, seen, _, _ => (hitEnd, {}, s, seen)
  | fuel + 1, s, seen, tags, err =>
    let (c, it, s') := atom sizeMax s
    if c != 0 then (c, it, s', seen)
    else if it.typ == 31 then (badBreak, it, s', seen)
    else if it.typ == 254 then
      let t := it.int.toNat
      if err != 0 || tags.length ≥ 4 then tagged sizeMax fuel s' seen tags tooManyTags
      else if t ≤ 65530 || seen.contains t then tagged sizeMax fuel s' seen (t :: tags) 0
      else if seen.length ≥ 4 then tagged sizeMax fuel s' seen tags tooManyTags
      -- 2^64 - 1 is the mark of a free place in the table, so it never fills one
      else tagged sizeMax fuel s' (if t == 2 ^ 64 - 1 then seen else seen ++ [t]) (t :: tags) 0
    else if !isAgg it.typ && it.count.isNone then (noAllocator, it, s', seen)
    else (err, { it with tags := tags }, s', seen)

/-- One member of the innermost level is complete: close every level that this ends, up to an entered one.
A break is consumed with the level it ends. -/
def close (sizeMax : Nat) (s : List (BitVec 8)) : List Level → Nat × List (BitVec 8) × List Level
  | [] => (0, s, [])
  | l :: ls =>
    let up := fun s' => if l.entered then (0, s', { l with left := some 0 } :: ls) else close sizeMax s' ls
    match l.left with
    | some n => if n ≥ 2 then (0, s, { l with left := some (n - 1) } :: ls) else up s
    | none =>
      if s.isEmpty then (0, s, l :: ls)
      else
        let (c, it, s') := atom sizeMax s
        if c != 0 then (c, s', l :: ls) else if it.typ == 31 then up s' else (0, s, l :: ls)

/-- Is the entered array or map used up? -/
def ended : List Level → Bool
  | l :: _ => l.entered && l.left == some 0
  | [] => false

/-- The next item in pre-order, with its label if it is in a map. An array or map is opened, not skipped. -/
def next (sizeMax : Nat) (st : St) : Nat × Item × St :=
  if st.s.isEmpty || ended st.open_ then (noMoreItems, {}, st)
  else
    let inMap := (st.open_.head?.map (·.map)).getD false
    let (c, it, s, seen) := tagged sizeMax (st.s.length + 1) st.s st.seen [] 0
    if fatal c then (c, {}, st)
    else
      let (c, it, s, seen) : Nat × Item × List (BitVec 8) × List Nat :=
        if !inMap then (c, it, s, seen)
        else
          let (c', v, s', seen') := tagged sizeMax (s.length + 1) s seen [] 0
          if fatal c' then (c', v, s', seen')
          else if it.typ == 2 || it.typ == 3 then (c', { v with label := some (.inl it.int) }, s', seen')
          else if it.typ == 6 || it.typ == 7 then (c', { v with label := some (.inr (it.typ, it.str)) }, s', seen')
          else (labelType, v, s', seen')
      if fatal c then (c, {}, st)
      else
        let it := { it with level := st.open_.length }
        let opens := isAgg it.typ && it.count != some 0
        if opens && it.level ≥ 35 then (nestingTooDeep, {}, st)
        else
          let lv := if opens then ⟨it.typ == 5, it.count, false⟩ :: st.open_ else st.open_
          -- the members of a definite-length array or map follow; otherwise look for ends
          let (e, s, lv) := if opens && it.count.isSome then (0, s, lv)
            else if opens then
              -- empty if a break comes first, and then complete itself
              if s.isEmpty then (0, s, lv)
              else match atom sizeMax s with
                | (0, b, s') => if b.typ == 31 then close sizeMax s' st.open_ else (0, s, lv)
                | (c, _, s') => (c, s', lv)
            else close sizeMax s lv
          (if e != 0 then e else c, it, { s := s, open_ := lv, seen := seen, broken := e != 0 })

/-- Text tags and byte-string tags that QCBOR knows, with the type they give. -/
def textTags : List (Nat × Nat) := [(0, 11), (1004, 77), (32, 44), (33, 45), (34, 46), (35, 47), (36, 48), (257, 48)]
def byteTags : List (Nat × Nat) := [(2, 9), (3, 10), (24, 36), (37, 49), (63, 75), (36, 76), (257, 76)]

/-- Interpret the known tag numbers, from the inside out, up to the first unknown one. `expMant` reads the two members of a
decimal fraction (tag 4) or big float (tag 5). -/
def content (expMant : Item → St → Nat × Item × St) : List Nat → Item → St → Nat × Item × St
  | [], it, st => (0, { it with tags := [] }, st)
  | t :: ts, it, st =>
    if t == 1 then
      if it.typ == 2 then content expMant ts { it with typ := 12 } st
      else (if it.typ == 3 then dateOverflow else if it.typ == 27 then noFloatHw else badTagContent, it, st)
    else if t == 100 then
      if it.typ == 2 then content expMant ts { it with typ := 78 } st
      else (if it.typ == 3 then dateOverflow else badTagContent, it, st)
    else if t == 4 || t == 5 then
      let (c, it', st') := expMant it st
      if c != 0 then (c, it', st')
      else content expMant ts { it' with typ := it'.typ + (if t == 4 then 0 else 3) } st'
    else if (textTags ++ byteTags).any (·.1 == t) then
      match (if it.typ == 7 then textTags.lookup t else if it.typ == 6 then byteTags.lookup t else none) with
      | some typ => content expMant ts { it with typ := typ } st
      | none => (badTagContent, it, st)
    else (0, { it with tags := t :: ts }, st)

def nextWith (sizeMax : Nat) (expMant : Item → St → Nat × Item × St) (st : St) : Nat × Item × St :=
  let (c, it, st') := next sizeMax st
  if c != 0 then (c, it, st') else content expMant it.tags it st'

/-- Exponent and mantissa of an array that was just opened: exactly two members, a signed 64-bit integer, and one of those
or a bignum. Neither may itself be a decimal fraction or big float. The type becomes 14, 15 or 16. -/
def expMant (sizeMax : Nat) (it : Item) (st : St) : Nat × Item × St :=
  let member := nextWith sizeMax fun it st => (badExpMant, it, st)
  let lost := { it with typ := 0 }
  if it.typ != 4 then (badExpMant, lost, st)
  else
    let (c, e, st) := member st
    if c != 0 then (c, { lost with short := e.level != it.level + 1 }, st)
    else if e.level != it.level + 1 || e.typ != 2 then (badExpMant, lost, st)
    else
      let (c, m, st) := member st
      if c != 0 then (c, { lost with short := m.level != it.level + 1 }, st)
      else if m.level != it.level + 1 || !(m.typ == 2 || m.typ == 9 || m.typ == 10) || st.open_.length == it.level + 1 then
        (badExpMant, lost, st)
      else (0, { it with typ := if m.typ == 2 then 14 else m.typ + 6, int := e.int, mant := m.int, str := m.str }, st)

/-- The next item with its tags interpreted (QCBORDecode_GetNext). -/
def getNext (sizeMax : Nat) (st : St) : Nat × Item × St := nextWith sizeMax (expMant sizeMax) st

/-- Enter the array or map (`typ` 4 or 5) that comes next. -/
def enter (sizeMax : Nat) (typ : Nat) (st : St) : Nat × St :=
  let (c, it, st) := getNext sizeMax st
  if c != 0 then (c, st)
  else if it.typ != typ then (unexpectedType, st)
  else match st.open_ with
    | l :: ls => if ls.length == it.level then (0, { st with open_ := { l with entered := true } :: ls })
                 else (0, { st with open_ := ⟨typ == 5, some 0, true⟩ :: st.open_ })
    | [] => (0, { st with open_ := [⟨typ == 5, some 0, true⟩] })

/-- Skip the rest of an array or map opened at `level`. -/
def skip (sizeMax : Nat) (level : Nat) : Nat → St → Nat × St
  | 0, st => (0, st)
  | fuel + 1, st =>
    if st.open_.length ≤ level then (0, st)
    else
      let (c, _, st) := next sizeMax st
      if c != 0 then (c, st) else skip sizeMax level fuel st

/-- Look through every entry of the map just entered for the one with label `want`. The map must be sound to its end and
have the label once. An error that spoils only the value of some other entry is passed over. Gives the item and the state
right after its head. -/
def search (sizeMax : Nat) (want : Int ⊕ (Nat × List (BitVec 8))) : Nat → St → Option (Item × St) → Nat × Option (Item × St)
  | 0, _, found => (0, found)
  | fuel + 1, st, found =>
    if ended st.open_ then (0, found)
    else
      let (c, it, st) := getNext sizeMax st
      if fatal c || notWellFormed c || c == noMoreItems then (c, none)
      else if it.label == some want && (found.isSome || c != 0) then (if found.isSome then duplicateLabel else c, none)
      else if st.broken then (c, none)
      else if it.short then (badExpMant, none)
      else
        let (c, st') := if isAgg it.typ then skip sizeMax it.level (st.s.length + 1) st else (0, st)
        if c != 0 then (c, none)
        else search sizeMax want fuel st' (if it.label == some want then some (it, st) else found)

/-- Read the next `n` items in pre-order; the first error ends it. -/
def advance (sizeMax : Nat) : Nat → St → Nat × St
  | 0, st => (0, st)
  | n + 1, st =>
    let (c, _, st) := getNext sizeMax st
    if c != 0 then (c, st) else advance sizeMax n st

/-- Enter the map that comes first in the input and read `skip` items. Gives the error code, the state right after entering,
and the state now. -/
def start (sizeMax skip : Nat) (input : List (BitVec 8)) : Nat × St × St :=
  let (c, st) := enter sizeMax 5 { s := input }
  if c != 0 then (c, st, st) else let (c, now) := advance sizeMax skip st; (c, st, now)

/-- After `start`, look for the label in the whole map. Gives the error code, the item with the state after its head, and the
state before the search, which the search returns to. Tag numbers seen so far stay in the decoder's table. -/
def find (sizeMax skip : Nat) (want : Int ⊕ (Nat × List (BitVec 8))) (input : List (BitVec 8)) : Nat × Option (Item × St) × St :=
  let (c, st, now) := start sizeMax skip input
  if c != 0 then (c, none, now)
  else match search sizeMax want (input.length + 1) { st with seen := now.seen } none with
    | (0, none) => (labelNotFound, none, now)
    | (c, found) => (c, found, now)

/-- Value of a bignum as an int64 mantissa. -/
def bignum (l : List (BitVec 8)) (neg : Bool) : Option Int :=
  if bigEndian l < 2 ^ 63 then some (if neg then -1 - bigEndian l else bigEndian l) else none
/-- Does the item meet the tag requirement: 0 the tag, 1 no tag, 2 either, plus 128 to allow further unknown tags? -/
def allowed (req : Nat) (it : Item) : Bool :=
  (it.tags.isEmpty || req ≥ 128) &&
  ((it.typ == 4 && req % 128 != 0) || (14 ≤ it.typ && it.typ ≤ 16 && req % 128 != 1))
/-- Two's complement. -/
def signed (v : Int) : List (BitVec 8) := bytes 8 (BitVec.ofInt 64 v).toNat
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n, skip, req], [buf, label, out] =>
    n.toNat ≤ 64 && buf.length == n.toNat && skip.toNat < 256 && req.toNat < 256 && req.toNat % 128 ≤ 2 &&
    label.length ≤ 17 && label.contains 0 && out.length == 20
  | _, _ => false
def outcome (sizeMax : Nat) (i : In) (o : Out) : Bool := match i.scalars, i.regions with
  | [_, skip, req], [buf, label, out] =>
    let (c, found, st) := find sizeMax skip.toNat (.inr (7, label.takeWhile (· != 0))) buf
    let cursor := if (start sizeMax skip.toNat buf).1 == 0 then buf.length - st.s.length else 2 ^ 32 - 1
    let result := fun (c : Nat) (m e : List (BitVec 8)) => o.ret.toNat == c && o.regions == [buf, label, m ++ e ++ bytes 4 cursor]
    let fail := fun c => result c (slice out 0 8) (slice out 8 8)
    match found with
    | none => fail c
    | some (it, st) =>
      if !allowed req.toNat it then fail unexpectedType
      else
        -- an array without the tag is read as if it had one
        let (c, it, _) := if it.typ == 4 then expMant sizeMax it st else (0, it, st)
        if c != 0 then fail c
        else match (if it.typ == 14 then some it.mant else bignum it.str (it.typ == 16)) with
          | some m => result 0 (signed m) (signed it.int)
          | none => result rangeError (slice out 0 8) (signed it.int)
  | _, _ => false
/-- The only place where targets differ: a string length beyond SIZE_MAX - 4 is "too long" and any other missing content
"hit end". Both are accepted, for SIZE_MAX of 32 and of 64 bits. -/
def post (i : In) (o : Out) : Bool := outcome (2 ^ 32 - 1) i o || outcome (2 ^ 64 - 1) i o
def contract : Contract := ⟨pre, post⟩
set_option maxRecDepth 100000 in
theorem witness : ∃ i, contract.pre i = true := ⟨⟨[0, 0, 0], [[], [0], List.replicate 20 0]⟩, by decide⟩
end D12
