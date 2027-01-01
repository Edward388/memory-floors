import Mathlib
/-!
# Telling fine wires apart with coarse wires that touch them by chance
`N` fine wires cross `M` coarse wires. At each crossing there is a contact or not; `c i j = true` says that fine wire `i` has a contact with coarse wire `j`.
Wire `i` is shadowed by `k` if every contact of `i` is also one of `k`: whatever is done to single out `i`, `k` answers too.
Proved: (1) fewer than `log2 N` coarse wires can never do it; (2) among all patterns, one given wire shadows another in exactly (3/4)^M of them;
(3) some wire is shadowed in at most N^2 (3/4)^M of all patterns. The assumption behind "of all patterns": each contact is there with chance 1/2, independently. This is counting, not physics.
-/
open Finset
namespace RandomNames
variable {N M : ℕ}

/-- `a` is shadowed by `b` -/
abbrev Shadow (a b : Fin M → Bool) : Prop := ∀ j, a j = true → b j = true

/-- all names different: at least `log2 N` coarse wires -/
theorem names_needed (c : Fin N → Fin M → Bool) (h : Function.Injective c) : N ≤ 2 ^ M := by
  simpa using Fintype.card_le_of_injective c h

/-- pairs of patterns where the one is shadowed: 3^M of 4^M -/
theorem shadow_pairs : Fintype.card {p : (Fin M → Bool) × (Fin M → Bool) // Shadow p.1 p.2} = 3 ^ M := by
  let e : {p : (Fin M → Bool) × (Fin M → Bool) // Shadow p.1 p.2} ≃ (Fin M → {q : Bool × Bool // q.1 = true → q.2 = true}) :=
    { toFun := fun p j => ⟨(p.1.1 j, p.1.2 j), p.2 j⟩
      invFun := fun f => ⟨(fun j => (f j).1.1, fun j => (f j).1.2), fun j => (f j).2⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  rw [Fintype.card_congr e, Fintype.card_fun, Fintype.card_fin]
  congr 1

/-- patterns of all `N` wires in which wire `i` is shadowed by wire `k`: a share of exactly (3/4)^M -/
theorem one_pair (i k : Fin N) (hik : k ≠ i) :
    (univ.filter fun c : Fin N → Fin M → Bool => Shadow (c i) (c k)).card * 4 ^ M = 3 ^ M * Fintype.card (Fin N → Fin M → Bool) := by
  classical
  let R := {j : {j : Fin N // j ≠ i} // j ≠ ⟨k, hik⟩} → (Fin M → Bool)
  let e : (Fin N → Fin M → Bool) ≃ (Fin M → Bool) × ((Fin M → Bool) × R) :=
    (Equiv.funSplitAt i (Fin M → Bool)).trans (Equiv.prodCongr (Equiv.refl _) (Equiv.funSplitAt (⟨k, hik⟩ : {j : Fin N // j ≠ i}) (Fin M → Bool)))
  have h1 : ∀ c, (e c).1 = c i := fun _ => rfl
  have h2 : ∀ c, (e c).2.1 = c k := fun _ => rfl
  have bad : (univ.filter fun c : Fin N → Fin M → Bool => Shadow (c i) (c k)).card = 3 ^ M * Fintype.card R := by
    rw [← shadow_pairs (M := M), ← Fintype.card_prod, ← Fintype.card_subtype]
    refine Fintype.card_congr
      { toFun := fun c => (⟨((e c.1).1, (e c.1).2.1), c.2⟩, (e c.1).2.2)
        invFun := fun p => ⟨e.symm (p.1.1.1, (p.1.1.2, p.2)), ?_⟩
        left_inv := ?_
        right_inv := ?_ }
    · have q := p.1.2
      have a1 := h1 (e.symm (p.1.1.1, (p.1.1.2, p.2))); have a2 := h2 (e.symm (p.1.1.1, (p.1.1.2, p.2)))
      rw [Equiv.apply_symm_apply] at a1 a2
      show Shadow _ _
      rw [← a1, ← a2]; exact q
    · intro c; apply Subtype.ext; exact e.symm_apply_apply c.1
    · intro p; simp
  have all : Fintype.card (Fin N → Fin M → Bool) = 4 ^ M * Fintype.card R := by
    rw [Fintype.card_congr e, Fintype.card_prod, Fintype.card_prod, ← mul_assoc]
    congr 1
    simp only [Fintype.card_fun, Fintype.card_fin, Fintype.card_bool]
    rw [← mul_pow]; norm_num
  rw [bad, all]; ring

/-- patterns in which any wire is shadowed by another: at most a share of N^2 (3/4)^M -/
theorem any_pair :
    (univ.filter fun c : Fin N → Fin M → Bool => ∃ i k, k ≠ i ∧ Shadow (c i) (c k)).card * 4 ^ M
      ≤ N ^ 2 * (3 ^ M * Fintype.card (Fin N → Fin M → Bool)) := by
  classical
  let P := (univ : Finset (Fin N × Fin N)).filter fun p => p.2 ≠ p.1
  have sub : (univ.filter fun c : Fin N → Fin M → Bool => ∃ i k, k ≠ i ∧ Shadow (c i) (c k)) ⊆
      P.biUnion fun p => univ.filter fun c : Fin N → Fin M → Bool => Shadow (c p.1) (c p.2) := by
    intro c hc
    obtain ⟨i, k, h, s⟩ := (mem_filter.mp hc).2
    exact mem_biUnion.mpr ⟨(i, k), mem_filter.mpr ⟨mem_univ _, h⟩, mem_filter.mpr ⟨mem_univ _, s⟩⟩
  calc _ ≤ (∑ p ∈ P, (univ.filter fun c : Fin N → Fin M → Bool => Shadow (c p.1) (c p.2)).card) * 4 ^ M :=
        Nat.mul_le_mul_right _ ((card_le_card sub).trans card_biUnion_le)
    _ = ∑ p ∈ P, 3 ^ M * Fintype.card (Fin N → Fin M → Bool) := by
        rw [sum_mul]; exact sum_congr rfl fun p hp => one_pair p.1 p.2 (mem_filter.mp hp).2
    _ = P.card * (3 ^ M * Fintype.card (Fin N → Fin M → Bool)) := by rw [sum_const, smul_eq_mul]
    _ ≤ _ := Nat.mul_le_mul_right _ (by
        calc P.card ≤ (univ : Finset (Fin N × Fin N)).card := card_filter_le _ _
          _ = N ^ 2 := by simp [sq])

end RandomNames

#print axioms RandomNames.names_needed
#print axioms RandomNames.shadow_pairs
#print axioms RandomNames.one_pair
#print axioms RandomNames.any_pair
