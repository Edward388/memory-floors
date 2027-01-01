import Mathlib
/-!
# One wall, two ways to forget
A bit is kept by one square wall: height `E` (eV), thickness `d` (nm). It is lost over the top by heat, or through the wall.
EVERYTHING PHYSICAL IS A HYPOTHESIS, with its own name. What is proved is "if these hold, then ...", not a law of nature.
To get a floor the loss must be AT LEAST so much, hence the direction of `heat` and `through`.
`through` is the WKB form for a square wall; a real wall is not square, and has defects, which lose more.
-/
namespace OneWall
open Real

/-- decay constant of a wall: `K = 2 m_e / hbar^2` in 1/(eV nm^2), `m` the mass in electron masses -/
noncomputable def kappa (K m E : ℝ) : ℝ := √(K * m * E)

/-- chance that a bit losing at rate `L` is gone by time `t` -/
noncomputable def lost (L t : ℝ) : ℝ := 1 - exp (-(L * t))

/-- the assumptions -/
structure Wall where
  (E d kT f t eps L K m : ℝ)
  hE : 0 < E
  hkT : 0 < kT
  hf : 0 < f
  ht : 0 < t
  e0 : 0 < eps
  e1 : eps < 1
  hK : 0 < K
  hm : 0 < m
  /-- over the top: at least this rate -/
  heat : f * exp (-(E / kT)) ≤ L
  /-- through the wall: at least this rate (square wall, WKB) -/
  through : f * exp (-(2 * kappa K m E * d)) ≤ L
  /-- what we ask of the memory -/
  keeps : lost L t ≤ eps

variable (w : Wall)
/-- the one number both ways share: `ln (f t / -ln (1 - eps))` -/
noncomputable def Wall.need : ℝ := log (w.f * w.t / -log (1 - w.eps))

theorem allow_pos : 0 < -log (1 - w.eps) := by
  have := log_neg (sub_pos.mpr w.e1) (by linarith [w.e0]); linarith

theorem rate_small : w.L * w.t ≤ -log (1 - w.eps) := by
  have h := w.keeps; unfold lost at h
  have := log_le_log (sub_pos.mpr w.e1) (show 1 - w.eps ≤ exp (-(w.L * w.t)) by linarith)
  rw [log_exp] at this; linarith

theorem exponent (x : ℝ) (h : w.f * exp (-x) ≤ w.L) : w.need ≤ x := by
  have a := allow_pos w
  have h1 : w.f * exp (-x) * w.t ≤ -log (1 - w.eps) := (mul_le_mul_of_nonneg_right h w.ht.le).trans (rate_small w)
  unfold Wall.need
  rw [log_le_iff_le_exp (div_pos (mul_pos w.hf w.ht) a), div_le_iff₀ a]
  calc w.f * w.t = exp x * (w.f * exp (-x) * w.t) := by
        have : exp x * exp (-x) = 1 := by rw [← exp_add]; simp
        linear_combination (-(w.f * w.t)) * this
    _ ≤ _ := mul_le_mul_of_nonneg_left h1 (exp_pos x).le

/-- A, height -/
theorem height_floor : w.kT * w.need ≤ w.E := by
  have := exponent w _ w.heat; rwa [le_div_iff₀ w.hkT, mul_comm] at this

theorem kappa_pos : 0 < kappa w.K w.m w.E := sqrt_pos.mpr (mul_pos (mul_pos w.hK w.hm) w.hE)

/-- A, thickness -/
theorem thickness_floor : w.need / (2 * kappa w.K w.m w.E) ≤ w.d := by
  have k := kappa_pos w
  rw [div_le_iff₀ (by positivity), mul_comm]; exact exponent w _ w.through

/-- A, thickness when walls higher than `Emax` are not to be had -/
theorem thickness_floor_max (Emax : ℝ) (h : w.E ≤ Emax) (n : 0 ≤ w.need) : w.need / (2 * kappa w.K w.m Emax) ≤ w.d := by
  refine le_trans ?_ (thickness_floor w)
  have k := kappa_pos w
  exact div_le_div_of_nonneg_left n (by positivity)
    (mul_le_mul_of_nonneg_left (sqrt_le_sqrt (mul_le_mul_of_nonneg_left h (mul_pos w.hK w.hm).le)) (by norm_num))

/-- B. `n` cells, each with a box of its own with sides of at least one wall (`boxes`), `b` bits at most in each, inside volume `V` (`fit`) -/
theorem volume_floor {d0 v V b bits : ℝ} {n : ℕ} (h0 : 0 < d0) (hb : 0 < b) (boxes : d0 ^ 3 ≤ v) (fit : n * v ≤ V) (hold : bits ≤ n * b) :
    bits * d0 ^ 3 / b ≤ V ∧ bits ≤ b * V / d0 ^ 3 := by
  have c : 0 < d0 ^ 3 := by positivity
  have h1 : (n : ℝ) * d0 ^ 3 ≤ V := (mul_le_mul_of_nonneg_left boxes n.cast_nonneg).trans fit
  have h2 : bits * d0 ^ 3 ≤ V * b := by
    calc bits * d0 ^ 3 ≤ n * b * d0 ^ 3 := mul_le_mul_of_nonneg_right hold c.le
      _ = n * d0 ^ 3 * b := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right h1 hb.le
  exact ⟨(div_le_iff₀ hb).mpr h2, (le_div_iff₀ c).mpr (by linarith)⟩

/-- C. The chain: a bit that is kept so long costs at least the material of its share of wall, at price `c` for a volume -/
theorem cost_floor {v V b bits c price : ℝ} {n : ℕ} (need : 0 < w.need) (hb : 0 < b) (hc : 0 ≤ c) (bp : 0 < bits)
    (boxes : w.d ^ 3 ≤ v) (fit : n * v ≤ V) (hold : bits ≤ n * b) (pay : c * V ≤ price) :
    c * (w.need / (2 * kappa w.K w.m w.E)) ^ 3 / b ≤ price / bits := by
  have k := kappa_pos w
  have p : 0 < w.need / (2 * kappa w.K w.m w.E) := by positivity
  have h := (volume_floor p hb ((pow_le_pow_left₀ p.le (thickness_floor w) 3).trans boxes) fit hold).1
  rw [le_div_iff₀ bp]
  calc _ = c * (bits * (w.need / (2 * kappa w.K w.m w.E)) ^ 3 / b) := by ring
    _ ≤ c * V := mul_le_mul_of_nonneg_left h hc
    _ ≤ _ := pay

/-! ## Numbers, by intervals -/
theorem log_ge {x : ℝ} (p q : ℕ) (hx : 0 < x) (hq : 0 < q) (h : (2.7182818286 : ℝ) ^ p ≤ x ^ q) : (p : ℝ) / q ≤ log x := by
  rw [div_le_iff₀ (by exact_mod_cast hq), mul_comm, ← log_pow, le_log_iff_exp_le (by positivity)]
  have : exp (p : ℝ) = exp 1 ^ p := by rw [← exp_nat_mul]; simp
  rw [this]; exact (pow_le_pow_left₀ (exp_pos 1).le exp_one_lt_d9.le p).trans h
theorem log_le {x : ℝ} (p q : ℕ) (hx : 0 < x) (hq : 0 < q) (h : x ^ q ≤ (2.7182818283 : ℝ) ^ p) : log x ≤ (p : ℝ) / q := by
  rw [le_div_iff₀ (by exact_mod_cast hq), mul_comm, ← log_pow, log_le_iff_le_exp (by positivity)]
  have : exp (p : ℝ) = exp 1 ^ p := by rw [← exp_nat_mul]; simp
  rw [this]; exact h.trans (pow_le_pow_left₀ (by norm_num) exp_one_gt_d9.le p)

/-- 1e13 tries a second, 10 years (3.156e8 s), lost with chance 1 - 1/e -/
theorem ten_years : (49.4 : ℝ) ≤ log (1e13 * 3.156e8) ∧ log (1e13 * 3.156e8) ≤ 49.6 := by
  constructor
  · have := log_ge (x := 1e13 * 3.156e8) 247 5 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith
  · have := log_le (x := 1e13 * 3.156e8) 248 5 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith
/-- the same for 3 days (259200 s) -/
theorem three_days : (42.2 : ℝ) ≤ log (1e13 * 259200) ∧ log (1e13 * 259200) ≤ 42.6 := by
  constructor
  · have := log_ge (x := 1e13 * 259200) 211 5 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith
  · have := log_le (x := 1e13 * 259200) 213 5 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith

/-- electron, 3 eV, mass 0.4: decay constant between 5.61 and 5.62 per nm, for `2 m_e / hbar^2` between 26.24 and 26.25 -/
theorem electron_kappa {K : ℝ} (h1 : 26.24 ≤ K) (h2 : K ≤ 26.25) : 5.61 ≤ kappa K 0.4 3 ∧ kappa K 0.4 3 ≤ 5.62 := by
  unfold kappa
  exact ⟨le_sqrt_of_sq_le (by nlinarith), sqrt_le_iff.mpr ⟨by norm_num, by nlinarith⟩⟩

theorem between {l k a b p q : ℝ} (hl : a ≤ l) (hu : l ≤ b) (h1 : p ≤ k) (h2 : k ≤ q) (ha : 0 ≤ a) (hp : 0 < p) :
    a / (2 * q) ≤ l / (2 * k) ∧ l / (2 * k) ≤ b / (2 * p) := by
  have hk : 0 < k := hp.trans_le h1
  have hq : 0 < q := hk.trans_le h2
  constructor
  · rw [div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith [mul_le_mul hl h2 hk.le (ha.trans hl)]
  · rw [div_le_div_iff₀ (by positivity) (by positivity)]; nlinarith [mul_le_mul hu h1 hp.le ((ha.trans hl).trans hu)]

/-- 10 years: between 4.39 and 4.43 nm -/
theorem electron_ten_years {K : ℝ} (h1 : 26.24 ≤ K) (h2 : K ≤ 26.25) :
    4.39 ≤ log (1e13 * 3.156e8) / (2 * kappa K 0.4 3) ∧ log (1e13 * 3.156e8) / (2 * kappa K 0.4 3) ≤ 4.43 := by
  obtain ⟨a, b⟩ := ten_years; obtain ⟨p, q⟩ := electron_kappa h1 h2
  obtain ⟨x, y⟩ := between a b p q (by norm_num) (by norm_num)
  exact ⟨le_trans (by norm_num) x, y.trans (by norm_num)⟩
/-- 3 days: between 3.75 and 3.80 nm -/
theorem electron_three_days {K : ℝ} (h1 : 26.24 ≤ K) (h2 : K ≤ 26.25) :
    3.75 ≤ log (1e13 * 259200) / (2 * kappa K 0.4 3) ∧ log (1e13 * 259200) / (2 * kappa K 0.4 3) ≤ 3.80 := by
  obtain ⟨a, b⟩ := three_days; obtain ⟨p, q⟩ := electron_kappa h1 h2
  obtain ⟨x, y⟩ := between a b p q (by norm_num) (by norm_num)
  exact ⟨le_trans (by norm_num) x, y.trans (by norm_num)⟩

/-! ### Material at the wall: 302 GB, 3 days, 0.5% may be lost -/
theorem allow_half : (0.005 : ℝ) ≤ -log (1 - 0.005) ∧ -log (1 - 0.005) ≤ 1 / 199 := by
  have e : -log (1 - 0.005 : ℝ) = log (1 / 0.995) := by rw [one_div, log_inv]; norm_num
  rw [e]; constructor
  · have := log_ge (x := (1 / 0.995 : ℝ)) 1 200 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith
  · have := log_le (x := (1 / 0.995 : ℝ)) 1 199 (by norm_num) (by norm_num) (by norm_num); norm_num at this ⊢; linarith
theorem three_days_half : (47.6 : ℝ) ≤ log (1e13 * 259200 / -log (1 - 0.005)) ∧ log (1e13 * 259200 / -log (1 - 0.005)) ≤ 47.75 := by
  obtain ⟨a, b⟩ := allow_half
  have p : (0 : ℝ) < -log (1 - 0.005) := by linarith
  constructor
  · have h := log_ge (x := (1e13 * 259200 / (1 / 199) : ℝ)) 238 5 (by norm_num) (by norm_num) (by norm_num)
    have g := log_le_log (by norm_num) (div_le_div_of_nonneg_left (by norm_num : (0 : ℝ) ≤ 1e13 * 259200) p b)
    norm_num at h g ⊢; linarith
  · have h := log_le (x := (1e13 * 259200 / 0.005 : ℝ)) 191 4 (by norm_num) (by norm_num) (by norm_num)
    have g := log_le_log (by positivity) (div_le_div_of_nonneg_left (by norm_num : (0 : ℝ) ≤ 1e13 * 259200) (by norm_num) a)
    norm_num at h g ⊢; linarith
/-- 2.4138e12 bits, one wall cubed for each, silicon of 2.33e-24 kg in a nm^3 at 1.43 to 3.05 dollars a kg: 0.5 to 1.4 billionths of a dollar.
The price is a market price, not physics. -/
theorem material_at_the_wall {K price : ℝ} (h1 : 26.24 ≤ K) (h2 : K ≤ 26.25) (p1 : 1.43 ≤ price) (p2 : price ≤ 3.05) :
    5.9e-10 ≤ 2.4138e12 * (log (1e13 * 259200 / -log (1 - 0.005)) / (2 * kappa K 0.4 3)) ^ 3 * 2.33e-24 * price ∧
      2.4138e12 * (log (1e13 * 259200 / -log (1 - 0.005)) / (2 * kappa K 0.4 3)) ^ 3 * 2.33e-24 * price ≤ 1.4e-9 := by
  obtain ⟨a, b⟩ := three_days_half; obtain ⟨p, q⟩ := electron_kappa h1 h2
  obtain ⟨x, y⟩ := between a b p q (by norm_num) (by norm_num)
  set d := log (1e13 * 259200 / -log (1 - 0.005)) / (2 * kappa K 0.4 3)
  have x' : (4.23 : ℝ) ≤ d := le_trans (by norm_num) x
  have y' : d ≤ 4.26 := y.trans (by norm_num)
  have l := pow_le_pow_left₀ (by norm_num) x' 3
  have u := pow_le_pow_left₀ (by linarith) y' 3
  have l2 := mul_le_mul l p1 (by norm_num) (by positivity)
  have u2 := mul_le_mul u p2 (by linarith) (by positivity)
  constructor <;> nlinarith

/-- thickness, when both the height and the mass are only known to be at most so much -/
theorem thickness_floor_box (Emax mmax : ℝ) (hE : w.E ≤ Emax) (hm : w.m ≤ mmax) (n : 0 ≤ w.need) :
    w.need / (2 * kappa w.K mmax Emax) ≤ w.d := by
  refine le_trans ?_ (thickness_floor w)
  have k := kappa_pos w
  have M : 0 ≤ mmax := w.hm.le.trans hm
  exact div_le_div_of_nonneg_left n (by positivity)
    (mul_le_mul_of_nonneg_left (sqrt_le_sqrt (mul_le_mul (mul_le_mul_of_nonneg_left hm w.hK.le) hE w.hE.le (mul_nonneg w.hK.le M))) (by norm_num))

/-- any wall up to 9 eV with a mass up to 1, 0.06 s or longer, 0.5% lost: at least 1.05 nm and 1.15 nm^3 -/
theorem best_corner (hf : w.f = 1e13) (ht : 0.06 ≤ w.t) (he : w.eps = 0.005) (hK : w.K ≤ 26.25) (hE : w.E ≤ 9) (hm : w.m ≤ 1) :
    1.05 ≤ w.d ∧ 1.15 ≤ w.d ^ 3 := by
  obtain ⟨a, b⟩ := allow_half
  have p : (0 : ℝ) < -log (1 - 0.005) := by linarith
  have n : (32.33 : ℝ) ≤ w.need := by
    unfold Wall.need; rw [hf, he]
    have h := log_ge (x := (1e13 * 0.06 / (1 / 199) : ℝ)) 97 3 (by norm_num) (by norm_num) (by norm_num)
    have g : log (1e13 * 0.06 / (1 / 199)) ≤ log (1e13 * w.t / -log (1 - 0.005)) := by
      refine log_le_log (by norm_num) ?_
      exact (div_le_div_of_nonneg_left (by norm_num) p b).trans (div_le_div_of_nonneg_right (by linarith) p.le)
    norm_num at h g ⊢; linarith
  have t := thickness_floor_box w 9 1 hE hm (by linarith)
  have k : kappa w.K 1 9 ≤ 15.38 := by unfold kappa; exact sqrt_le_iff.mpr ⟨by norm_num, by nlinarith⟩
  have k0 : 0 < kappa w.K 1 9 := by unfold kappa; exact sqrt_pos.mpr (by nlinarith [w.hK])
  have d : (1.05 : ℝ) ≤ w.d := by
    refine le_trans ?_ t
    rw [le_div_iff₀ (by positivity)]; nlinarith
  exact ⟨d, le_trans (by norm_num) (pow_le_pow_left₀ (by norm_num) d 3)⟩

end OneWall
#print axioms OneWall.height_floor
#print axioms OneWall.thickness_floor_max
#print axioms OneWall.cost_floor
#print axioms OneWall.electron_ten_years
#print axioms OneWall.electron_three_days
#print axioms OneWall.material_at_the_wall
#print axioms OneWall.best_corner
