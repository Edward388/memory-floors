import Mathlib
import OneWall
/-!
# Every memory within this definition
`Memory`: a set of states, writing (word to state), what time does to a state (a chance for each later state), reading (state to word). No material appears.
Refreshing, mending and a reader that guesses by chance all go into `later`. A map or a key that the reader needs is part of the state.
Outside the definition: a memory whose reading depends on something not counted in the state; quantum states; chances that are not a list of states.
"Every memory" below always means "every memory within this definition". Levels 3 to 5 need assumptions about nature; each is a named field.
-/
open Finset
namespace Tower

structure Memory (Word State : Type*) where
  write : Word → State
  later : State → PMF State
  read : State → Word

variable {Word State : Type*}
/-- whatever may have happened, the word comes back -/
def Memory.exact (M : Memory Word State) : Prop := ∀ x, ∀ s ∈ (M.later (M.write x)).support, M.read s = x
/-- chance that word `x` comes back -/
noncomputable def Memory.right [Fintype State] [DecidableEq Word] (M : Memory Word State) (x : Word) : ℝ :=
  ∑ s, if M.read s = x then ((M.later (M.write x)) s).toReal else 0

/-! ## 1. No assumption -/
theorem write_injective (M : Memory Word State) (h : M.exact) : Function.Injective M.write := by
  intro x y e
  obtain ⟨s, hs⟩ := (M.later (M.write x)).support_nonempty
  rw [← h x s hs, h y s (by rwa [← e])]
/-- at least as many states as words -/
theorem states_needed [Fintype Word] [Fintype State] (M : Memory Word State) (h : M.exact) : Fintype.card Word ≤ Fintype.card State :=
  Fintype.card_le_of_injective _ (write_injective M h)
/-- `n` bits: at least `2^n` states -/
theorem bits_need {n : ℕ} [Fintype State] (M : Memory (Fin n → Bool) State) (h : M.exact) : 2 ^ n ≤ Fintype.card State := by
  simpa using states_needed M h

/-! ## 2. A wrong answer is allowed with chance `eps` -/
theorem states_needed_err [Fintype Word] [DecidableEq Word] [Fintype State] (M : Memory Word State) {eps : ℝ}
    (h : ∀ x, 1 - eps ≤ M.right x) : (1 - eps) * Fintype.card Word ≤ Fintype.card State := by
  have le1 : ∀ (p : PMF State) s, (p s).toReal ≤ 1 := fun p s => by
    simpa using ENNReal.toReal_mono ENNReal.one_ne_top (p.coe_le_one s)
  calc (1 - eps) * Fintype.card Word = ∑ _x : Word, (1 - eps) := by simp; ring
    _ ≤ ∑ x, M.right x := sum_le_sum fun x _ => h x
    _ = ∑ s, ∑ x, if M.read s = x then ((M.later (M.write x)) s).toReal else 0 := sum_comm
    _ ≤ ∑ _s : State, (1 : ℝ) := sum_le_sum fun s _ => by rw [sum_ite_eq]; simpa using le1 _ s
    _ = _ := by simp

/-! ## 3. Clearing. Assumption: Landauer's principle -/
/-- all words alike likely; `clear` takes every written state to one and the same -/
structure Clearing [Fintype Word] [DecidableEq State] (M : Memory Word State) where
  (kT heat : ℝ)
  hkT : 0 < kT
  clear : State → State
  one : ∀ x y, clear (M.write x) = clear (M.write y)
  /-- making one state of `m` alike likely ones gives off at least `kT ln m` -/
  landauer : ∀ A : Finset State, (∀ s ∈ A, ∃ x, M.write x = s) → (∀ s ∈ A, ∀ u ∈ A, clear s = clear u) → kT * Real.log A.card ≤ heat
theorem clearing_heat {n : ℕ} [DecidableEq State] (M : Memory (Fin n → Bool) State) (h : M.exact) (c : Clearing M) :
    n * (c.kT * Real.log 2) ≤ c.heat := by
  have := c.landauer (univ.image M.write) (by simp) (by
    intro s hs u hu; simp only [mem_image, mem_univ, true_and] at hs hu
    obtain ⟨x, rfl⟩ := hs; obtain ⟨y, rfl⟩ := hu; exact c.one x y)
  rw [card_image_of_injective _ (write_injective M h)] at this
  simp at this; linarith

/-! ## 4. A threshold, whatever it is that remembers. Assumption: heat carries it over at least at the rate `f exp(-E/kT)` -/
structure Threshold where
  (E kT f t eps L : ℝ)
  hkT : 0 < kT
  hf : 0 < f
  ht : 0 < t
  e0 : 0 < eps
  e1 : eps < 1
  heat : f * Real.exp (-(E / kT)) ≤ L
  keeps : OneWall.lost L t ≤ eps
noncomputable def Threshold.need (b : Threshold) : ℝ := Real.log (b.f * b.t / -Real.log (1 - b.eps))
/-- electron, atom or magnet: `E ≥ kT ln (f t / -ln (1 - eps))` -/
theorem threshold (b : Threshold) : b.kT * b.need ≤ b.E := by
  have a : 0 < -Real.log (1 - b.eps) := by
    have := Real.log_neg (sub_pos.mpr b.e1) (by linarith [b.e0]); linarith
  have r : b.L * b.t ≤ -Real.log (1 - b.eps) := by
    have h := b.keeps; unfold OneWall.lost at h
    have := Real.log_le_log (sub_pos.mpr b.e1) (show 1 - b.eps ≤ Real.exp (-(b.L * b.t)) by linarith)
    rw [Real.log_exp] at this; linarith
  have h1 := (mul_le_mul_of_nonneg_right b.heat b.ht.le).trans r
  have : b.need ≤ b.E / b.kT := by
    unfold Threshold.need
    rw [Real.log_le_iff_le_exp (div_pos (mul_pos b.hf b.ht) a), div_le_iff₀ a]
    calc b.f * b.t = Real.exp (b.E / b.kT) * (b.f * Real.exp (-(b.E / b.kT)) * b.t) := by
          have : Real.exp (b.E / b.kT) * Real.exp (-(b.E / b.kT)) = 1 := by rw [← Real.exp_add]; simp
          linear_combination (-(b.f * b.t)) * this
      _ ≤ _ := mul_le_mul_of_nonneg_left h1 (Real.exp_pos _).le
  rwa [le_div_iff₀ b.hkT, mul_comm] at this
/-- from a memory: if a word is lost whenever the threshold is crossed (`escape`), and comes back with chance `1 - eps`, then `keeps` holds -/
theorem keeps_of_memory [Fintype State] [DecidableEq Word] (M : Memory Word State) (x : Word) {L t eps : ℝ}
    (escape : M.right x ≤ 1 - OneWall.lost L t) (h : 1 - eps ≤ M.right x) : OneWall.lost L t ≤ eps := by linarith
/-- size, a magnet: the threshold is at most `K V` (energy for a volume) -/
theorem magnet_volume (b : Threshold) {K V : ℝ} (hK : 0 < K) (energy : b.E ≤ K * V) : b.kT * b.need / K ≤ V := by
  rw [div_le_iff₀ hK]; linarith [threshold b]
/-- size, atoms: `m ≥ 1` atoms for each of `n` cells, each with a room of its own of at least `v` -/
theorem atom_volume {v V : ℝ} {n m : ℕ} (hv : 0 ≤ v) (one : 1 ≤ m) (fit : n * (m * v) ≤ V) : n * v ≤ V := by
  refine le_trans (mul_le_mul_of_nonneg_left ?_ n.cast_nonneg) fit
  have : (1 : ℝ) ≤ m := by exact_mod_cast one
  nlinarith

/-! ## 5. An electron behind a square wall is one case of 4 -/
def ofWall (w : OneWall.Wall) : Threshold :=
  { E := w.E, kT := w.kT, f := w.f, t := w.t, eps := w.eps, L := w.L, hkT := w.hkT, hf := w.hf, ht := w.ht, e0 := w.e0, e1 := w.e1, heat := w.heat, keeps := w.keeps }
theorem wall_height (w : OneWall.Wall) : w.kT * w.need ≤ w.E := threshold (ofWall w)
/-- the thickness needs the second assumption, `through` -/
theorem wall_thickness (w : OneWall.Wall) : w.need / (2 * OneWall.kappa w.K w.m w.E) ≤ w.d := OneWall.thickness_floor w

/-! ## Examples: all four are memories within the definition -/
/-- `n` cells of one bit each, each written as one of two levels; time may do anything. No. 1 (DRAM) and C8 (flash) -/
def cells (n : ℕ) (time : (Fin n → Bool) → PMF (Fin n → Bool)) : Memory (Fin n → Bool) (Fin n → Bool) := ⟨id, time, id⟩
theorem cells_exact (n : ℕ) : (cells n PMF.pure).exact := by intro x s hs; simpa [cells] using hs
/-- a memory that grew as it liked: a dead cell reads 0, the map `good` says which ones work -/
noncomputable def grown {n : ℕ} (good : Finset (Fin n)) : Memory (good → Bool) (Fin n → Bool) :=
  ⟨fun x i => if h : i ∈ good then x ⟨i, h⟩ else false, fun s => PMF.pure fun i => if i ∈ good then s i else false, fun s i => s i⟩
theorem grown_exact {n : ℕ} (good : Finset (Fin n)) : (grown good).exact := by
  intro x s hs
  have e : s = fun i => if i ∈ good then (if h : i ∈ good then x ⟨i, h⟩ else false) else false := by simpa [grown] using hs
  funext i; simp [grown, e]
/-- paper: `spot` says which spots of a sheet are black for each word; no two words look alike -/
noncomputable def paper {n : ℕ} [Nonempty Word] (spot : Word → Fin n → Bool) : Memory Word (Fin n → Bool) := ⟨spot, PMF.pure, Function.invFun spot⟩
theorem paper_exact {n : ℕ} [Nonempty Word] (spot : Word → Fin n → Bool) (h : Function.Injective spot) : (paper spot).exact := by
  intro x s hs
  have e : s = spot x := by simpa [paper] using hs
  rw [e]; exact Function.leftInverse_invFun h x
end Tower
#print axioms Tower.states_needed
#print axioms Tower.states_needed_err
#print axioms Tower.clearing_heat
#print axioms Tower.threshold
#print axioms Tower.magnet_volume
#print axioms Tower.wall_height
#print axioms Tower.grown_exact
#print axioms Tower.paper_exact
