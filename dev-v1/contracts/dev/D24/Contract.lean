import CC2Lean
open CC2Lean
set_option maxRecDepth 10000
namespace D24
abbrev Bytes := List (BitVec 8)
def ascii (s : String) : Bytes := s.toList.map fun c => BitVec.ofNat 8 c.toNat
def ch (c : Char) : Int := c.toNat

/-! ## Text encoding -/
/-- Number of bytes of the UTF-8 sequence a byte starts, 0 if it starts none. -/
def utf8Size (b : Nat) : Nat :=
  if b < 0x80 then 1 else if b < 0xC2 then 0 else if b < 0xE0 then 2 else if b < 0xF0 then 3 else if b < 0xF5 then 4 else 0
def utf8 (c : Nat) : Bytes :=
  let tail (k : Nat) := BitVec.ofNat 8 (0x80 + c / 64^k % 64)
  if c < 0x80 then [BitVec.ofNat 8 c]
  else if c < 0x800 then [BitVec.ofNat 8 (0xC0 + c / 64), tail 0]
  else if c < 0x10000 then [BitVec.ofNat 8 (0xE0 + c / 64^2), tail 1, tail 0]
  else [BitVec.ofNat 8 (0xF0 + c / 64^3), tail 2, tail 1, tail 0]
/-- Size of the well-formed character at the start of a text, if there is one: the bytes must be the encoding of a code
point that is no surrogate. -/
def utf8At (l : Bytes) : Option Nat :=
  let n := utf8Size (l.headD 0).toNat
  let s := l.take n
  let c := (s.drop 1).foldl (fun v b => v * 64 + b.toNat % 64) ((l.headD 0).toNat % 2^(if n == 1 then 7 else 7 - n))
  if n != 0 && c < 0x110000 && !(0xD800 ≤ c && c < 0xE000) && utf8 c == s then some n else none

/-! ## Numbers -/
/-- Bits of the double nearest to num/den > 0, ties to even; none if it is too large. -/
def nearestDouble (num den : Nat) : Option Nat :=
  let atLeast (k : Int) : Bool := den * 2^k.toNat ≤ num * 2^(-k).toNat
  let k0 : Int := (num.log2 : Int) - den.log2
  let k := if atLeast k0 then k0 else k0 - 1  -- 2^k ≤ num/den < 2^(k+1)
  let e := max (k - 52) (-1074)  -- exponent of the last place
  let n := num * 2^(-e).toNat
  let d := den * 2^e.toNat
  let q := n / d
  let r := n % d
  let q := if 2 * r > d || (2 * r == d && q % 2 == 1) then q + 1 else q
  let bits := (e + 1074).toNat * 2^52 + q
  if bits < 0x7FF * 2^52 then some bits else none
def isDigit (b : BitVec 8) : Bool := 0x30 ≤ b.toNat && b.toNat ≤ 0x39
def decimal (l : Bytes) : Nat := l.foldl (fun v b => v * 10 + (b.toNat - 0x30)) 0
/-- The double a JSON number stands for, as bits; none on overflow. -/
def real (t : Bytes) : Option Nat :=
  let neg := t.head? == some 0x2D
  let t := if neg then t.drop 1 else t
  let whole := t.takeWhile isDigit
  let t := t.drop whole.length
  let frac := if t.head? == some 0x2E then (t.drop 1).takeWhile isDigit else []
  let ex := (t.dropWhile fun b => b != 0x65 && b != 0x45).drop 1
  let size := decimal (ex.filter isDigit)
  let e : Int := (if ex.head? == some 0x2D then -(size : Int) else size) - frac.length
  let digits := (whole ++ frac).dropWhile (· == 0x30)
  let mag := (digits.length : Int) + e  -- the value is below 10^mag and at least 10^(mag-1)
  let sign := if neg then 2^63 else 0
  if digits.isEmpty || mag < -330 then some sign
  else if mag > 310 then none
  else (nearestDouble (decimal digits * 10^e.toNat) (10^(-e).toNat)).map (sign + ·)

/-! ## Error records -/
structure Err where
  line : Nat
  col : Nat
  pos : Nat
  code : Nat
  text : Bytes
def utf8Error := 5
def premature := 6
def trailing := 7
def syntaxError := 8
def nulCharacter := 11
def nulInKey := 13
def duplicate := 14
def overflow := 15

/-! ## Reading -/
inductive Token where
  | invalid | eof | punct (c : Int) | str (s : Bytes) | int (v : Int) | real (bits : Nat) | word (tag : BitVec 8)
def Token.is (c : Char) : Token → Bool | .punct d => d == ch c | _ => false
structure S where
  rest : Bytes
  /-- bytes of the current character still to come -/
  inside : Nat := 0
  /-- 0 while reading, -1 at the end, -2 after a byte that is not UTF-8 -/
  stop : Int := 0
  line : Nat := 1
  col : Nat := 0
  pos : Nat := 0
  /-- text of the current token -/
  saved : Bytes := []
  tok : Token := .invalid
  err : Option Err := none
/-- Record an error, unless there is one. The message quotes the current token if that is short. -/
def S.error (s : S) (code : Nat) (msg : Bytes) : S :=
  let quoted := s.saved.takeWhile (· != 0)
  let (code, text) :=
    if !quoted.isEmpty then (code, if s.saved.length ≤ 20 then msg ++ ascii " near '" ++ quoted ++ ascii "'" else msg)
    else (if code == syntaxError then premature else code, if s.stop == -2 then msg else msg ++ ascii " near end of file")
  if s.err.isSome then s else { s with err := some ⟨s.line, s.col, s.pos, code, text⟩ }
def hexDigit (upper : Bool) (d : Nat) : BitVec 8 := BitVec.ofNat 8 (if d < 10 then 0x30 + d else (if upper then 0x37 else 0x57) + d)
/-- The next byte, or -1 or -2. Characters are checked as a whole when they start. Columns count characters. -/
def S.get (s : S) : Int × S :=
  if s.stop != 0 then (s.stop, s) else
  match s.rest with
  | [] => (-1, { s with stop := -1 })
  | b :: rest =>
    let take (inside : Nat) : Int × S := (b.toNat, { s with
      rest, inside, pos := s.pos + 1
      line := if b == 0x0A then s.line + 1 else s.line
      col := if b == 0x0A then 0 else if s.inside == 0 then s.col + 1 else s.col })
    if s.inside > 0 then take (s.inside - 1) else
    match utf8At s.rest with
    | some n => take (n - 1)
    | none => (-2, { s with stop := -2 }.error utf8Error (ascii "unable to decode byte 0x" ++
        [hexDigit false (b.toNat / 16), hexDigit false (b.toNat % 16)]))
/-- The next byte without taking it. Finding the end or a bad byte still counts. -/
def S.peek (s : S) : Int × S := let (c, s') := s.get; (c, if c ≥ 0 then s else s')
/-- Take a byte into the token. -/
def S.take (s : S) : Int × S :=
  let (c, s') := s.get
  (c, if c ≥ 0 then { s' with saved := s'.saved ++ [BitVec.ofInt 8 c] } else s')
def S.takeWhile (p : Int → Bool) : Nat → S → S
  | 0, s => s
  | f + 1, s => let (c, s) := s.peek; if p c then (s.take.2).takeWhile p f else s
/-- Pass over white space, which is never part of a token. -/
def S.skip : Nat → S → S
  | 0, s => s
  | f + 1, s => let (c, s) := s.peek; if c == 0x20 || c == 9 || c == 10 || c == 13 then s.get.2.skip f else s
def between (a b : Char) (c : Int) : Bool := ch a ≤ c && c ≤ ch b
def digit (c : Int) : Bool := between '0' '9' c
def letter (c : Int) : Bool := between 'a' 'z' c || between 'A' 'Z' c
def hex (c : Int) : Bool := digit c || between 'a' 'f' c || between 'A' 'F' c
def oneOf (l : String) (c : Int) : Bool := l.toList.any (ch · == c)

/-! ## Strings -/
/-- Read up to the closing quote. False if the string is broken; its error is recorded. -/
def quote : Nat → S → Bool × S
  | 0, s => (false, s)
  | f + 1, s =>
    let (c, s') := s.take
    if c == ch '"' then (true, s')
    else if c == -2 then (false, s')
    else if c == -1 then (false, s'.error premature (ascii "premature end of input"))
    else if c == 0x0A then (false, s.error syntaxError (ascii "unexpected newline"))
    else if c < 0x20 then
      let n := c.toNat
      (false, s.error syntaxError (ascii "control character 0x" ++ (if n < 16 then [] else [hexDigit false (n / 16)]) ++ [hexDigit false (n % 16)]))
    else if c != ch '\\' then quote f s'
    else
      let (c, s) := s'.take
      if oneOf "\"\\/bfnrt" c then quote f s
      else if c != ch 'u' then (false, s.error syntaxError (ascii "invalid escape"))
      else
        let (ok, s) := (List.range 4).foldl (fun (ok, s) _ => if ok then let (c, s) := s.take; (hex c, s) else (ok, s)) (true, s)
        if ok then quote f s else (false, s.error syntaxError (ascii "invalid escape"))
def hexValue (l : Bytes) : Nat := l.foldl (fun v b =>
  let c := b.toNat; v * 16 + (if c ≤ 0x39 then c - 0x30 else if c ≤ 0x46 then c - 0x37 else c - 0x57)) 0
def showUnit (u : Nat) : Bytes := ascii "\\u" ++ [u / 16^3 % 16, u / 16^2 % 16, u / 16 % 16, u % 16].map (hexDigit true)
def isHigh (u : Nat) : Bool := 0xD800 ≤ u && u < 0xDC00
def isLow (u : Nat) : Bool := 0xDC00 ≤ u && u < 0xE000
/-- Resolve the escapes of a well-formed string body, or give the message about an unpaired surrogate. -/
def unescape : Nat → Bytes → Except Bytes Bytes
  | 0, _ => .ok []
  | _, [] => .ok []
  | f + 1, b :: l => do
    if b != 0x5C then return b :: (← unescape f l)
    else if l.head? != some 0x75 then
      let c := l.headD 0
      let c := if c == 0x62 then 8 else if c == 0x66 then 12 else if c == 0x6E then 10 else if c == 0x72 then 13 else if c == 0x74 then 9 else c
      return c :: (← unescape f (l.drop 1))
    else
      let u := hexValue (slice l 1 4)
      let l := l.drop 5
      let bad (t : Bytes) : Except Bytes Bytes := .error (ascii "invalid Unicode '" ++ t ++ ascii "'")
      if isLow u then bad (showUnit u)
      else if !isHigh u then return utf8 u ++ (← unescape f l)
      else if l.take 2 != [0x5C, 0x75] then bad (showUnit u)
      else
        let v := hexValue (slice l 2 4)
        if isLow v then return utf8 (0x10000 + (u - 0xD800) * 0x400 + (v - 0xDC00)) ++ (← unescape f (l.drop 6))
        else bad (showUnit u ++ showUnit v)

/-! ## Tokens -/
def fuel := 64
/-- A number whose first byte `c` is taken: minus, whole part without extra zeros, fraction, exponent. -/
def number (asReal : Bool) (c : Int) (s : S) : S :=
  let bad (s : S) : S := { s with tok := .invalid }
  let digits (s : S) : S := s.takeWhile digit fuel
  let (first, s) := if c == ch '-' then let (d, s) := s.peek; (d, if digit d then s.take.2 else s) else (c, s)
  if !digit first then bad s else
  let (d, s) := s.peek
  if first == ch '0' && digit d then bad s else
  let s := digits s
  let (d, s) := s.peek
  if !asReal && !oneOf ".eE" d then
    let neg := s.saved.head? == some 0x2D
    let v := decimal (if neg then s.saved.drop 1 else s.saved)
    if neg && v > 2^63 then bad (s.error overflow (ascii "too big negative integer"))
    else if !neg && v ≥ 2^63 then bad (s.error overflow (ascii "too big integer"))
    else { s with tok := .int (if neg then -(v : Int) else v) }
  else
    let (ok, s) := if d == ch '.' then let (e, s) := s.take.2.peek; (digit e, digits s) else (true, s)
    if !ok then bad s else
    let (d, s) := s.peek
    let (ok, s) := if oneOf "eE" d then
        let (e, s) := s.take.2.peek
        let (e, s) := if oneOf "+-" e then s.take.2.peek else (e, s)
        (digit e, digits s)
      else (true, s)
    if !ok then bad s else
    match real s.saved with
    | some bits => { s with tok := .real bits }
    | none => bad (s.error overflow (ascii "real number overflow"))
/-- Skip white space and read a token. -/
def lex (asReal : Bool) (s : S) : S :=
  let s := { s with saved := [] }.skip fuel
  let (c, s) := s.take
  if c == -1 then { s with tok := .eof }
  else if c == -2 then { s with tok := .invalid }
  else if oneOf "{}[]:," c then { s with tok := .punct c }
  else if c == ch '"' then
    let (ok, s) := quote fuel s
    if !ok then { s with tok := .invalid } else
    match unescape fuel ((s.saved.drop 1).dropLast) with
    | .ok t => { s with tok := .str t }
    | .error m => { s.error syntaxError m with tok := .invalid }
  else if digit c || c == ch '-' then number asReal c s
  else if letter c then
    let s := s.takeWhile letter fuel
    { s with tok := if s.saved == ascii "true" then .word 5 else if s.saved == ascii "false" then .word 6
        else if s.saved == ascii "null" then .word 7 else .invalid }
  else { (List.range s.inside).foldl (fun s _ => s.take.2) s with tok := .invalid }

/-! ## Values, given as the bytes that go to `out` -/
structure Flags where
  rejectDuplicates : Bool
  disableEofCheck : Bool
  decodeAny : Bool
  intAsReal : Bool
  allowNul : Bool
def text (s : Bytes) : Bytes := BitVec.ofNat 8 s.length :: s
/-- Add a member. A key that exists keeps its place and gets the new value. -/
def insert (k v : Bytes) (o : List (Bytes × Bytes)) : List (Bytes × Bytes) :=
  if o.any (·.1 == k) then o.map fun m => if m.1 == k then (k, v) else m else o ++ [(k, v)]
mutual
/-- The value whose first token has been read. -/
def parseValue (fl : Flags) : Nat → S → Option Bytes × S
  | 0, s => (none, s)
  | f + 1, s =>
    match s.tok with
    | .str t => if !fl.allowNul && t.contains 0 then
        (none, s.error nulCharacter (ascii "\\u0000 is not allowed without JSON_ALLOW_NUL")) else (some (2 :: text t), s)
    | .int v => (some (3 :: bytes 8 (v % 2^64).toNat), s)
    | .real b => (some (4 :: bytes 8 b), s)
    | .word t => (some [t], s)
    | .invalid => (none, s.error syntaxError (ascii "invalid token"))
    | .eof => (none, s.error syntaxError (ascii "unexpected token"))
    | .punct c =>
      let s' := lex fl.intAsReal s
      if c == ch '{' then if s'.tok.is '}' then (some [0, 0], s') else members fl f [] s'
      else if c == ch '[' then
        match s'.tok with
        | .eof => (none, s'.error syntaxError (ascii "']' expected"))
        | t => if t.is ']' then (some [1, 0], s') else items fl f [] s'
      else (none, s.error syntaxError (ascii "unexpected token"))
/-- The rest of an array after `done`, from the first token of an item. -/
def items (fl : Flags) : Nat → List Bytes → S → Option Bytes × S
  | 0, _, s => (none, s)
  | f + 1, done, s =>
    match parseValue fl f s with
    | (none, s) => (none, s)
    | (some v, s) =>
      let done := done ++ [v]
      let s := lex fl.intAsReal s
      let close := s.error syntaxError (ascii "']' expected")
      if s.tok.is ']' then (some (1 :: BitVec.ofNat 8 done.length :: done.flatten), s)
      else if !s.tok.is ',' then (none, close)
      else
        let s := lex fl.intAsReal s
        match s.tok with
        | .eof => (none, s.error syntaxError (ascii "']' expected"))
        | _ => items fl f done s
/-- The rest of an object after `done`, from the token that should be a key. -/
def members (fl : Flags) : Nat → List (Bytes × Bytes) → S → Option Bytes × S
  | 0, _, s => (none, s)
  | f + 1, done, s =>
    match s.tok with
    | .str k =>
      if k.contains 0 then (none, s.error nulInKey (ascii "NUL byte in object key not supported"))
      else if fl.rejectDuplicates && done.any (·.1 == k) then (none, s.error duplicate (ascii "duplicate object key"))
      else
        let s := lex fl.intAsReal s
        if !s.tok.is ':' then (none, s.error syntaxError (ascii "':' expected")) else
        match parseValue fl f (lex fl.intAsReal s) with
        | (none, s) => (none, s)
        | (some v, s) =>
          let done := insert k v done
          let s := lex fl.intAsReal s
          if s.tok.is '}' then (some (0 :: BitVec.ofNat 8 done.length :: done.flatMap fun m => text m.1 ++ m.2), s)
          else if !s.tok.is ',' then (none, s.error syntaxError (ascii "'}' expected"))
          else members fl f done (lex fl.intAsReal s)
    | _ => (none, s.error syntaxError (ascii "string or '}' expected"))
end
def parse (fl : Flags) (input : Bytes) : Option Bytes × S :=
  let s := lex fl.intAsReal { rest := input }
  if !fl.decodeAny && !s.tok.is '[' && !s.tok.is '{' then (none, s.error syntaxError (ascii "'[' or '{' expected")) else
  match parseValue fl 128 s with
  | (none, s) => (none, s)
  | (some v, s) =>
    if fl.disableEofCheck then (some v, s) else
    let s := lex fl.intAsReal s
    match s.tok with
    | .eof => (some v, s)
    | _ => (none, s.error trailing (ascii "end of file expected"))

/-! ## Contract -/
/-- The error record afterwards. -/
def record (old : Bytes) (ok : Bool) (s : S) : Bytes :=
  let ones := bytes 4 (2^32 - 1)
  let base := splice (splice (splice old 0 (ones ++ ones ++ bytes 4 0)) 12 (ascii "<buffer>" ++ [0])) 92 [0]
  let r := match s.err with
    | none => base
    | some e => splice (splice (splice base 0 (bytes 4 e.line ++ bytes 4 e.col ++ bytes 4 e.pos)) 92 (e.text ++ [0]))
        250 [0, BitVec.ofNat 8 e.code]
  if ok then splice r 8 (bytes 4 s.pos) else r
def pre (i : In) : Bool := match i.scalars, i.regions with
  | [n, flags, e], [input, out, error] => n.toNat ≤ 48 && input.length == n.toNat && flags.toNat < 32 && e.toNat < 256 &&
      out.length == 256 && error.length == 252
  | _, _ => false
def post (i : In) (o : Out) : Bool := match i.scalars, i.regions, o.regions with
  | [_, flags, e], [input, out, error], [input', out', error'] =>
    let fl : Flags := ⟨flags.getLsbD 0, flags.getLsbD 1, flags.getLsbD 2, flags.getLsbD 3, flags.getLsbD 4⟩
    let (v, s) := parse fl input
    o.ret == (if v.isSome then 1 else 0) && input' == input &&
      out' == splice (splice out 0 (v.getD [])) 255 [0] && error' == if e == 0 then error else record error v.isSome s
  | _, _, _ => false
def contract : Contract := ⟨pre, post⟩
theorem witness : ∃ i, contract.pre i = true :=
  ⟨⟨[2, 0, 1], [[0x5B, 0x5D], List.replicate 256 0, List.replicate 252 0]⟩, by decide⟩
end D24
