/-!
# A memory that finds its own faults while it is used
A line is stored with a check value. Reads that fail the check are refused, the line is crossed out on a map, and the data is fetched again from the original (an SSD).
Proved here: (1) one wrong symbol always changes a sum; (2) if the check notices every damage that can happen, an accepted read is never wrong, and a refused one is replaced by the original;
(3) as long as fewer lines are crossed out than there are, a line in use is left. The assumptions are hypotheses. Nothing here is about a real chip. No library is used.
-/
namespace SelfTest

def sum : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | n + 1, f => sum n f + f n

theorem sum_same (n : Nat) (f g : Nat → Int) (h : ∀ i, i < n → f i = g i) : sum n f = sum n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [sum]; rw [ih (fun i hi => h i (by omega)), h n (by omega)]

/-- one wrong symbol is always noticed -/
theorem one_wrong_is_noticed (n k : Nat) (f g : Nat → Int) (hk : k < n) (bad : f k ≠ g k)
    (rest : ∀ i, i < n → i ≠ k → f i = g i) : sum n f ≠ sum n g := by
  induction n with
  | zero => omega
  | succ n ih =>
    simp only [sum]
    by_cases e : k = n
    · subst e
      rw [sum_same k f g (fun i hi => rest i (by omega) (by omega))]; omega
    · have := ih (by omega) (fun i hi hn => rest i (by omega) hn)
      rw [rest n (by omega) (by omega)]; omega

/-- what the reader gets: the line if its check fits, the original if not -/
def read {D C : Type} [DecidableEq C] (check : D → C) (original : D) (found : D) (mark : C) : D :=
  if check found = mark then found else original

/-- assumption `notices`: every damage that can happen changes the check. Then no read is wrong, tested before or not. -/
theorem never_wrong {D C : Type} [DecidableEq C] (check : D → C) (original found : D) (can : D → D → Prop)
    (notices : ∀ d, can original d → d ≠ original → check d ≠ check original)
    (damage : can original found) : read check original found (check original) = original := by
  unfold read
  by_cases h : check found = check original
  · rw [if_pos h]
    exact Classical.byContradiction fun hn => notices found damage hn h
  · rw [if_neg h]

/-- number of crossed-out lines among the first `n` -/
def dead : Nat → (Nat → Bool) → Nat
  | 0, _ => 0
  | n + 1, m => dead n m + if m n then 1 else 0

/-- fewer crossed out than there are: one is left -/
theorem one_left (n : Nat) (m : Nat → Bool) (h : dead n m < n) : ∃ i, i < n ∧ m i = false := by
  induction n with
  | zero => omega
  | succ n ih =>
    cases hm : m n with
    | false => exact ⟨n, by omega, hm⟩
    | true =>
      simp only [dead, hm, if_true] at h
      obtain ⟨i, hi, hf⟩ := ih (by omega)
      exact ⟨i, by omega, hf⟩

end SelfTest

#print axioms SelfTest.one_wrong_is_noticed
#print axioms SelfTest.never_wrong
#print axioms SelfTest.one_left
