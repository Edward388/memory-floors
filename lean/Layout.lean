/-
Theorem first, layout second. Two small statements behind designs No. 4 and the line layout.
Core Lean only. Statements about numbers, not about a chip.
-/
namespace Layout

/-- Line lengths. A group read with frequency `g^3` sits on lines of length `l`; its read time
grows as `l^2`, its share of driver area as `1/l`. With a price `2 m^3` on area, the sum
`g^3 l^2 + 2 m^3 / l` is never below `3 g m^2`. Multiplied by `l` this is the line below.
Equality holds exactly at `g l = m`: the length falls as the cube root of the frequency. -/
theorem line_bound (g l m : Nat) : 3 * (g * l) * m * m ≤ (g * l) * (g * l) * (g * l) + 2 * (m * m * m) := by
  generalize g * l = x
  rcases Nat.le_total x m with h | h
  · obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le h
    have : x * x * x + 2 * ((x + d) * (x + d) * (x + d)) = 3 * x * (x + d) * (x + d) + (3 * x * d * d + 2 * (d * d * d)) := by grind
    omega
  · obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le h
    have : (m + d) * (m + d) * (m + d) + 2 * (m * m * m) = 3 * (m + d) * m * m + (3 * m * d * d + d * d * d) := by grind
    omega

theorem line_best (g l m : Nat) (h : g * l = m) :
    3 * (g * l) * m * m = (g * l) * (g * l) * (g * l) + 2 * (m * m * m) := by subst h; grind

/-- Three layers. Of `n` reads, `a` miss the first layer and `b` of those miss the second.
If the misses stay in the budget, so does the total time: the check the design must pass. -/
theorem three_layers (n a b t0 t1 t2 line : Nat) (h : a * t1 + b * t2 ≤ n * (line - t0)) (h0 : t0 ≤ line) :
    n * t0 + a * t1 + b * t2 ≤ n * line := by
  have : n * line = n * t0 + n * (line - t0) := by rw [← Nat.mul_add, Nat.add_sub_cancel' h0]
  omega

/-- When the middle layer pays: if every miss of the first layer costs `t1` and only `b` of `a`
go on to `t2`, it is faster than going straight to `t2` exactly when `a t1 < (a - b) t2`. -/
theorem middle_pays (a b t1 t2 : Nat) (h : b ≤ a) : a * t1 + b * t2 < a * t2 ↔ a * t1 < (a - b) * t2 := by
  have : a * t2 = (a - b) * t2 + b * t2 := by rw [← Nat.add_mul, Nat.sub_add_cancel h]
  omega

end Layout

#print axioms Layout.line_bound
#print axioms Layout.three_layers
#print axioms Layout.middle_pays
