/-!
# A sum made inside the memory can be checked from outside
A chip multiplies the rows of a table `W` by a list `x` and sends out one answer for each row. One more row, the sum of all rows, is stored too.
Then the answers must add up to the answer of that row. No library is used. The method is old (checksums for matrix products, Huang and Abraham 1984; random checks, Freivalds 1977). Nothing here is about a real chip.
-/
namespace SumCheck

/-- `f 0 + ... + f (n-1)` -/
def sum : Nat → (Nat → Int) → Int
  | 0, _ => 0
  | n + 1, f => sum n f + f n

theorem sum_zero (m : Nat) : sum m (fun _ => 0) = 0 := by
  induction m with
  | zero => rfl
  | succ m ih => simp [sum, ih]

theorem sum_add (m : Nat) (f g : Nat → Int) : sum m (fun j => f j + g j) = sum m f + sum m g := by
  induction m with
  | zero => rfl
  | succ m ih => simp only [sum, ih]; omega

theorem sum_congr (n : Nat) (f g : Nat → Int) (h : ∀ i, i < n → f i = g i) : sum n f = sum n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [sum]; rw [ih (fun i hi => h i (by omega)), h n (by omega)]

/-- the right answer of row `i` -/
def answer (m : Nat) (W : Nat → Nat → Int) (x : Nat → Int) (i : Nat) : Int := sum m (fun j => W i j * x j)

/-- the extra row: each row weighted by `r`, added up -/
def extra (n : Nat) (r : Nat → Int) (W : Nat → Nat → Int) (j : Nat) : Int := sum n (fun i => r i * W i j)

/-- right answers always agree with the extra row -/
theorem right_answers_agree (n m : Nat) (r : Nat → Int) (W : Nat → Nat → Int) (x : Nat → Int) :
    sum n (fun i => r i * answer m W x i) = sum m (fun j => extra n r W j * x j) := by
  induction n with
  | zero => simp [sum, extra, sum_zero]
  | succ n ih =>
    have h : (fun j => extra (n + 1) r W j * x j) = fun j => extra n r W j * x j + r n * (W n j * x j) := by
      funext j; simp only [extra, sum, Int.add_mul, Int.mul_assoc]
    have k : ∀ m, sum m (fun j => r n * (W n j * x j)) = r n * sum m (fun j => W n j * x j) := by
      intro m; induction m with
      | zero => simp [sum]
      | succ m ih => simp only [sum, ih, Int.mul_add]
    rw [h, sum_add, k]; simp only [sum]; rw [ih]; rfl

/-- if answers are wrong in one row, however many bits of it, the plain sum always shows it -/
theorem one_wrong_row_is_noticed (n : Nat) (a b : Nat → Int) (i : Nat) (hi : i < n)
    (same : ∀ k, k ≠ i → b k = a k) (wrong : b i ≠ a i) : sum n b ≠ sum n a := by
  induction n with
  | zero => omega
  | succ n ih =>
    simp only [sum]
    by_cases h : i = n
    · subst h; rw [sum_congr i b a (fun k hk => same k (by omega))]; omega
    · have := ih (by omega); rw [same n (by omega)]; omega

/-- several wrong rows can cancel in a plain sum. With a secret random weight counted modulo a prime, at most one
value of that weight hides the error: two such values are equal modulo `p` -/
theorem at_most_one_weight_hides (p d s r r' : Int) (hp : Int.gcd p d = 1)
    (h : p ∣ r * d + s) (h' : p ∣ r' * d + s) : p ∣ r - r' := by
  have e : p ∣ d * (r - r') := by
    have q := Int.dvd_sub h h'
    have w : r * d + s - (r' * d + s) = d * (r - r') := by rw [Int.mul_sub, Int.mul_comm d r, Int.mul_comm d r']; omega
    rwa [w] at q
  have g := Int.dvd_gcd_mul_iff_dvd_mul.mpr e
  rw [hp] at g; simpa using g

end SumCheck
#print axioms SumCheck.right_answers_agree
#print axioms SumCheck.one_wrong_row_is_noticed
#print axioms SumCheck.at_most_one_weight_hides
