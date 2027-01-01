import Mathlib
/-!
# A memory with dead cells whose places are known
`good` is the set of cells that work; a dead cell always reads 0. What is read from a written word is `read good w`.
Proved: with the places known, exactly `2^(good cells)` different contents can be told apart: a share 1 - f of the cells, no more and no less.
And: in a chain of `n` cells in series, one cell that blocks takes the whole chain away.
Counting, not physics: that the dead cells stay the same ones, and disturb no others, is assumed.
-/
namespace Dead
variable {n : ℕ}
def read (good : Finset (Fin n)) (w : Fin n → Bool) : Fin n → Bool := fun i => if i ∈ good then w i else false

/-- no more: any way to store `M` contents that can be read back has `M ≤ 2^good` -/
theorem no_more {M : ℕ} (good : Finset (Fin n)) (write : Fin M → Fin n → Bool) (back : (Fin n → Bool) → Fin M)
    (h : ∀ m, back (read good (write m)) = m) : M ≤ 2 ^ good.card := by
  have inj : Function.Injective fun (m : Fin M) (i : good) => write m i := by
    intro a b e
    rw [← h a, ← h b]; congr 1; funext i; unfold read
    split_ifs with hi
    · exact congrFun e ⟨i, hi⟩
    · rfl
  simpa using Fintype.card_le_of_injective _ inj

/-- no less: using the good cells alone, every content comes back -/
theorem no_less (good : Finset (Fin n)) : ∃ (write : (good → Bool) → Fin n → Bool) (back : (Fin n → Bool) → good → Bool),
    ∀ m, back (read good (write m)) = m :=
  ⟨fun m i => if h : i ∈ good then m ⟨i, h⟩ else false, fun r i => r i, fun m => by funext i; simp [read]⟩

/-- a chain conducts if no cell in it blocks -/
def conducts (ok : Fin n → Bool) : Prop := ∀ i, ok i = true
theorem one_blocks (ok : Fin n → Bool) (i : Fin n) (h : ok i = false) : ¬ conducts ok := fun c => by simp [c i] at h

/-- share of chains left when each cell blocks with chance `q`: at least `1 - n q`, and at most `exp (-n q)` -/
theorem chains_left (q : ℝ) (h1 : q ≤ 1) : 1 - n * q ≤ (1 - q) ^ n ∧ (1 - q) ^ n ≤ Real.exp (-(n * q)) := by
  constructor
  · have := one_add_mul_le_pow (a := -q) (by linarith) n; simpa [sub_eq_add_neg] using this
  · calc (1 - q) ^ n ≤ Real.exp (-q) ^ n := pow_le_pow_left₀ (by linarith) (Real.one_sub_le_exp_neg q) n
      _ = _ := by rw [← Real.exp_nat_mul]; ring_nf
end Dead
#print axioms Dead.no_more
#print axioms Dead.no_less
#print axioms Dead.chains_left
