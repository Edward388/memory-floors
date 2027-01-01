import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Topology.MetricSpace.Basic
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic

/-!
The cheapest memory that gives a wanted speed.
Named assumptions come first; materials and prices are assumptions and not theorems.
"Every memory" below means every memory within the definition `Machine`.
The idea of pricing room and accesses apart is older (Gray and Putzolu, the five-minute rule, 1987);
here the length of a line is added to it.
-/

namespace Speed

/-- A memory as this file sees it. `N` bits are kept, `R` bits a second are wanted.
`M` circuits each end one line and give one bit in each time `tau`; a line has `n` cells. -/
structure Machine where
  (N R M n tau cell circuit cost : ℝ)
  hN : 0 ≤ N
  hR : 0 ≤ R
  hn : 0 < n
  ht : 0 < tau
  hc : 0 ≤ circuit
  /-- every kept bit lies on a line that ends in a circuit -/
  lines : N ≤ M * n
  /-- the circuits together give the wanted speed -/
  speed : R * tau ≤ M
  /-- cells and circuits are paid for -/
  price : N * cell + M * circuit ≤ cost

variable (m : Machine)

/-- 1. Bits read at the same time, and the cost that follows. -/
theorem speed_floor : m.N * m.cell + m.R * m.tau * m.circuit ≤ m.cost := by
  have := mul_le_mul_of_nonneg_right m.speed m.hc
  linarith [m.price]

/-- A slower cell never lowers this floor: at the same cost of a cell, more time means more circuits. -/
theorem slower_is_dearer {N R cell s t t' : ℝ} (hR : 0 ≤ R) (hs : 0 ≤ s) (h : t ≤ t') :
    N * cell + R * t * s ≤ N * cell + R * t' * s := by
  have := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left h hR) hs
  linarith

/-- So a slow cell wins over a fast one only if its cells are cheaper by at least the circuits it adds. -/
theorem slow_wins_iff {N R c c' s t t' : ℝ} :
    N * c' + R * t' * s < N * c + R * t * s ↔ R * (t' - t) * s < N * (c - c') := by
  constructor <;> intro h <;> nlinarith

theorem M_nonneg : 0 ≤ m.M := le_trans (mul_nonneg m.hR m.ht.le) m.speed

/-- A line can hold only so many cells before the signal is lost in it (DRAM). Then speed does not matter. -/
theorem signal_floor {most : ℝ} (hM : 0 < most) (h : m.n ≤ most) : m.N / most ≤ m.M := by
  rw [div_le_iff₀ hM]
  exact le_trans m.lines (mul_le_mul_of_nonneg_left h (M_nonneg m))

/-- 2. A line whose own resistance and capacitance decide: `tau ≥ a n^2`. Then `M^3 ≥ a R N^2`. -/
theorem line_floor {a : ℝ} (ha : 0 ≤ a) (slow : a * m.n ^ 2 ≤ m.tau) :
    a * m.R * m.N ^ 2 ≤ m.M ^ 3 := by
  have hM := M_nonneg m
  have h1 : m.N ^ 2 ≤ (m.M * m.n) ^ 2 := pow_le_pow_left₀ m.hN m.lines 2
  have h2 : m.R * (a * m.n ^ 2) ≤ m.M := le_trans (mul_le_mul_of_nonneg_left slow m.hR) m.speed
  calc a * m.R * m.N ^ 2 ≤ a * m.R * (m.M * m.n) ^ 2 :=
        mul_le_mul_of_nonneg_left h1 (mul_nonneg ha m.hR)
    _ = m.R * (a * m.n ^ 2) * m.M ^ 2 := by ring
    _ ≤ m.M * m.M ^ 2 := mul_le_mul_of_nonneg_right h2 (sq_nonneg _)
    _ = m.M ^ 3 := by ring

/-- A cell that must charge its line with its own current: `tau ≥ b n`. Then `M^2 ≥ b R N`. -/
theorem current_floor {b : ℝ} (hb : 0 ≤ b) (slow : b * m.n ≤ m.tau) :
    b * m.R * m.N ≤ m.M ^ 2 := by
  have hM := M_nonneg m
  have h2 : m.R * (b * m.n) ≤ m.M := le_trans (mul_le_mul_of_nonneg_left slow m.hR) m.speed
  calc b * m.R * m.N ≤ b * m.R * (m.M * m.n) :=
        mul_le_mul_of_nonneg_left m.lines (mul_nonneg hb m.hR)
    _ = m.R * (b * m.n) * m.M := by ring
    _ ≤ m.M * m.M := mul_le_mul_of_nonneg_right h2 hM
    _ = m.M ^ 2 := by ring

/-- One formula: with `x` the cube root of `a R N^2`, the cost is at least `N cell + x circuit`. -/
theorem cost_of_line {a x : ℝ} (ha : 0 ≤ a) (slow : a * m.n ^ 2 ≤ m.tau)
    (root : x ^ 3 = a * m.R * m.N ^ 2) : m.N * m.cell + x * m.circuit ≤ m.cost := by
  have h : x ^ 3 ≤ m.M ^ 3 := root ▸ line_floor m ha slow
  have hx : x ≤ m.M := le_of_pow_le_pow_left₀ (by norm_num) (M_nonneg m) h
  have := mul_le_mul_of_nonneg_right hx m.hc
  linarith [m.price]

/-- The floor is met: a line with `n^3 a R = N` needs exactly as many circuits for its lines as for its speed. -/
theorem best_line {a R N n : ℝ} (hn : 0 < n) (h : n ^ 3 * (a * R) = N) :
    N / n = R * (a * n ^ 2) ∧ (N / n) ^ 3 = a * R * N ^ 2 := by
  have e : N / n = R * (a * n ^ 2) := by rw [← h]; field_simp
  refine ⟨e, ?_⟩
  rw [e, ← h]; ring

/-- 3a. Layers that each have their own lines: only the shared part `base` shrinks. -/
theorem more_layers {N base step M s L L' : ℝ} (hN : 0 ≤ N) (hb : 0 ≤ base) (hL : 0 < L) (h : L ≤ L') :
    N * (base / L' + step) + M * s ≤ N * (base / L + step) + M * s := by
  have := mul_le_mul_of_nonneg_left (div_le_div_of_nonneg_left hb hL h) hN
  linarith

theorem layers_floor {N base step M s L : ℝ} (hN : 0 ≤ N) (hb : 0 ≤ base) (hL : 0 < L) :
    N * step + M * s ≤ N * (base / L + step) + M * s := by
  have := mul_nonneg hN (div_nonneg hb hL.le)
  linarith

/-- 3b. Layers that hang on one line (flash): the line is `L` times shorter for the same cells, so
`tau ≥ a (n/L)^2`, and the circuits may fall as well, as `L` to the power two thirds. -/
theorem shared_line_floor {a L : ℝ} (ha : 0 ≤ a) (hL : 0 < L) (slow : a * (m.n / L) ^ 2 ≤ m.tau) :
    a * m.R * m.N ^ 2 ≤ L ^ 2 * m.M ^ 3 := by
  have h := line_floor m (a := a / L ^ 2) (by positivity) (by
    calc a / L ^ 2 * m.n ^ 2 = a * (m.n / L) ^ 2 := by field_simp
      _ ≤ m.tau := slow)
  have hp : 0 < L ^ 2 := by positivity
  calc a * m.R * m.N ^ 2 = L ^ 2 * (a / L ^ 2 * m.R * m.N ^ 2) := by field_simp
    _ ≤ L ^ 2 * m.M ^ 3 := mul_le_mul_of_nonneg_left h hp.le

/-! ### Making more of them -/

/-- Cost of one piece after `q` pieces: material, process, and one factory shared by all. -/
noncomputable def unit (material process factory q : ℝ) : ℝ := material + process + factory / q

theorem unit_falls {mt p F q q' : ℝ} (hF : 0 < F) (hq : 0 < q) (h : q < q') :
    unit mt p F q' < unit mt p F q := by
  unfold unit
  have := div_lt_div_of_pos_left hF hq h
  linarith

theorem unit_above {mt p F q : ℝ} (hF : 0 < F) (hq : 0 < q) : mt + p < unit mt p F q := by
  unfold unit; have := div_pos hF hq; linarith

theorem unit_tends (mt p F : ℝ) :
    Filter.Tendsto (unit mt p F) Filter.atTop (nhds (mt + p)) := by
  have h : Filter.Tendsto (fun q : ℝ => F / q) Filter.atTop (nhds 0) :=
    Filter.Tendsto.div_atTop tendsto_const_nhds Filter.tendsto_id
  have h2 := h.const_add (mt + p)
  rw [add_zero] at h2
  exact h2

/-- A factory wears out: after `life` pieces a new one is needed. Then its share never goes away. -/
theorem worn_factory {mt p F q life k : ℝ} (hF : 0 ≤ F) (hq : 0 < q) (hl : 0 < life)
    (enough : q ≤ k * life) : mt + p + F / life ≤ unit mt p (k * F) q := by
  unfold unit
  have : F / life ≤ k * F / q := by
    rw [div_le_div_iff₀ hl hq]; nlinarith [mul_le_mul_of_nonneg_left enough hF]
  linarith

/-- To go below the old floor, material or process must itself have become cheaper; number alone never does it. -/
theorem only_process {mt p mt' p' F q : ℝ} (hF : 0 < F) (hq : 0 < q)
    (below : unit mt' p' F q ≤ mt + p) : mt' < mt ∨ p' < p := by
  by_contra h
  push Not at h
  have := unit_above (mt := mt') (p := p') hF hq
  linarith [h.1, h.2]

#print axioms speed_floor
#print axioms cost_of_line
#print axioms best_line
#print axioms shared_line_floor
#print axioms layers_floor
#print axioms unit_tends
#print axioms worn_factory
#print axioms only_process

end Speed
