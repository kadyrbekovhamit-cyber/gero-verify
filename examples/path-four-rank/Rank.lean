import Mathlib.LinearAlgebra.FiniteDimensional.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/- Lovász & Szegedy, 1010.5159v1, §2.1, Lemmas 3.13 and 3.14.
   Two target vertices with weights (1,0), loops deterministic 1,
   cross edge uniformly 0 or 1. Graphs are encoded by multiplicities.
   No symmetry/loop hypotheses on the input are needed: one can store
   the multiplicities above the diagonal and zero out all other entries. -/
noncomputable section
open Finset
namespace ZeroMass

def weight (i : Bool) : ℝ := if i then 0 else 1
def moment (i j : Bool) (k : ℕ) : ℝ :=
  if i = j then 1 else ((0:ℝ)^k + 1^k)/2

theorem normalized : 0 ≤ weight true ∧ 0 ≤ weight false ∧
    weight false + weight true = 1 ∧ moment true false 1 = 1/2 ∧
    moment true false 2 = 1/2 := by norm_num [weight, moment]

abbrev Graph (n : ℕ) := Fin n → Fin n → ℕ
def hom {n : ℕ} (F : Graph n) : ℝ :=
  ∑ g : Fin n → Bool, (∏ i, weight (g i)) *
    ∏ i, ∏ j, moment (g i) (g j) (F i j)

theorem value {n : ℕ} (F : Graph n) : hom F = 1 := by
  unfold hom
  rw [Finset.sum_eq_single (fun _ => false)]
  · simp [moment, weight]
  · intro g _ h
    have ex : ∃ i, g i = true := by
      by_contra hn
      apply h
      funext i
      cases hi : g i with
      | false => rfl
      | true => exact (hn ⟨i,hi⟩).elim
    obtain ⟨i,hi⟩ := ex
    rw [Finset.prod_eq_zero (mem_univ i) (by simp [hi, weight] : weight (g i) = 0), zero_mul]
  · simp

-- Includes every finite or infinite family of glued graphs.
theorem rankOne {I : Type} [Nonempty I] (n : I → I → ℕ)
    (glue : (i j : I) → Graph (n i j)) :
    Module.finrank ℝ (Submodule.span ℝ
      (Set.range (fun i j => hom (glue i j)))) = 1 := by
  have he : (fun i j => hom (glue i j)) = (fun _ _ : I => (1:ℝ)) := by
    funext i j
    exact value (glue i j)
  rw [he, Set.range_const]
  apply finrank_span_singleton
  exact fun h => one_ne_zero (congrFun h (Classical.arbitrary I) : (1:ℝ) = 0)

-- Specialization to P_n on the labelled vertex set: gluing adds multiplicities.
def dimP (n : ℕ) := Module.finrank ℝ (Submodule.span ℝ
    (Set.range (fun (F G : Graph n) => hom (F + G))))

theorem dim_exact (n : ℕ) : dimP n = 1 :=
  rankOne (fun (_ _ : Graph n) => n) (fun F G => F + G)

-- With log base 2 the objective in (9) is xy, since p_01 = p_10 = 2
-- and p_00 = p_11 = 1. Its maximum on the simplex is 1/4.
theorem maximum : (∀ x y : ℝ, x+y = 1 → x*y ≤ 1/4) ∧
    (1/2:ℝ)+(1/2) = 1 ∧ (1/2:ℝ)*(1/2) = 1/4 := by
  refine ⟨?_, by norm_num⟩
  intro x y h
  nlinarith [sq_nonneg (x-y), congrArg (fun z : ℝ => z^2) h]

theorem failedBound : ¬ ((2:ℝ)^(12^2/4 : ℕ) / 2^(2*12 : ℕ) ≤ (dimP 12 : ℝ)) := by
  rw [dim_exact]
  norm_num

#print axioms normalized
#print axioms value
#print axioms rankOne
#print axioms dim_exact
#print axioms maximum
#print axioms failedBound
end ZeroMass
