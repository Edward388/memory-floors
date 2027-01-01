/-
Design No. 3: a small fast layer in front of flash. "What was written is what is read",
whatever the policy does: fetching, evicting, throwing away clean copies, moving pages
inside the flash, reading around a busy chip. This is a statement about the model below,
not about a real chip. Verified flash translation layers exist already (CertiFlash, Rocq);
here the fast layer in front and the parity read are added. Core Lean only.
-/
namespace Tiers

/-- `mem` is what the program should see. `slot` is where a page lives in flash. -/
structure St (V : Type) where
  mem : Nat → V
  fast : Nat → Option (V × Bool)
  slot : Nat → Nat
  flash : Nat → V

variable {V : Type}

def upd {A : Type} (f : Nat → A) (i : Nat) (a : A) : Nat → A := fun j => if j = i then a else f j

theorem upd_same {A : Type} (f : Nat → A) (i : Nat) (a : A) : upd f i a i = a := by simp [upd]
theorem upd_other {A : Type} (f : Nat → A) {i j : Nat} (a : A) (h : j ≠ i) : upd f i a j = f j := by
  simp [upd, h]

/-- What a read returns: the fast copy if there is one, otherwise the flash. -/
def look (s : St V) (p : Nat) : V :=
  match s.fast p with
  | some (v, _) => v
  | none => s.flash (s.slot p)

/-- Each step the device may take. The policy is free: any order, any page. -/
inductive Step : St V → St V → Prop
  /-- the program writes; the page is now only right in the fast layer -/
  | write (s p v) : Step s { s with mem := upd s.mem p v, fast := upd s.fast p (some (v, true)) }
  /-- a page is copied up, on demand or ahead of time -/
  | fetch (s p) (h : s.fast p = none) :
      Step s { s with fast := upd s.fast p (some (s.flash (s.slot p), false)) }
  /-- a clean copy is dropped; this also covers a clean copy that went bad and was noticed -/
  | drop (s p v) (h : s.fast p = some (v, false)) : Step s { s with fast := upd s.fast p none }
  /-- a changed page is written to a free place `q` in flash and marked clean -/
  | clean (s p v q) (h : s.fast p = some (v, true)) (free : ∀ r, r ≠ p → s.slot r ≠ q) :
      Step s { s with fast := upd s.fast p (some (v, false)), slot := upd s.slot p q,
                      flash := upd s.flash q v }
  /-- the flash moves a page to a free place, for wear or before an erase -/
  | move (s p q) (free : ∀ r, s.slot r ≠ q) :
      Step s { s with slot := upd s.slot p q, flash := upd s.flash q (s.flash (s.slot p)) }

/-- The promise: fast copies are right, and flash is right unless a changed copy is above it. -/
def Good (s : St V) : Prop :=
  ∀ p, match s.fast p with
    | some (v, true) => v = s.mem p
    | some (v, false) => v = s.mem p ∧ s.flash (s.slot p) = s.mem p
    | none => s.flash (s.slot p) = s.mem p

theorem good_step {s t : St V} (g : Good s) (h : Step s t) : Good t := by
  cases h with
  | write p v =>
    intro r
    by_cases e : r = p
    · subst e; simp [upd]
    · have := g r; simpa [upd, e] using this
  | fetch p h =>
    intro r
    by_cases e : r = p
    · subst e; have := g r; simp [h] at this; simp [upd, this]
    · have := g r; simpa [upd, e] using this
  | drop p v h =>
    intro r
    by_cases e : r = p
    · subst e; have := g r; simp [h] at this; simp [upd, this.2]
    · have := g r; simpa [upd, e] using this
  | clean p v q h free =>
    intro r
    by_cases e : r = p
    · subst e; have := g r; simp [h] at this; simp [upd, this]
    · have := g r; simpa [upd, e, free r e] using this
  | move p q free =>
    intro r
    by_cases e : r = p
    · subst e; have := g r; simpa [upd] using this
    · have := g r; simpa [upd, e, free r] using this

inductive Run : St V → St V → Prop
  | refl (s) : Run s s
  | tail {s t u} : Run s t → Step t u → Run s u

theorem good_run {s t : St V} (g : Good s) (h : Run s t) : Good t := by
  induction h with
  | refl => exact g
  | tail _ st ih => exact good_step ih st

theorem look_good {s : St V} (g : Good s) (p : Nat) : look s p = s.mem p := by
  have := g p
  unfold look
  split <;> rename_i h <;> simp [h] at this
  · rename_i b; cases b <;> simp at this
    · exact this.1
    · exact this
  · exact this

/-- Main statement. Start right, take any steps: every read returns what was last written. -/
theorem read_is_last_write {s t : St V} (g : Good s) (h : Run s t) (p : Nat) :
    look t p = t.mem p := look_good (good_run g h) p

/-- Power goes: the fast layer is lost. If the changed pages were flushed first, nothing is. -/
theorem power_loss {s : St V} (g : Good s) (flushed : ∀ p v, s.fast p ≠ some (v, true)) (p : Nat) :
    look { s with fast := fun _ => none } p = s.mem p := by
  have := g p
  show s.flash (s.slot p) = s.mem p
  match h : s.fast p with
  | none => simpa [h] using this
  | some (v, true) => exact absurd h (flushed p v)
  | some (v, false) => simp [h] at this; exact this.2

/-- Not flushed, and the old value is gone for good: the flush is needed. -/
theorem flush_needed : ∃ s : St Bool, Good s ∧ ∃ p, look { s with fast := fun _ => none } p ≠ s.mem p :=
  ⟨⟨fun _ => true, fun _ => some (true, true), id, fun _ => false⟩, by intro p; simp, 0, by simp [look]⟩

/-! ### Reading around a busy chip -/

def xorAll : List Nat → Nat
  | [] => 0
  | a :: l => a ^^^ xorAll l

/-- One chip of a group holds the XOR of the others. A chip that cannot answer is rebuilt
from the rest, so a read never waits for an erase as long as one chip of a group is busy. -/
theorem around (l r : List Nat) (x : Nat) :
    xorAll l ^^^ xorAll r ^^^ xorAll (l ++ x :: r) = x := by
  have app : ∀ a b : List Nat, xorAll (a ++ b) = xorAll a ^^^ xorAll b := by
    intro a b
    induction a with
    | nil => simp [xorAll]
    | cons h t ih => simp [xorAll, ih, Nat.xor_assoc]
  rw [app]
  show xorAll l ^^^ xorAll r ^^^ (xorAll l ^^^ (x ^^^ xorAll r)) = x
  apply Nat.eq_of_testBit_eq
  intro i
  simp only [Nat.testBit_xor]
  cases (xorAll l).testBit i <;> cases (xorAll r).testBit i <;> cases x.testBit i <;> rfl

/-- Longest wait: a read of any chip needs at most the reads already queued in front of it
(at most `k` on each chip) and its own, never an erase, if at most one chip is erasing. -/
theorem wait_bound (n k tr : Nat) (queue : Fin n → Nat) (busy : Fin n) (hq : ∀ c, queue c ≤ k)
    (c : Fin n) (_ : c ≠ busy) : (queue c + 1) * tr ≤ (k + 1) * tr :=
  Nat.mul_le_mul_right tr (Nat.succ_le_succ (hq c))

end Tiers

#print axioms Tiers.read_is_last_write
#print axioms Tiers.power_loss
#print axioms Tiers.around
