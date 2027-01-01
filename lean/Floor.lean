import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Tactic

/-!
Floors for a memory machine, in the form "named assumptions imply a floor".
These theorems do not prove any physics. Each physical or economic statement is a hypothesis with a name;
only the step from the hypotheses to the floor is proved. A floor is not a value that can be reached.
-/

namespace Floor

/-- Cost. `bits` must be stored; one unit of area holds at most `layers * perCell * dens` bits;
    that area costs at least `base + step * layers`. Then the cost has this floor. -/
theorem cost_floor {bits layers perCell dens base step area cost : ℝ}
    (hL : 0 < layers) (hb : 0 < perCell) (hd : 0 < dens)
    (hpos : 0 ≤ base + step * layers)
    (room : bits ≤ area * (layers * perCell * dens))
    (price : area * (base + step * layers) ≤ cost) :
    bits * (base + step * layers) / (layers * perCell * dens) ≤ cost := by
  have hD : 0 < layers * perCell * dens := by positivity
  rw [div_le_iff₀ hD]
  calc bits * (base + step * layers)
      ≤ area * (layers * perCell * dens) * (base + step * layers) :=
        mul_le_mul_of_nonneg_right room hpos
    _ = area * (base + step * layers) * (layers * perCell * dens) := by ring
    _ ≤ cost * (layers * perCell * dens) := mul_le_mul_of_nonneg_right price hD.le

/-- Floor for cost when speed is asked for. `area` holds `layers` layers of cells, `need` is the area of
circuits that must read at once. What does not fit under the cells costs `c` per area, and a wafer without
extra layers costs at least as much (`hbase`). Then the cost has a part for bits and a part for speed. -/
theorem cost_floor_speed {cells layers dens base step c area need cost : ℝ}
    (hd : 0 < dens) (hs : 0 ≤ step) (hc : 0 ≤ c) (ha : 0 ≤ area) (hbase : c ≤ base)
    (hcells : cells ≤ dens * layers * area)
    (hcost : (base + step * layers) * area + c * max 0 (need - area) ≤ cost) :
    step * cells / dens + c * need ≤ cost := by
  have h1 : step * cells / dens ≤ step * layers * area := by
    rw [div_le_iff₀ hd]; nlinarith [mul_le_mul_of_nonneg_left hcells hs]
  have h2 : c * (need - area) ≤ c * max 0 (need - area) :=
    mul_le_mul_of_nonneg_left (le_max_right _ _) hc
  nlinarith [mul_le_mul_of_nonneg_right hbase ha]

#print axioms cost_floor_speed

/-- However many layers are stacked, the cost of adding a layer alone leaves a floor. -/
theorem cost_floor_any_layers {bits layers perCell dens base step area cost : ℝ}
    (hbits : 0 ≤ bits) (hL : 0 < layers) (hb : 0 < perCell) (hd : 0 < dens)
    (hbase : 0 ≤ base) (hstep : 0 ≤ step)
    (room : bits ≤ area * (layers * perCell * dens))
    (price : area * (base + step * layers) ≤ cost) :
    bits * step / (perCell * dens) ≤ cost := by
  refine le_trans ?_ (cost_floor hL hb hd (by positivity) room price)
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  have h : 0 ≤ bits * base * (perCell * dens) := by positivity
  nlinarith [h]

/-- Electricity. Every fill of the plates costs at least `fill` and serves at most `m` pages of `page` bits;
    every bit costs at least `line` on its own line. -/
theorem energy_floor {bits page m fill line fills energy : ℝ}
    (hp : 0 < page) (hm : 0 < m) (hf : 0 ≤ fill)
    (served : bits ≤ fills * (m * page))
    (spent : fills * fill + bits * line ≤ energy) :
    bits * (fill / (m * page) + line) ≤ energy := by
  have hmp : 0 < m * page := by positivity
  have h1 : bits / (m * page) ≤ fills := by rwa [div_le_iff₀ hmp]
  have h2 := mul_le_mul_of_nonneg_right h1 hf
  calc bits * (fill / (m * page) + line) = bits / (m * page) * fill + bits * line := by ring
    _ ≤ fills * fill + bits * line := by linarith
    _ ≤ energy := spent

/-- Speed. At most `atOnce` bits are sensed in one step of `step` seconds. -/
theorem time_floor {bits atOnce step steps time : ℝ}
    (ha : 0 < atOnce) (hs : 0 ≤ step)
    (sensed : bits ≤ steps * atOnce) (slow : steps * step ≤ time) :
    bits / atOnce * step ≤ time := by
  have h1 : bits / atOnce ≤ steps := by rwa [div_le_iff₀ ha]
  exact le_trans (mul_le_mul_of_nonneg_right h1 hs) slow

/-- Speed again. `waves` reads must wait for one another; no cell is sensed faster than `step`. -/
theorem wave_floor (waves : ℕ) (step : ℝ) (t : ℕ → ℝ)
    (wait : ∀ i, t i + step ≤ t (i + 1)) : t 0 + waves * step ≤ t waves := by
  induction waves with
  | zero => simp
  | succ n ih => have := wait n; push_cast; linarith

/-- Life. A cell bears `writes` rewrites, each rewrite is good for at most `harm` harmful reads,
    and harmful reads arrive at `rate` or more. -/
theorem life_ceiling {writes harm rate years used : ℝ}
    (hr : 0 < rate) (hh : 0 ≤ harm)
    (arrive : rate * years ≤ used * harm) (bears : used ≤ writes) :
    years ≤ writes * harm / rate := by
  rw [le_div_iff₀ hr]
  have := mul_le_mul_of_nonneg_right bears hh
  linarith

/-- Keeping. If a stored bit leaves over one barrier `E` at the rate `f * exp (-E / kT)`, and the share lost
    after time `t` is at most `p`, then the barrier has this floor. -/
theorem barrier_floor {E kT f t p : ℝ} (hk : 0 < kT) (hf : 0 < f) (ht : 0 < t)
    (hp0 : 0 < p) (hp1 : p < 1)
    (kept : 1 - Real.exp (-(t * f * Real.exp (-E / kT))) ≤ p) :
    kT * Real.log (t * f / (-Real.log (1 - p))) ≤ E := by
  have hq : 0 < 1 - p := by linarith
  have hl : 0 < -Real.log (1 - p) := by
    have := Real.log_neg hq (by linarith); linarith
  have h1 : 1 - p ≤ Real.exp (-(t * f * Real.exp (-E / kT))) := by linarith
  have h2 : Real.log (1 - p) ≤ -(t * f * Real.exp (-E / kT)) := by
    have := Real.log_le_log hq h1; rwa [Real.log_exp] at this
  have h3 : t * f * Real.exp (-E / kT) ≤ -Real.log (1 - p) := by linarith
  have htf : 0 < t * f := by positivity
  have h4 : t * f / (-Real.log (1 - p)) ≤ Real.exp (E / kT) := by
    rw [div_le_iff₀ hl]
    have e : Real.exp (E / kT) * Real.exp (-E / kT) = 1 := by
      rw [← Real.exp_add]; simp [neg_div]
    calc t * f = Real.exp (E / kT) * (t * f * Real.exp (-E / kT)) := by
          rw [show Real.exp (E / kT) * (t * f * Real.exp (-E / kT))
            = t * f * (Real.exp (E / kT) * Real.exp (-E / kT)) by ring, e, mul_one]
      _ ≤ Real.exp (E / kT) * (-Real.log (1 - p)) :=
          mul_le_mul_of_nonneg_left h3 (Real.exp_pos _).le
  have h5 : Real.log (t * f / (-Real.log (1 - p))) ≤ E / kT := by
    have := Real.log_le_log (by positivity) h4; rwa [Real.log_exp] at this
  calc kT * Real.log (t * f / (-Real.log (1 - p))) ≤ kT * (E / kT) :=
        mul_le_mul_of_nonneg_left h5 hk.le
    _ = E := by field_simp

/-- The best number of layers for one fill: energy falls with `m`, time grows with `m`.
    Any `m` that meets the time slot costs at least as much as the largest one that does. -/
theorem best_fill {s rest t0 ts slot m M : ℝ} (hs : 0 ≤ s) (hts : 0 < ts) (hm : 0 < m)
    (hM : t0 + M * ts = slot) (fits : t0 + m * ts ≤ slot) :
    s / M + rest ≤ s / m + rest := by
  have hmM : m ≤ M := by
    have : m * ts ≤ M * ts := by linarith
    exact le_of_mul_le_mul_right this hts
  have := div_le_div_of_nonneg_left hs hm hmM
  linarith

end Floor

#print axioms Floor.cost_floor
#print axioms Floor.cost_floor_any_layers
#print axioms Floor.energy_floor
#print axioms Floor.time_floor
#print axioms Floor.wave_floor
#print axioms Floor.life_ceiling
#print axioms Floor.barrier_floor
#print axioms Floor.best_fill
