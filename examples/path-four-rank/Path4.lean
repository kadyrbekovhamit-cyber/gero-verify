import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/- Lovász–Szegedy, arXiv:1010.5159v1, Lemma 3.12(b).
   Four equally weighted vertices forming a loopless path. -/
noncomputable section
namespace Path4
abbrev V := Fin 4
def adj (i j : V) : Bool :=
  decide (i.val+1 = j.val ∨ j.val+1 = i.val)
theorem twinFree : ∀ i j : V, i ≠ j → ∃ k : V, adj i k ≠ adj j k := by decide
theorem simple : (∀ i, adj i i = false) ∧ (∀ i j, adj i j = adj j i) := by decide
theorem positiveNormalized : (0:ℝ) < 1/4 ∧ (∑ _i : V, (1:ℝ)/4) = 1 := by
  norm_num [V]

-- A pair of labels maps to an ordered pair. Isomorphisms of the
-- induced images respecting both labels preserve equality and adjacency.
def sameType (p q : V × V) : Prop :=
  (p.1 = p.2 ↔ q.1 = q.2) ∧ adj p.1 p.2 = adj q.1 q.2
instance (p q : V × V) : Decidable (sameType p q) := by unfold sameType; infer_instance
def reps : Fin 3 → V × V := ![(0,0),(0,1),(0,2)]
theorem distinct : ∀ i j : Fin 3, sameType (reps i) (reps j) → i = j := by decide
theorem exhaustive : ∀ x y : V, ∃ i : Fin 3, sameType (x,y) (reps i) := by decide

-- Two labelled vertices and k parallel edges. The case k = 0 has density 1.
def density (k : ℕ) : ℝ :=
  ∑ i : V, ∑ j : V, ((1:ℝ)/4)*((1:ℝ)/4)*(if adj i j then (1:ℝ) else 0)^k
theorem empty : density 0 = 1 := by norm_num [density,V]
theorem edges (k : ℕ) : density (k+1) = 3/8 := by
  norm_num [density,V,Fin.sum_univ_succ,adj,zero_pow]
def row (i j : ℕ) := density (i+j)
theorem twoRows (i : ℕ) : row i = row 0 ∨ row i = row 1 := by
  cases i with
  | zero => exact Or.inl rfl
  | succ n =>
    right
    funext j
    unfold row
    rw [Nat.succ_add, Nat.one_add, edges, edges]
theorem minor : row 0 0 * row 1 1 - row 0 1 * row 1 0 = 15/64 := by
  change density 0 * density (1+1) - density (0+1)*density (0+1) = _
  rw [empty, edges, edges]
  norm_num
#print axioms twinFree
#print axioms simple
#print axioms positiveNormalized
#print axioms distinct
#print axioms exhaustive
#print axioms twoRows
#print axioms minor
end Path4

namespace Path4
-- One anchor label and m other labels. Each other label independently
-- chooses one of the two nonadjacent vertices 0 and 2.
def assignment {m : ℕ} (b : Fin m → Bool) : Option (Fin m) → V
  | none => 0
  | some j => if b j then 2 else 0

theorem invisible {m : ℕ} (b : Fin m → Bool) (i j : Option (Fin m)) :
    adj (assignment b i) (assignment b j) = false := by
  have h (k : Option (Fin m)) : assignment b k = 0 ∨ assignment b k = 2 := by
    cases k with
    | none => exact Or.inl rfl
    | some k => cases hk : b k <;> simp [assignment,hk]
  rcases h i with hi|hi <;> rcases h j with hj|hj <;> rw [hi, hj] <;> decide

-- Equality of image vertices is preserved by any labelled isomorphism.
theorem separated {m : ℕ} (b c : Fin m → Bool)
    (iso : ∀ i j, assignment b i = assignment b j ↔ assignment c i = assignment c j) :
    b = c := by
  funext j
  have e := iso (some j) none
  cases hb : b j <;> cases hc : c j <;> simp [assignment,hb,hc] at e ⊢

theorem familySize (m : ℕ) : Fintype.card (Fin m → Bool) = 2 ^ m := by simp
theorem twenty : Fintype.card (Fin 19 → Bool) = 524288 := by rw [familySize]; norm_num
#print axioms invisible
#print axioms separated
#print axioms familySize
#print axioms twenty
end Path4
