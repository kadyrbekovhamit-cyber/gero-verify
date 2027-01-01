import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/- Xamit Kadirbekov and Daniyal Kadirbekov · GERO Mathematics
   arXiv:2512.05463v2, Appendices B.2 and C.2.
   The Boolean flag is true for the rook graph, false for Shrikhande.
   Vertex number k represents (k / 4, k % 4). -/
noncomputable section
namespace Gero.Graph
abbrev V := Fin 16
abbrev Vec := V → ℝ
def edge (rook : Bool) (i j : V) : ℕ :=
  let x := (i.val / 4 + 4 - j.val / 4) % 4
  let y := (i.val % 4 + 4 - j.val % 4) % 4
  if rook then
    if (x = 0 ∧ y ≠ 0) ∨ (x ≠ 0 ∧ y = 0) then 1 else 0
  else
    if (x = 0 ∧ (y = 1 ∨ y = 3)) ∨ (y = 0 ∧ (x = 1 ∨ x = 3)) ∨
      (x = y ∧ (x = 1 ∨ x = 3)) then 1 else 0

set_option maxRecDepth 4096
set_option maxHeartbeats 3000000

theorem sym : ∀ r i j, edge r i j = edge r j i := by decide +kernel
theorem diag : ∀ r i, edge r i i = 0 := by decide +kernel
theorem deg : ∀ r i, (∑ j : V, edge r i j) = 6 := by decide +kernel
theorem common : ∀ r i j, (∑ k : V, edge r i k * edge r k j) =
    (if i = j then 6 else 2) := by decide +kernel

def A (r : Bool) (i j : V) : ℝ := edge r i j
def unit (j : V) : Vec := fun i => if i = j then 1 else 0
def act (r : Bool) (v : Vec) (i : V) := ∑ k, A r i k * v k
def eig (r : Bool) (t : ℝ) (v : Vec) := ∀ i, act r v i = (6-t) * v i
def dot (u v : Vec) := ∑ i, u i * v i

theorem rows (r : Bool) (i : V) : ∑ k, A r i k = 6 := by
  unfold A
  exact_mod_cast deg r i

theorem square (r : Bool) (i j : V) : ∑ k, A r i k * A r k j = 4 * unit j i + 2 := by
  have h : (∑ k, A r i k * A r k j) = ((if i = j then 6 else 2 : ℕ) : ℝ) := by
    unfold A
    simp only [← Nat.cast_mul, ← Nat.cast_sum, common r i j]
  rw [h]
  by_cases h' : i = j <;> norm_num [unit,h']

-- Linear combinations of the three column types I, A and J.
def col (r : Bool) (j : V) (a b c : ℝ) : Vec :=
  fun i => a * unit j i + b * A r i j + c

theorem action (r : Bool) (i j : V) (a b c : ℝ) :
    act r (col r j a b c) i =
    a * A r i j + b * (4 * unit j i + 2) + c * 6 := by
  have u : (∑ k, A r i k * unit j k) = A r i j := by simp [unit]
  have e : ∀ k, A r i k * col r j a b c k =
      a * (A r i k * unit j k) + b * (A r i k * A r k j) + c * A r i k := by
    intro k
    unfold col
    ring
  unfold act
  simp_rw [e, Finset.sum_add_distrib, ← Finset.mul_sum, u, square, rows]

def p0 (r : Bool) (j : V) := col r j 0 0 (1/16)
def p4 (r : Bool) (j : V) := col r j (1/2) (1/4) (-2/16)
def p8 (r : Bool) (j : V) := col r j (1/2) (-1/4) (1/16)

theorem decomp (r : Bool) (j i : V) :
    unit j i = p0 r j i + p4 r j i + p8 r j i := by
  unfold p0 p4 p8 col
  ring

theorem spectrum (r : Bool) (j : V) :
    eig r 0 (p0 r j) ∧ eig r 4 (p4 r j) ∧ eig r 8 (p8 r j) := by
  unfold p0 p4 p8
  refine ⟨?_,?_,?_⟩ <;> intro i <;> rw [action] <;> unfold col <;> ring

theorem adjoint (r : Bool) (u v : Vec) : dot (act r u) v = dot u (act r v) := by
  unfold dot act
  simp only [Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  unfold A
  rw [sym r j i]
  ring

theorem orth {r : Bool} {s t : ℝ} {u v : Vec}
    (hu : eig r s u) (hv : eig r t v) (ne : s ≠ t) : dot u v = 0 := by
  have a : dot (act r u) v = (6-s)*dot u v := by
    unfold dot
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun i _ => by rw [hu i, mul_assoc]
  have b : dot u (act r v) = (6-t)*dot u v := by
    unfold dot
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [hv i]
    ring
  have h : (s-t)*dot u v = 0 := by linarith [adjoint r u v]
  exact (mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr ne)

theorem resolve (r : Bool) (j : V) (v : Vec) :
    v j = dot (p0 r j) v + dot (p4 r j) v + dot (p8 r j) v := by
  have e : dot (unit j) v = v j := by simp [dot,unit]
  rw [← e]
  unfold dot
  simp_rw [decomp r j, add_mul, Finset.sum_add_distrib]

-- Characterization of the orthogonal projection of e_j onto the t-eigenspace.
def proj (r : Bool) (j : V) (t : ℝ) (u : Vec) : Prop :=
  eig r t u ∧ ∀ v, eig r t v → dot u v = v j

theorem projections (r : Bool) (j : V) :
    proj r j 0 (p0 r j) ∧ proj r j 4 (p4 r j) ∧ proj r j 8 (p8 r j) := by
  obtain ⟨a,b,c⟩ := spectrum r j
  refine ⟨⟨a,?_⟩,⟨b,?_⟩,⟨c,?_⟩⟩ <;> intro v hv <;> rw [resolve r j v]
  · rw [orth b hv (by norm_num), orth c hv (by norm_num)]; ring
  · rw [orth a hv (by norm_num), orth c hv (by norm_num)]; ring
  · rw [orth a hv (by norm_num), orth b hv (by norm_num)]; ring

theorem only (r : Bool) (t : ℝ) (v : Vec) (h : eig r t v)
    (ht : t ≠ 0) (ht4 : t ≠ 4) (ht8 : t ≠ 8) (j : V) : v j = 0 := by
  obtain ⟨a,b,c⟩ := spectrum r j
  rw [resolve r j v,orth a h ht.symm,orth b h ht4.symm,orth c h ht8.symm]
  ring

theorem lengths (r : Bool) (j : V) :
    dot (p0 r j) (p0 r j) = 1/16 ∧ dot (p4 r j) (p4 r j) = 6/16 ∧
    dot (p8 r j) (p8 r j) = 9/16 := by
  obtain ⟨a,b,c⟩ := projections r j
  rw [a.2 _ a.1,b.2 _ b.1,c.2 _ c.1]
  norm_num [p0,p4,p8,col,unit,A,diag]

def profile (r : Bool) (j : V) (a b c : ℝ) : ℝ :=
  a * Real.sqrt (dot (p0 r j) (p0 r j)) +
  b * Real.sqrt (dot (p4 r j) (p4 r j)) +
  c * Real.sqrt (dot (p8 r j) (p8 r j))

theorem equal_profiles (i j : V) (a b c : ℝ) :
    profile false i a b c = profile true j a b c := by
  obtain ⟨x,y,z⟩ := lengths false i
  obtain ⟨u,v,w⟩ := lengths true j
  unfold profile
  rw [x,y,z,u,v,w]

-- Even discarding the zero mode does not give the proposed unit bound.
-- The reference vector is a unit coordinate vector with l1 norm one.
theorem exceeds_one (r : Bool) (j : V) : 1 < profile r j 0 1 1 := by
  obtain ⟨_,h,k⟩ := lengths r j
  unfold profile
  rw [h,k,zero_mul,zero_add,one_mul,one_mul]
  have a : (1:ℝ)/2 < Real.sqrt (6/16) :=
    (Real.lt_sqrt (by norm_num)).mpr (by norm_num)
  have b : (1:ℝ)/2 < Real.sqrt (9/16) :=
    (Real.lt_sqrt (by norm_num)).mpr (by norm_num)
  linarith

#print axioms exceeds_one
#print axioms projections
#print axioms only
#print axioms equal_profiles
end Gero.Graph
