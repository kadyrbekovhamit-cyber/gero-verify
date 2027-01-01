import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Order.Interval.Set.Infinite
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

/- Lovász & Szegedy, arXiv:1010.5159v1, Remark 3.11.
   For a labelled vertex and a rooted edge, the glued graphs are
   a vertex, an edge, and a rooted two-leaf star. -/
noncomputable section
namespace IntervalTest
open MeasureTheory Set
def degree (x : ℝ) := ∫ y in (0:ℝ)..1, |x-y|
def q (x : ℝ) := x^2 - x + 1/2

theorem noTransitivity (f : ℝ → ℝ) (h : ∀ x ∈ Icc (0:ℝ) 1, f x ∈ Icc (0:ℝ) 1)
    (iso : ∀ x ∈ Icc (0:ℝ) 1, ∀ y ∈ Icc (0:ℝ) 1, |f x - f y| = |x-y|) :
    f 0 ≠ 1/2 := by
  intro hf
  have h1 := h 1 (by simp)
  have hi := iso 0 (by simp) 1 (by simp)
  rw [hf] at hi
  have hlt : |(1:ℝ)/2-f 1| < 1 := abs_lt.mpr ⟨by linarith [h1.2], by linarith [h1.1]⟩
  rw [hi] at hlt
  norm_num at hlt

theorem evalDegree (x : ℝ) (h : x ∈ Icc (0:ℝ) 1) : degree x = q x := by
  have ct : Continuous (fun y : ℝ => |x-y|) := (continuous_const.sub continuous_id).abs
  unfold degree q
  rw [← intervalIntegral.integral_add_adjacent_intervals
    (ct.intervalIntegrable 0 x) (ct.intervalIntegrable x 1)]
  have a : (∫ y in (0:ℝ)..x, |x-y|) = ∫ y in (0:ℝ)..x, x-y := by
    apply intervalIntegral.integral_congr
    intro y hy
    rw [uIcc_of_le h.1] at hy
    exact abs_of_nonneg (sub_nonneg.mpr hy.2)
  have b : (∫ y in x..(1:ℝ), |x-y|) = ∫ y in x..(1:ℝ), y-x := by
    apply intervalIntegral.integral_congr
    intro y hy
    rw [uIcc_of_le h.2] at hy
    exact abs_sub_comm x y |>.trans (abs_of_nonneg (sub_nonneg.mpr hy.1))
  rw [a,b]
  have d (y : ℝ) : HasDerivAt (fun t => x*t - t^2/2) (x-y) y := by
    convert (((hasDerivAt_id' y).const_mul x).sub (((hasDerivAt_id' y).pow 2).div_const 2)) using 1; ring
  have e (y : ℝ) : HasDerivAt (fun t => t^2/2 - x*t) (y-x) y := by
    convert ((((hasDerivAt_id' y).pow 2).div_const 2).sub ((hasDerivAt_id' y).const_mul x)) using 1; ring
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => d y)
    ((continuous_const.sub continuous_id').intervalIntegrable _ _),
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => e y)
    ((continuous_id'.sub continuous_const).intervalIntegrable _ _)]
  ring

theorem moments :
    (∫ x in (0:ℝ)..1, degree x) = 1/3 ∧ (∫ x in (0:ℝ)..1, degree x ^ 2) = 7/60 := by
  have eq : EqOn degree q (uIcc 0 1) := by
    rw [uIcc_of_le (by norm_num : (0:ℝ) ≤ 1)]
    exact fun x hx => evalDegree x hx
  have eq2 : EqOn (fun x => degree x ^ 2) (fun x => q x ^ 2) (uIcc 0 1) :=
    fun x hx => congrArg (fun t : ℝ => t^2) (eq hx)
  have cq : Continuous q := ((continuous_id'.pow 2).sub continuous_id').add continuous_const
  have h (y : ℝ) : HasDerivAt (fun t => t^3/3 - t^2/2 + t/2) (q y) y := by
    have d := hasDerivAt_id' y
    unfold q
    convert ((((d.pow 3).div_const 3).sub ((d.pow 2).div_const 2)).add (d.div_const 2)) using 1; ring
  have h2 (y : ℝ) : HasDerivAt (fun t => t^5/5 - t^4/2 + t^3*2/3 - t^2/2 + t/4) (q y ^ 2) y := by
    have d := hasDerivAt_id' y
    unfold q
    convert ((((((d.pow 5).div_const 5).sub ((d.pow 4).div_const 2)).add
      (((d.pow 3).mul_const 2).div_const 3)).sub ((d.pow 2).div_const 2)).add (d.div_const 4)) using 1; ring
  rw [intervalIntegral.integral_congr eq, intervalIntegral.integral_congr eq2,
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => h y) (cq.intervalIntegrable _ _),
    intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => h2 y) ((cq.pow 2).intervalIntegrable _ _)]
  norm_num

theorem minor :
    (∫ _x in (0:ℝ)..1, (1:ℝ)) * (∫ x in (0:ℝ)..1, degree x ^ 2) -
      (∫ x in (0:ℝ)..1, degree x)^2 = 1/180 := by
  rw [moments.1, moments.2]
  norm_num
-- Rooted stars give the Gram matrix of 1, degree, degree², ...
-- The quadratic form is strictly positive for every nonzero polynomial.
theorem starPositive (p : Polynomial ℝ) (hp : p ≠ 0) :
    0 < ∫ x in (0:ℝ)..1, (p.eval (degree x))^2 := by
  have cq : Continuous q := ((continuous_id'.pow 2).sub continuous_id').add continuous_const
  have cp : Continuous (fun x => p.eval (q x)) := by
    clear hp
    induction p using Polynomial.induction_on' with
    | add f g hf hg =>
      simp only [Polynomial.eval_add]
      exact hf.add hg
    | monomial n r =>
      simp only [Polynomial.eval_monomial]
      exact continuous_const.mul (cq.pow n)
  have ex : ∃ x ∈ Ioo (0:ℝ) (1/2), p.eval (q x) ≠ 0 := by
    by_contra h
    apply hp
    apply Polynomial.eq_zero_of_infinite_isRoot
    have hi : InjOn q (Ioo (0:ℝ) (1/2)) := by
      intro x hx y hy he
      unfold q at he
      have hprod : (x-y)*(x+y-1) = 0 := by nlinarith
      rcases mul_eq_zero.mp hprod with ht | ht
      · exact sub_eq_zero.mp ht
      · linarith [hx.2, hy.2]
    have hinf := (infinite_image_iff hi).mpr (Ioo_infinite (by norm_num : (0:ℝ)<1/2))
    apply hinf.mono
    rintro _ ⟨x,hx,rfl⟩
    exact show p.eval (q x) = 0 from Classical.byContradiction fun hn => h ⟨x,hx,hn⟩
  have eq : EqOn (fun x => (p.eval (degree x))^2) (fun x => (p.eval (q x))^2) (uIcc 0 1) := by
    rw [uIcc_of_le (by norm_num : (0:ℝ) ≤ 1)]
    intro x hx
    dsimp
    rw [evalDegree x hx]
  rw [intervalIntegral.integral_congr eq]
  apply intervalIntegral.integral_pos (by norm_num) (cp.pow 2).continuousOn
  · exact fun x _ => sq_nonneg _
  obtain ⟨x,hx,hp'⟩ := ex
  exact ⟨x, ⟨hx.1.le, by linarith [hx.2]⟩, sq_pos_of_ne_zero hp'⟩

#print axioms starPositive
#print axioms noTransitivity
#print axioms moments
#print axioms minor
end IntervalTest
