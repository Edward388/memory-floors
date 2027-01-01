import Mathlib
/-!
# Lines without names: each line that is on wakes the next good one
Lines stand in a row. Nobody knows how many are good or where. A wave goes from a good line to the next good one if it is at most `r` places away.
Proved, from these named assumptions and from no physics:
(1) `wave_reaches`: if no `r` lines in a row are dead, the wave reaches every good line;
(2) `read_back`: what was written in the order of the wave is read back in the order of the wave, wherever the lines are;
(3) `stuck_share`: if each line is dead with chance `a`, by itself, then `r` given lines are all dead with chance `a^r`, and the chance that this happens anywhere in `n` lines is at most `n a^r`;
(4) `control_floor`: to pick one of `N` lines with `M` wires of two levels in `T` steps, `N ≤ 2^(M T)`. Names pay with wires, a wave pays with time;
(5) `lots_read_back`, `two_are_noticed`: if lines answer in any order and say their own names, all data comes to its place, and two that answer together are noticed;
(6) `rule_floor`: a rule with `k` stored bits makes at most `2^k` models.
-/
open Finset
namespace Wave

/-- one step of the wave: from `i` to the next good line `j`, at most `r` away -/
def Step (good : ℕ → Prop) (r i j : ℕ) : Prop := i < j ∧ j ≤ i + r ∧ good j ∧ ∀ k, i < k → k < j → ¬ good k

theorem wave_reaches (good : ℕ → Prop) (r n : ℕ)
    (noGap : ∀ i, i + r ≤ n → ∃ k, i < k ∧ k ≤ i + r ∧ good k) :
    ∀ d i j, j - i ≤ d → i ≤ j → j ≤ n → good j → Relation.ReflTransGen (Step good r) i j := by
  classical
  intro d
  induction d with
  | zero => intro i j h hij _ _; have : i = j := by omega
            subst this; exact .refl
  | succ d ih =>
    intro i j h hij hn hj
    rcases Nat.eq_or_lt_of_le hij with e | lt
    · subst e; exact .refl
    have ex : ∃ k, i < k ∧ good k := ⟨j, lt, hj⟩
    let k := Nat.find ex
    have hk : i < k ∧ good k := Nat.find_spec ex
    have kj : k ≤ j := Nat.find_min' ex ⟨lt, hj⟩
    have near : k ≤ i + r := by
      by_cases c : i + r ≤ n
      · obtain ⟨m, m1, m2, m3⟩ := noGap i c
        exact (Nat.find_min' ex ⟨m1, m3⟩).trans m2
      · omega
    have st : Step good r i k := ⟨hk.1, near, hk.2, fun m m1 m2 g => Nat.find_min ex m2 ⟨m1, g⟩⟩
    exact Relation.ReflTransGen.head st (ih k j (by omega) kj hn hj)

/-- `v t` is the line that is on at step `t`. The same wave runs when we write and when we read. -/
theorem read_back {D : Type*} (v : ℕ → ℕ) (ahead : StrictMono v) (data : ℕ → D) (empty : ℕ → D) :
    ∃ cells : ℕ → D, (∀ t, cells (v t) = data t) ∧ ∀ x, (∀ t, v t ≠ x) → cells x = empty x := by
  classical
  refine ⟨fun x => if h : ∃ t, v t = x then data h.choose else empty x, fun t => ?_, fun x h => ?_⟩
  · have h : ∃ s, v s = v t := ⟨t, rfl⟩
    simp only [h, dite_true]
    exact congrArg data (ahead.injective h.choose_spec)
  · have : ¬ ∃ t, v t = x := fun ⟨t, e⟩ => h t e
    simp [this]

/-- Drawing lots: `who t` is the line that answers at beat `t`; nobody knows it in advance, and it may differ from round to round.
Each line carries its own name. If every line answers once, the names put all data in place. -/
theorem lots_read_back {n : ℕ} {D : Type*} (data : Fin n → D) (who : Fin n → Fin n) (once : Function.Injective who) :
    ∃ place : Fin n → Fin n, ∀ i, who (place i) = i ∧ data (who (place i)) = data i := by
  have all : Function.Surjective who := Finite.surjective_of_injective once
  choose place h using all
  exact ⟨place, fun i => ⟨h i, by rw [h i]⟩⟩

/-- Two lines that answer together are noticed: with names of equal weight, two different names laid over each other are no name. -/
theorem two_are_noticed {ι : Type*} [DecidableEq ι] (c : ℕ) (x y z : Finset ι) (hx : x.card = c) (hy : y.card = c) (hz : z.card = c)
    (ne : x ≠ y) : x ∪ y ≠ z := by
  intro e
  have hx' : x = z := eq_of_subset_of_card_le (e ▸ subset_union_left) (by rw [hx, hz])
  have hy' : y = z := eq_of_subset_of_card_le (e ▸ subset_union_right) (by rw [hy, hz])
  exact ne (hx'.trans hy'.symm)

/-- chance of one pattern of `n` lines; `true` is dead -/
def w (a : ℝ) {n : ℕ} (y : Fin n → Bool) : ℝ := ∏ i, if y i then a else 1 - a

theorem these_dead (a : ℝ) {n : ℕ} (s : Finset (Fin n)) :
    ∑ y : Fin n → Bool with ∀ i ∈ s, y i = true, w a y = a ^ s.card := by
  classical
  have e : (univ.filter fun y : Fin n → Bool => ∀ i ∈ s, y i = true)
      = Fintype.piFinset fun i => if i ∈ s then {true} else univ := by
    ext y; simp only [mem_filter, mem_univ, true_and, Fintype.mem_piFinset]
    refine forall_congr' fun i => ?_
    by_cases h : i ∈ s <;> simp [h]
  unfold w
  rw [e, ← prod_univ_sum (fun i => if i ∈ s then ({true} : Finset Bool) else univ) (fun _ b => if b then a else 1 - a)]
  have : ∀ i : Fin n, (∑ b ∈ (if i ∈ s then ({true} : Finset Bool) else univ), if b then a else 1 - a) = if i ∈ s then a else 1 := by
    intro i; by_cases h : i ∈ s <;> simp [h]
  simp only [this]
  rw [prod_ite]; simp

theorem stuck_share (a : ℝ) (h0 : 0 ≤ a) (h1 : a ≤ 1) {n r : ℕ} (runs : Finset (Finset (Fin n)))
    (size : ∀ s ∈ runs, s.card = r) (few : runs.card ≤ n) :
    ∑ y : Fin n → Bool with ∃ s ∈ runs, ∀ i ∈ s, y i = true, w a y ≤ n * a ^ r := by
  classical
  have pos : ∀ y : Fin n → Bool, 0 ≤ w a y := fun y => prod_nonneg fun i _ => by split <;> linarith
  calc _ = ∑ y : Fin n → Bool, if ∃ s ∈ runs, ∀ i ∈ s, y i = true then w a y else 0 := sum_filter _ _
    _ ≤ ∑ y : Fin n → Bool, ∑ s ∈ runs, if ∀ i ∈ s, y i = true then w a y else 0 := by
        refine sum_le_sum fun y _ => ?_
        have each : ∀ s ∈ runs, 0 ≤ if ∀ i ∈ s, y i = true then w a y else 0 := fun s _ => by split; exacts [pos y, le_rfl]
        split
        · next h =>
          obtain ⟨s, hs, d⟩ := h
          have := single_le_sum each hs
          rwa [ite_eq_left d] at this
        · exact sum_nonneg each
    _ = ∑ s ∈ runs, ∑ y : Fin n → Bool, if ∀ i ∈ s, y i = true then w a y else 0 := sum_comm
    _ = ∑ s ∈ runs, a ^ r := sum_congr rfl fun s hs => by rw [← sum_filter, these_dead, size s hs]
    _ = runs.card * a ^ r := by rw [sum_const, nsmul_eq_mul]
    _ ≤ _ := mul_le_mul_of_nonneg_right (by exact_mod_cast few) (pow_nonneg h0 r)

theorem control_floor {N M T : ℕ} (order : Fin N → Fin T → Fin M → Bool) (apart : Function.Injective order) : N ≤ 2 ^ (M * T) := by
  have h := Fintype.card_le_of_injective order apart
  simpa [pow_mul] using h

theorem rule_floor {k : ℕ} {Model : Type*} [Fintype Model] (rule : (Fin k → Bool) → Model) (all : Function.Surjective rule) :
    Fintype.card Model ≤ 2 ^ k := by
  simpa using Fintype.card_le_of_surjective rule all

end Wave
#print axioms Wave.wave_reaches
#print axioms Wave.read_back
#print axioms Wave.stuck_share
#print axioms Wave.control_floor
#print axioms Wave.rule_floor
#print axioms Wave.lots_read_back
#print axioms Wave.two_are_noticed
