import Mathlib
/-!
# In a row is AND, side by side is OR
Cells that fail in two ways: `blocked` (never lets current through, chance a) and `on` (always lets it through, chance b). A cell in a row is read through all the others, so none may be blocked. A cell side by side with others shares their line, so none of them may be always on.
Assumptions: cells fail one by one, independently, with the same chances. Shorts between plates, dead layers and dead lines are NOT covered.
The two kinds of failure and the use of series and parallel are Moore and Shannon's (1956).
-/
open Finset
namespace Wiring

inductive Cell | blocked | on | good
  deriving DecidableEq
open Cell
instance : Fintype Cell := ⟨{blocked, on, good}, by intro c; cases c <;> decide⟩
def w (a b : ℝ) : Cell → ℝ | blocked => a | on => b | good => 1 - a - b
theorem w_sum (f : Cell → ℝ) : ∑ c, f c = f blocked + f on + f good := by
  have : (univ : Finset Cell) = {blocked, on, good} := rfl
  rw [this]; simp [add_assoc]

section general
variable {ι α : Type*} [Fintype ι] [DecidableEq ι] [Fintype α]
/-- chance of an event for independent parts, each with chances `f` -/
noncomputable def chance (f : α → ℝ) (P : (ι → α) → Prop) [DecidablePred P] : ℝ := ∑ x with P x, ∏ i, f (x i)
/-- one part must do `p`, every other part `q`: the chances multiply -/
theorem one_and_rest (f : α → ℝ) (i0 : ι) (p q : α → Prop) [DecidablePred p] [DecidablePred q] :
    chance f (fun x : ι → α => p (x i0) ∧ ∀ i, i ≠ i0 → q (x i)) = (∑ c with p c, f c) * (∑ c with q c, f c) ^ (Fintype.card ι - 1) := by
  have e : (univ.filter fun x : ι → α => p (x i0) ∧ ∀ i, i ≠ i0 → q (x i))
      = Fintype.piFinset fun i => if i = i0 then univ.filter p else univ.filter q := by
    ext x; simp only [mem_filter, mem_univ, true_and, Fintype.mem_piFinset]
    constructor
    · rintro ⟨h, g⟩ i; by_cases hi : i = i0
      · subst hi; simpa using h
      · simpa [hi] using g i hi
    · intro h; refine ⟨by simpa using h i0, fun i hi => by simpa [hi] using h i⟩
  unfold chance
  rw [e, ← prod_univ_sum, ← mul_prod_erase univ _ (mem_univ i0)]
  congr 1
  · simp
  · rw [prod_congr rfl (g := fun _ => ∑ c with q c, f c) (fun i hi => by simp [ne_of_mem_erase hi])]
    simp [card_erase_of_mem]
theorem all_of (f : α → ℝ) (q : α → Prop) [DecidablePred q] :
    chance f (fun x : ι → α => ∀ i, q (x i)) = (∑ c with q c, f c) ^ Fintype.card ι := by
  have e : (univ.filter fun x : ι → α => ∀ i, q (x i)) = Fintype.piFinset fun _ => univ.filter q := by ext x; simp
  unfold chance; rw [e, ← prod_univ_sum]; simp
end general

variable (a b : ℝ)
theorem is_good : ∑ c with c = good, w a b c = 1 - a - b := by rw [sum_filter, w_sum]; simp [w]
theorem not_blocked : ∑ c with c ≠ blocked, w a b c = 1 - a := by rw [sum_filter, w_sum]; simp [w]
theorem not_on : ∑ c with c ≠ on, w a b c = 1 - b := by rw [sum_filter, w_sum]; simp [w]; ring
theorem is_on : ∑ c with c = on, w a b c = b := by rw [sum_filter, w_sum]; simp [w]

/-- a row of `n`: AND -/
theorem series {n : ℕ} (i : Fin n) :
    chance (w a b) (fun x : Fin n → Cell => x i = good ∧ ∀ j, j ≠ i → x j ≠ blocked) = (1 - a - b) * (1 - a) ^ (n - 1) := by
  have h := one_and_rest (w a b) i (· = good) (· ≠ blocked)
  rw [is_good, not_blocked, Fintype.card_fin] at h; convert h
/-- a ladder of `n`, all side by side: OR -/
theorem ladder {n : ℕ} (i : Fin n) :
    chance (w a b) (fun x : Fin n → Cell => x i = good ∧ ∀ j, j ≠ i → x j ≠ on) = (1 - a - b) * (1 - b) ^ (n - 1) := by
  have h := one_and_rest (w a b) i (· = good) (· ≠ on)
  rw [is_good, not_on, Fintype.card_fin] at h; convert h

/-- all states of a row together have chance 1 -/
theorem row_total {s : ℕ} : ∑ y : Fin s → Cell, ∏ i, w a b (y i) = 1 := by
  have h := all_of (ι := Fin s) (w a b) (fun _ => True)
  unfold chance at h; simp only [implies_true, filter_true] at h
  rw [h, w_sum]; simp [w]
/-- a row that is not being read leaks only if every cell of it is always on -/
theorem row_off {s : ℕ} : ∑ y : Fin s → Cell with ¬ ∀ i, y i = on, ∏ i, w a b (y i) = 1 - b ^ s := by
  have h := all_of (ι := Fin s) (w a b) (· = on)
  rw [is_on, Fintype.card_fin] at h; unfold chance at h; beta_reduce at h
  have t := sum_filter_add_sum_filter_not univ (fun y : Fin s → Cell => ∀ i, y i = on) (fun y => ∏ i, w a b (y i))
  have h' : (∑ y ∈ univ.filter (fun y : Fin s → Cell => ∀ i, y i = on), ∏ i, w a b (y i)) = b ^ s := by convert h
  rw [row_total, h'] at t
  have u := eq_sub_of_add_eq' t
  convert u
/-- `k` short rows of `s`, side by side: cell `i` of row `j` -/
theorem mixed {k s : ℕ} (j : Fin k) (i : Fin s) :
    chance (fun y : Fin s → Cell => ∏ i, w a b (y i))
      (fun x : Fin k → Fin s → Cell => (x j i = good ∧ ∀ m, m ≠ i → x j m ≠ blocked) ∧ ∀ l, l ≠ j → ¬ ∀ m, x l m = on)
      = (1 - a - b) * (1 - a) ^ (s - 1) * (1 - b ^ s) ^ (k - 1) := by
  have h := series a b i; unfold chance at h; beta_reduce at h
  have g := one_and_rest (fun y : Fin s → Cell => ∏ i, w a b (y i)) j (fun y => y i = good ∧ ∀ m, m ≠ i → y m ≠ blocked) (fun y => ¬ ∀ m, y m = on)
  rw [h, row_off, Fintype.card_fin] at g; convert g

/-- 332 cells, 1% of each kind: under 3.6% in one row or in one ladder, over 95% as 83 rows of 4 -/
theorem one_percent : (1 - 0.01 - 0.01 : ℝ) * (1 - 0.01) ^ 331 < 0.036 ∧ (0.95 : ℝ) < (1 - 0.01 - 0.01) * (1 - 0.01) ^ 3 * (1 - 0.01 ^ 4) ^ 82 := by
  constructor
  · have e : (1 - 0.01 : ℝ) ^ 331 = ((1 - 0.01) ^ 110) ^ 3 * (1 - 0.01) := by rw [← pow_mul, ← pow_succ]
    have h : (1 - 0.01 : ℝ) ^ 110 ≤ 0.3311 := by norm_num
    have g := pow_le_pow_left₀ (by norm_num) h 3
    rw [e]; norm_num at g ⊢
  · norm_num
end Wiring
#print axioms Wiring.series
#print axioms Wiring.ladder
#print axioms Wiring.mixed
#print axioms Wiring.one_percent
