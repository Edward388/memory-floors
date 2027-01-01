/-!
# What is read is what was written, as long as the faults stay inside the condition
`read_eq_written`, `wrong_is_noticed` and `bound_is_sharp` are proved below. No library is used. Nothing here is about a real chip.
-/
namespace Readback

/-- in how many of the `n` places the property holds -/
def count {n : Nat} (p : Fin n → Bool) : Nat := (List.finRange n).countP p

/-- an error-correcting code: different messages differ in at least `d` places -/
structure Code (n d : Nat) (A Msg : Type) [DecidableEq A] where
  enc : Msg → Fin n → A
  sep : ∀ m m', m ≠ m' → d ≤ count (fun i => decide (enc m i ≠ enc m' i))

/-- where each block lives; no two places share a cell -/
structure Layout (n : Nat) (Addr Cell : Type) where
  place : Addr → Fin n → Cell
  inj : ∀ a i b j, place a i = place b j → a = b ∧ i = j

variable {n d : Nat} {A Msg Addr Cell : Type} [DecidableEq A] [DecidableEq Addr]

/-- what each address should hold after a list of writes, the newest at the head -/
def latest : List (Addr × Msg) → Addr → Option Msg
  | [], _ => none
  | (b, m) :: ws, a => if a = b then some m else latest ws a

/-- what the cells were told to hold after the writes; `init` is whatever was there before -/
noncomputable def stored (C : Code n d A Msg) (L : Layout n Addr Cell) (init : Cell → A) :
    List (Addr × Msg) → Cell → A
  | [] => init
  | (b, m) :: ws => fun c =>
      open Classical in
      if h : ∃ i, L.place b i = c then C.enc m (Classical.choose h) else stored C L init ws c

/-- cells of block `a` that the map marks as dead -/
def deadIn (L : Layout n Addr Cell) (dead : Cell → Bool) (a : Addr) : Nat :=
  count fun i => dead (L.place a i)

/-- cells of block `a` that are NOT on the map and come out wrong -/
def wrongIn (L : Layout n Addr Cell) (dead : Cell → Bool) (held out : Cell → A) (a : Addr) : Nat :=
  count fun i => !dead (L.place a i) && decide (out (L.place a i) ≠ held (L.place a i))

/-- the condition: twice the unknown errors plus the known dead cells is less than the distance -/
def FaultsOK (L : Layout n Addr Cell) (dead : Cell → Bool) (held out : Cell → A) (d : Nat) (a : Addr) : Prop :=
  2 * wrongIn L dead held out a + deadIn L dead a < d

/-- the reader sees the map and what came out, never what was stored: `m` is an answer if few enough cells disagree -/
def Answer (C : Code n d A Msg) (L : Layout n Addr Cell) (dead : Cell → Bool) (out : Cell → A) (a : Addr) (m : Msg) : Prop :=
  2 * count (fun i => !dead (L.place a i) && decide (out (L.place a i) ≠ C.enc m i)) + deadIn L dead a < d

theorem countP_le_add {α : Type} (p q r : α → Bool) (h : ∀ a, p a = true → q a = true ∨ r a = true) (l : List α) :
    l.countP p ≤ l.countP q + l.countP r := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have h1 := h a
    simp only [List.countP_cons]
    cases hp : p a <;> cases hq : q a <;> cases hr : r a <;> simp_all <;> omega

theorem count_le_add (p q r : Fin n → Bool) (h : ∀ i, p i = true → q i = true ∨ r i = true) :
    count p ≤ count q + count r := countP_le_add p q r h _

/-- after the writes, block `a` was told to hold the code word of its newest message -/
theorem stored_latest (C : Code n d A Msg) (L : Layout n Addr Cell) (init : Cell → A) (a : Addr) (m : Msg) :
    ∀ ws : List (Addr × Msg), latest ws a = some m → ∀ i, stored C L init ws (L.place a i) = C.enc m i
  | [], hw, _ => by simp [latest] at hw
  | (b, m0) :: ws, hw, i => by
    by_cases hab : a = b
    · subst hab
      have hm : m0 = m := by simpa [latest] using hw
      subst hm
      have ex : ∃ j, L.place a j = L.place a i := ⟨i, rfl⟩
      have hc := (L.inj _ _ _ _ (Classical.choose_spec ex)).2
      simp only [stored]
      rw [dif_pos ex, hc]
    · have hw' : latest ws a = some m := by simpa [latest, hab] using hw
      have nex : ¬ ∃ j, L.place b j = L.place a i := fun ⟨j, hj⟩ => hab (L.inj _ _ _ _ hj).1.symm
      simp only [stored]
      rw [dif_neg nex]
      exact stored_latest C L init a m ws hw' i

/-- disagreements of the reading with message `m`, outside the map -/
def off (C : Code n d A Msg) (L : Layout n Addr Cell) (dead : Cell → Bool) (out : Cell → A) (a : Addr) (m : Msg) : Nat :=
  count fun i => !dead (L.place a i) && decide (out (L.place a i) ≠ C.enc m i)

theorem close_messages_equal (C : Code n d A Msg) (L : Layout n Addr Cell) (dead : Cell → Bool) (out : Cell → A)
    (a : Addr) (m m' : Msg) (h : off C L dead out a m' + off C L dead out a m + deadIn L dead a < d) : m' = m := by
  apply Classical.byContradiction
  intro hne
  have s := C.sep m' m hne
  have t1 := count_le_add (fun i => decide (C.enc m' i ≠ C.enc m i)) (fun i => dead (L.place a i))
    (fun i => !dead (L.place a i) && decide (C.enc m' i ≠ C.enc m i)) (by
      intro i hi; cases hd : dead (L.place a i) <;> simp_all)
  have t2 := count_le_add (fun i => !dead (L.place a i) && decide (C.enc m' i ≠ C.enc m i))
    (fun i => !dead (L.place a i) && decide (out (L.place a i) ≠ C.enc m' i))
    (fun i => !dead (L.place a i) && decide (out (L.place a i) ≠ C.enc m i)) (by
      intro i hi
      by_cases h1 : out (L.place a i) = C.enc m' i <;> by_cases h2 : out (L.place a i) = C.enc m i <;> simp_all)
  unfold off deadIn at h
  omega

theorem wrongIn_eq_off (C : Code n d A Msg) (L : Layout n Addr Cell) (init : Cell → A) (ws : List (Addr × Msg))
    (dead : Cell → Bool) (out : Cell → A) (a : Addr) (m : Msg) (hw : latest ws a = some m) :
    wrongIn L dead (stored C L init ws) out a = off C L dead out a m := by
  unfold wrongIn off
  congr 1
  funext i
  rw [stored_latest C L init a m ws hw i]

/-- **What is read is what was written.** For every history of writes, every map of dead cells and every faulty reading
`out` (as bad as one likes), if the faults in block `a` satisfy the condition, then the last value written to `a` is an
answer, and it is the only one. -/
theorem read_eq_written (C : Code n d A Msg) (L : Layout n Addr Cell) (init : Cell → A)
    (ws : List (Addr × Msg)) (dead : Cell → Bool) (out : Cell → A) (a : Addr) (m : Msg)
    (hw : latest ws a = some m) (hf : FaultsOK L dead (stored C L init ws) out d a) :
    Answer C L dead out a m ∧ ∀ m', Answer C L dead out a m' → m' = m := by
  have e := wrongIn_eq_off C L init ws dead out a m hw
  unfold FaultsOK at hf
  rw [e] at hf
  refine ⟨hf, fun m' h' => close_messages_equal C L dead out a m m' ?_⟩
  have h2 : 2 * off C L dead out a m' + deadIn L dead a < d := h'
  omega

/-- **If it is wrong, it is noticed.** The reader corrects at most `t` errors and otherwise says "I do not know".
As long as wrong cells + dead cells + `t` stay below the distance, whatever it does return is the value written.
(It says nothing about faults beyond that; there a checksum helps, with a probability, not with certainty.) -/
theorem wrong_is_noticed (C : Code n d A Msg) (L : Layout n Addr Cell) (init : Cell → A)
    (ws : List (Addr × Msg)) (dead : Cell → Bool) (out : Cell → A) (a : Addr) (m : Msg) (t : Nat)
    (hw : latest ws a = some m)
    (hf : wrongIn L dead (stored C L init ws) out a + deadIn L dead a + t < d)
    (m' : Msg) (hr : off C L dead out a m' ≤ t) : m' = m := by
  rw [wrongIn_eq_off C L init ws dead out a m hw] at hf
  exact close_messages_equal C L dead out a m m' (by omega)

/-- from the places where `p` holds, any smaller number `t` of them can be picked -/
theorem pick {α : Type} [DecidableEq α] (p : α → Bool) :
    ∀ (l : List α), l.Nodup → ∀ t, t ≤ l.countP p →
      ∃ s : α → Bool, (∀ a, s a = true → p a = true) ∧ l.countP s = t
  | [], _, t, ht => ⟨fun _ => false, by simp, by simp at ht ⊢; omega⟩
  | a :: l, hn, t, ht => by
    have ha : a ∉ l := (List.nodup_cons.mp hn).1
    have hl := (List.nodup_cons.mp hn).2
    have same : ∀ (s : α → Bool) (b : Bool), l.countP (fun x => if x = a then b else s x) = l.countP s := by
      intro s b
      apply List.countP_congr
      intro x hx
      have : x ≠ a := fun h => ha (h ▸ hx)
      simp [this]
    by_cases h : t ≤ l.countP p
    · obtain ⟨s, h1, h2⟩ := pick p l hl t h
      refine ⟨fun x => if x = a then false else s x, ?_, ?_⟩
      · intro x hx
        by_cases hxa : x = a
        · simp [hxa] at hx
        · simp [hxa] at hx; exact h1 x hx
      · rw [List.countP_cons, same]; simp [h2]
    · rw [List.countP_cons] at ht
      have hp : p a = true := by
        cases hc : p a
        · simp [hc] at ht; omega
        · rfl
      simp [hp] at ht
      obtain ⟨s, h1, h2⟩ := pick p l hl (t - 1) (by omega)
      refine ⟨fun x => if x = a then true else s x, ?_, ?_⟩
      · intro x hx
        by_cases hxa : x = a
        · rw [hxa]; exact hp
        · simp [hxa] at hx; exact h1 x hx
      · rw [List.countP_cons, same]; simp [h2]; omega

theorem countP_split {α : Type} (p s : α → Bool) (h : ∀ a, s a = true → p a = true) (l : List α) :
    l.countP s + l.countP (fun a => p a && !s a) = l.countP p := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have h1 := h a
    simp only [List.countP_cons]
    cases hp : p a <;> cases hs : s a <;> simp_all <;> omega

/-- **The bound is sharp:** if two messages differ in exactly `d` places and half of `d` is reached,
some faulty reading fits both. So the condition cannot be weakened for every code. -/
theorem bound_is_sharp (C : Code n d A Msg) (m m' : Msg) (t : Nat)
    (hd : count (fun i => decide (C.enc m i ≠ C.enc m' i)) = d) (ht : d ≤ 2 * t) (ht' : t ≤ d) :
    ∃ y : Fin n → A, count (fun i => decide (y i ≠ C.enc m i)) ≤ t ∧ count (fun i => decide (y i ≠ C.enc m' i)) ≤ t := by
  obtain ⟨s, h1, h2⟩ := pick (fun i => decide (C.enc m i ≠ C.enc m' i)) (List.finRange n)
    (List.nodup_finRange n) t (by unfold count at hd; omega)
  have h3 := countP_split _ s h1 (List.finRange n)
  refine ⟨fun i => if s i then C.enc m' i else C.enc m i, ?_, ?_⟩
  · have : count (fun i => decide ((if s i then C.enc m' i else C.enc m i) ≠ C.enc m i)) = (List.finRange n).countP s := by
      apply List.countP_congr
      intro i _
      cases hs : s i
      · simp
      · have h4 : C.enc m i ≠ C.enc m' i := of_decide_eq_true (h1 i hs)
        simp [Ne.symm h4]
    show count (fun i => decide ((if s i then C.enc m' i else C.enc m i) ≠ C.enc m i)) ≤ t
    omega
  · have : count (fun i => decide ((if s i then C.enc m' i else C.enc m i) ≠ C.enc m' i))
        = (List.finRange n).countP (fun i => decide (C.enc m i ≠ C.enc m' i) && !s i) := by
      apply List.countP_congr
      intro i _
      cases hs : s i <;> simp
    show count (fun i => decide ((if s i then C.enc m' i else C.enc m i) ≠ C.enc m' i)) ≤ t
    unfold count at hd
    omega

#print axioms read_eq_written
#print axioms wrong_is_noticed
#print axioms bound_is_sharp

end Readback
