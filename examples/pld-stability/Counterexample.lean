import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/- GERO Mathematics · Xamit Kadirbekov and Daniyal Kadirbekov.
   Four-vertex example for arXiv:2512.05463v2, Theorem 4.1.
   Real coefficients. All incidence maps are written in coordinates. -/
open Real
noncomputable section
namespace Gero

-- Edge order 01,02,12,03,13,23. The first three edges are old.
def cycle (x y z p q r : ℝ) : Prop :=
  -x-y-p = 0 ∧ x-z-q = 0 ∧ y+z-r = 0 ∧ p+q+r = 0

theorem initial (x y z : ℝ) :
    cycle x y z 0 0 0 ↔ y = -x ∧ z = x := by
  unfold cycle
  constructor
  · rintro ⟨a,b,_,_⟩
    constructor <;> linarith
  · rintro ⟨rfl,rfl⟩
    norm_num

-- In A, every cycle is x times the boundary of 012.
theorem diskA (x y z p : ℝ) :
    cycle x y z p 0 0 ↔ y = -x ∧ z = x ∧ p = 0 := by
  unfold cycle
  constructor
  · rintro ⟨a,b,_,d⟩
    refine ⟨?_,?_,?_⟩ <;> linarith
  · rintro ⟨rfl,rfl,rfl⟩
    norm_num

-- In B, every cycle bounds x[013]+y[023]+z[123].
theorem diskB (x y z p q r : ℝ) :
    cycle x y z p q r ↔ p = -x-y ∧ q = x-z ∧ r = y+z := by
  unfold cycle
  constructor
  · rintro ⟨a,b,c,_⟩
    refine ⟨?_,?_,?_⟩ <;> linarith
  · rintro ⟨rfl,rfl,rfl⟩
    refine ⟨?_,?_,?_,?_⟩ <;> ring

-- An admissible 2-chain has zero boundary on the new edges.
theorem restrictedB (x y z : ℝ) :
    (-x-y = 0 ∧ x-z = 0 ∧ y+z = 0) ↔ y = -x ∧ z = x := by
  simpa [cycle] using initial x y z

-- Restricted boundary sends scalar t to (t,-t,t). Its adjoint is
-- computed with Gram factor h on the domain, 1 in A and 3 in B.
theorem gramB (t : ℝ) : t^2 + (-t)^2 + t^2 = 3*t^2 := by ring

def adj (h x y z : ℝ) := (x-y+z)/h
theorem adjoint (h t x y z : ℝ) (hh : 0 < h) :
    h*t*adj h x y z = t*x + (-t)*y + t*z := by
  unfold adj
  field_simp
  ring

-- Quadratic form on the old edges, down term plus squared adjoint norm.
def energy (h x y z : ℝ) :=
  (-x-y)^2 + (x-z)^2 + (y+z)^2 + h*(adj h x y z)^2

def tr (h : ℝ) := energy h 1 0 0 + energy h 0 1 0 + energy h 0 0 1
def sig (x : ℝ) := min 10 (max 0 x)
theorem boundedSig (x : ℝ) : 0 ≤ sig x ∧ sig x ≤ 10 :=
  ⟨le_min (by norm_num) (le_max_left _ _), min_le_left _ _⟩

theorem traces : sig (tr 1) = 9 ∧ sig (tr 3) = 7 := by
  norm_num [tr, energy, adj, sig, min_def, max_def]

-- Recenter the pixel [-1,1] × [0,2] at the Gaussian centre (0,1).
def density (x y : ℝ) := exp (-(x^2 + y^2)/2) / (2*π)
def mass : ℝ := ∫ x in (-1 : ℝ)..1, ∫ y in (-1 : ℝ)..1, density x y

theorem density_lb {x y : ℝ} (hx : x ∈ Set.Icc (-1 : ℝ) 1)
    (hy : y ∈ Set.Icc (-1 : ℝ) 1) : 1/24 ≤ density x y := by
  have e : exp (-1) ≤ exp (-(x^2 + y^2)/2) := by
    apply exp_le_exp.mpr
    nlinarith [hx.1,hx.2,hy.1,hy.2]
  rw [exp_neg] at e
  have m : (1 : ℝ)/3 ≤ exp (-(x^2 + y^2)/2) :=
    (one_div_le_one_div_of_le (exp_pos 1) exp_one_lt_three.le).trans (by rwa [one_div])
  unfold density
  apply (le_div_iff₀ (by positivity : 0 < 2*π)).mpr
  linarith [pi_lt_four]

theorem inner_cont : Continuous (fun x : ℝ => ∫ y in (-1 : ℝ)..1, density x y) := by
  have sep : ∀ x y, density x y = (exp (-x^2/2)/(2*π)) * exp (-y^2/2) := by
    intro x y
    unfold density
    rw [show -(x^2+y^2)/2 = -x^2/2 + -y^2/2 by ring, exp_add]
    ring
  simp_rw [sep, intervalIntegral.integral_const_mul]
  exact (show Continuous (fun x : ℝ => exp (-x^2/2)/(2*π)) by fun_prop).mul continuous_const

theorem mass_lb : 1/6 ≤ mass := by
  have step (f : ℝ → ℝ) (c : ℝ) (hf : Continuous f)
      (h : ∀ x ∈ Set.Icc (-1 : ℝ) 1, c ≤ f x) :
      2*c ≤ ∫ x in (-1 : ℝ)..1, f x := by
    have h' := intervalIntegral.integral_mono_on (μ := MeasureTheory.volume)
      (by norm_num : (-1 : ℝ) ≤ 1) (intervalIntegrable_const (c := c))
      (hf.intervalIntegrable _ _) h
    rw [intervalIntegral.integral_const, smul_eq_mul, show (1 : ℝ)- -1 = 2 by norm_num] at h'
    exact h'
  unfold mass
  rw [show (1:ℝ)/6 = 2*(2*(1/24)) by norm_num]
  apply step _ _ inner_cont
  intro x hx
  exact step (density x) _ (by unfold density; fun_prop) (fun _ hy => density_lb hx hy)

def g (x : ℝ) := x^2/(1+x^2)
def weight (x y : ℝ) := g y * g (y-x)
def pixel (h : ℝ) := sig (tr h) * weight 0 1 * mass

theorem pixel_gap : |pixel 1 - pixel 3| = mass / 2 := by
  unfold pixel
  rw [traces.1, traces.2, show weight 0 1 = 1/4 by norm_num [weight,g]]
  rw [abs_of_nonneg] <;> linarith [mass_lb]

-- Both supports consist of (0,1). Direct matching is optimal at zero cost.
def singleCost (b d b' d' : ℝ) := max |b-b'| |d-d'|
theorem counterexample (C : ℝ) :
    ¬ |pixel 1 - pixel 3| ≤ C * singleCost 0 1 0 1 := by
  rw [pixel_gap]
  norm_num [singleCost]
  linarith [mass_lb]

-- Scaled signatures. Matching augmented triples has cost at most 2/10000.
theorem augmented (C d : ℝ) (hc : 0 ≤ C) (hc' : C ≤ 7) (hd : d ≤ 2/10000) :
    (9/10000)*C*d < |pixel 1 / 10000 - pixel 3 / 10000| := by
  rw [← sub_div, abs_div, pixel_gap, abs_of_pos (by norm_num : (0:ℝ) < 10000)]
  have h := mul_le_mul_of_nonneg_left hd hc
  linarith [mass_lb]

-- Witness weight is bounded, vanishes on both possible deletion lines.
theorem g_bounds (x : ℝ) : 0 ≤ g x ∧ g x ≤ 1 := by
  unfold g
  refine ⟨by positivity, ?_⟩
  exact (div_le_one (by positivity)).mpr (by linarith)

theorem weight_bounds (x y : ℝ) :
    0 ≤ weight x y ∧ weight x y ≤ 1 ∧ weight x 0 = 0 ∧ weight x x = 0 := by
  refine ⟨mul_nonneg (g_bounds y).1 (g_bounds _).1, ?_, ?_, ?_⟩
  · simpa [weight] using mul_le_mul (g_bounds y).2 (g_bounds (y-x)).2 (g_bounds _).1 zero_le_one
  · simp [weight,g]
  · simp [weight,g]

theorem g_lip (x y : ℝ) : |g x - g y| ≤ |x-y| := by
  have h : |x+y| ≤ (1+x^2)*(1+y^2) := by
    rw [abs_le]
    constructor <;> nlinarith [sq_nonneg (x-1/2),sq_nonneg (x+1/2),
      sq_nonneg (y-1/2),sq_nonneg (y+1/2), mul_nonneg (sq_nonneg x) (sq_nonneg y)]
  have e : g x - g y = (x-y)*(x+y)/((1+x^2)*(1+y^2)) := by
    unfold g
    field_simp
    ring
  rw [e,abs_div,abs_mul,abs_of_pos (by positivity : 0 < (1+x^2)*(1+y^2))]
  exact (div_le_iff₀ (by positivity)).mpr (mul_le_mul_of_nonneg_left h (abs_nonneg _))

-- Scalar estimate used in both the Lipschitz test and the repair.
theorem split (a b u v : ℝ) :
    |a*u-b*v| ≤ |a| * |u-v| + |a-b| * |v| := by
  rw [← abs_mul,← abs_mul]
  convert abs_add_le (a*(u-v)) ((a-b)*v) using 2
  ring

theorem weight_lip (x y z w : ℝ) :
    |weight x y - weight z w| ≤ |x-z| + 2*|y-w| := by
  have h : |(y-x)-(w-z)| ≤ |y-w|+|x-z| := by
    rw [show (y-x)-(w-z) = (y-w)-(x-z) by ring]
    exact abs_sub _ _
  apply (split (g y) (g w) (g (y-x)) (g (w-z))).trans
  rw [abs_of_nonneg (g_bounds y).1, abs_of_nonneg (g_bounds (w-z)).1]
  have l := mul_le_mul (g_bounds y).2 ((g_lip (y-x) (w-z)).trans h)
    (abs_nonneg _) zero_le_one
  have r := mul_le_mul (g_lip y w) (g_bounds (w-z)).2 (g_bounds _).1 (abs_nonneg _)
  linarith

theorem euclidean (x y z w : ℝ) :
    |weight x y - weight z w|^2 ≤ 5*((x-z)^2+(y-w)^2) := by
  have h := pow_le_pow_left₀ (abs_nonneg _) (weight_lip x y z w) 2
  nlinarith [sq_abs (x-z),sq_abs (y-w),sq_nonneg (2*|x-z|-|y-w|)]

theorem constant_bound : √5 * √5 + √(10/π) ≤ 7 := by
  rw [Real.mul_self_sqrt (by norm_num)]
  have hp : 10/π ≤ 2^2 := (div_le_iff₀ Real.pi_pos).mpr (by linarith [Real.pi_gt_three])
  linarith [(Real.sqrt_le_iff.mpr ⟨(by norm_num : (0:ℝ) ≤ 2),hp⟩)]

-- A finite matching indexes the rows. Each row is an unscaled pixel vector.
-- On a missing side use zero. No support-only metric is assumed.
theorem corrected {I P : Type} [Fintype I] [Fintype P]
    (a b : I → ℝ) (U V : I → P → ℝ) (d : I → ℝ) (M L F : ℝ)
    (hM : 0 ≤ M) (ha : ∀ i, |a i| ≤ M)
    (hL : ∀ i, ∑ p, |U i p - V i p| ≤ L * d i)
    (hF : ∀ i, ∑ p, |V i p| ≤ F) :
    ∑ p, |(∑ i, a i * U i p) - ∑ i, b i * V i p| ≤
      M * L * (∑ i, d i) + F * (∑ i, |a i - b i|) := by
  calc
    _ ≤ ∑ p, ∑ i, (|a i| * |U i p - V i p| + |a i - b i| * |V i p|) := by
      refine Finset.sum_le_sum fun p _ => ?_
      rw [← Finset.sum_sub_distrib]
      exact (Finset.abs_sum_le_sum_abs _ _).trans
        (Finset.sum_le_sum fun i _ => split _ _ _ _)
    _ = ∑ i, (|a i| * (∑ p, |U i p - V i p|) + |a i - b i| * (∑ p, |V i p|)) := by
      rw [Finset.sum_comm]
      simp only [Finset.sum_add_distrib, Finset.mul_sum]
    _ ≤ ∑ i, (M * L * d i + F * |a i - b i|) := by
      refine Finset.sum_le_sum fun i _ => ?_
      rw [mul_assoc M, mul_comm F]
      exact add_le_add (mul_le_mul (ha i) (hL i) (Finset.sum_nonneg fun _ _ => abs_nonneg _) hM)
        (mul_le_mul_of_nonneg_left (hF i) (abs_nonneg _))
    _ = _ := by simp only [Finset.sum_add_distrib, Finset.mul_sum]

-- An explicit matching in three coordinates for the scaled signature.
def tripleCost : ℝ :=
  max (singleCost 0 1 0 1) |sig (tr 1)/10000 - sig (tr 3)/10000|

theorem augmented_witness :
    max |sig (tr 1)/10000| |sig (tr 3)/10000| *
      (√5 * √5 + √(10/π)) * tripleCost <
    |pixel 1 / 10000 - pixel 3 / 10000| := by
  have m : max |sig (tr 1)/10000| |sig (tr 3)/10000| = 9/10000 := by
    rw [traces.1, traces.2]
    norm_num [max_def]
  rw [m]
  apply augmented _ _ (by positivity) constant_bound
  unfold tripleCost
  rw [traces.1, traces.2]
  norm_num [singleCost, max_def]

#print axioms initial
#print axioms diskA
#print axioms diskB
#print axioms restrictedB
#print axioms gramB
#print axioms adjoint
#print axioms boundedSig
#print axioms traces
#print axioms weight_bounds
#print axioms euclidean
#print axioms augmented_witness
#print axioms counterexample
#print axioms augmented
#print axioms corrected
end Gero
end
