import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

/- P4. Count the two images of *all* words of arbitrary positive length.
   No input recurrence and no assumed counting formulas.
   The interpretation as a connection rank is proved in the accompanying note. -/
namespace Four
open Finset
set_option maxHeartbeats 12000000
set_option maxRecDepth 4096
abbrev V := Fin 4
def edge (i j : V) : Bool := decide (i.val+1 = j.val ∨ j.val+1 = i.val)
theorem sym (x y : V) : edge x y = edge y x := by
  revert x y
  decide

abbrev W (n : ℕ) := Fin n → V
variable {n : ℕ}
def supp (f : W n) := univ.image f
def adj (f : W n) (i j : Fin n) := edge (f i) (f j)
def code (f : W n) := (adj f, fun i j => decide (f i = f j))
def red (s : Finset V) : Prop :=
  ∀ a ∈ s, ∀ b ∈ s, (∀ c ∈ s, edge a c = edge b c) → a = b
instance (s : Finset V) : Decidable (red s) := by unfold red; infer_instance
def emb (s : Finset V) : Finset (V → V) :=
  univ.filter fun h => (∀ a : V, a ∉ s → h a = 0) ∧
    ∀ a ∈ s, ∀ b ∈ s, (edge (h a) (h b) = edge a b ∧ (h a = h b ↔ a = b))

-- For a word with support s there are exactly #emb s words with its code.
def fiber (f : W n) := univ.filter fun g => code g = code f
theorem mem (f : W n) (i : Fin n) : f i ∈ supp f := mem_image_of_mem f (mem_univ _)
theorem fiberEq (f : W n) : (fiber f).card = (emb (supp f)).card := by
  symm
  apply card_bij (fun h _ => h ∘ f)
  · intro h hh
    have p := (mem_filter.mp hh).2.2
    refine mem_filter.mpr ⟨mem_univ _, Prod.ext ?_ ?_⟩
    · funext i j
      exact (p _ (mem f i) _ (mem f j)).1
    · funext i j
      change decide (h (f i) = h (f j)) = decide (f i = f j)
      simp only [(p _ (mem f i) _ (mem f j)).2]
  · intro h hh k hk he
    funext x
    by_cases hx : x ∈ supp f
    · obtain ⟨i,_,rfl⟩ := mem_image.mp hx
      exact congrFun he i
    · exact ((mem_filter.mp hh).2.1 x hx).trans ((mem_filter.mp hk).2.1 x hx).symm
  · intro g hg
    have he := (mem_filter.mp hg).2
    have E (i j : Fin n) : g i = g j ↔ f i = f j := by
      have u := congrFun (congrFun (congrArg Prod.snd he) i) j
      simpa [code] using u
    have A (i j : Fin n) : edge (g i) (g j) = edge (f i) (f j) :=
      congrFun (congrFun (congrArg Prod.fst he) i) j
    have ex (x : V) (hx : x ∈ supp f) : ∃ i, f i = x := by
      obtain ⟨i,_,hi⟩ := mem_image.mp hx
      exact ⟨i,hi⟩
    let h := fun x => if hx : x ∈ supp f then g (ex x hx).choose else 0
    have key (i : Fin n) : h (f i) = g i := by
      simp only [h,dite_eq_left (mem f i)]
      exact (E _ i).mpr (ex (f i) (mem f i)).choose_spec
    refine ⟨h, mem_filter.mpr ⟨mem_univ _,?_,?_⟩,funext key⟩
    · intro a ha
      simp [h,ha]
    · intro a ha b hb
      obtain ⟨i, rfl⟩ := ex a ha
      obtain ⟨j, rfl⟩ := ex b hb
      rw [key,key]
      exact ⟨A i j,E i j⟩

def units (s : Finset V) : ℤ := if s.card = 1 then 3 else if s.card = 2 then 2 else
  if s.card = 3 then 3 else 6
set_option maxHeartbeats 30000000 in
theorem localCheck : ∀ s : Finset V, s ≠ ∅ → ((emb s).card : ℤ) * units s = 12 := by
  decide +kernel

-- The adjacency alone determines the code precisely on reduced words.
def reduced (f : W n) := ∀ i j, adj f i = adj f j → f i = f j
theorem red_iff (f : W n) : red (supp f) ↔ reduced f := by
  constructor
  · intro h i j he
    apply h _ (mem f i) _ (mem f j)
    intro c hc
    obtain ⟨k,_,rfl⟩ := mem_image.mp hc
    exact congrFun he k
  · intro h a ha b hb he
    obtain ⟨i,_,rfl⟩ := mem_image.mp ha
    obtain ⟨j,_,rfl⟩ := mem_image.mp hb
    exact h i j (funext fun k => he _ (mem f k))

def restore (a : Fin n → Fin n → Bool) := (a, fun i j => decide (a i = a j))
theorem redCode (f : W n) : red (supp f) ↔ code f = restore (adj f) := by
  rw [red_iff]
  constructor
  · intro h
    refine Prod.ext rfl ?_
    funext i j
    have e : f i = f j ↔ adj f i = adj f j := by
      refine ⟨fun eq => ?_, h i j⟩
      funext k
      simp only [adj,eq]
    change decide (f i = f j) = decide (adj f i = adj f j)
    simp only [e]
  · intro he i j hij
    have e := congrFun (congrFun (congrArg Prod.snd he) i) j
    simpa [code,restore,hij] using e

theorem collapse (f : W n) : ∃ g : W n, code g = restore (adj f) := by
  classical
  rcases isEmpty_or_nonempty (Fin n) with h | h
  · exact ⟨f,Prod.ext rfl (by funext i; exact isEmptyElim i)⟩
  let r : Fin n → Fin n := fun i => Function.invFun (adj f) (adj f i)
  have hr (i) : adj f (r i) = adj f i := Function.invFun_eq ⟨i,rfl⟩
  refine ⟨fun i => f (r i), Prod.ext ?_ ?_⟩
  · funext i j
    change edge (f (r i)) (f (r j)) = edge (f i) (f j)
    exact (congrFun (hr i) (r j)).trans ((sym _ _).trans ((congrFun (hr j) i).trans (sym _ _)))
  · funext i j
    have e : f (r i) = f (r j) ↔ adj f i = adj f j := by
      constructor
      · intro h
        refine (hr i).symm.trans (Eq.trans ?_ (hr j))
        funext k
        simp only [adj,h]
      · intro h
        simp [r,h]
    change decide (f (r i) = f (r j)) = decide (adj f i = adj f j)
    simp only [e]

def allowed (b : Bool) (s : Finset V) := b = false ∨ red s
instance (b : Bool) (s : Finset V) : Decidable (allowed b s) := by unfold allowed; infer_instance
def selected (b : Bool) (n : ℕ) := (univ : Finset (W n)).filter fun f => allowed b (supp f)
def count (b : Bool) (n : ℕ) := ((selected b n).image code).card
def classes (n : ℕ) := (univ.image (@code n)).card
def patterns (n : ℕ) := (univ.image (@adj n)).card
theorem count_all : count false n = classes n := by simp [count,classes,selected,allowed]
theorem count_patterns : count true n = patterns n := by
  have eq : (selected true n).image code = (univ.image (@adj n)).image restore := by
    ext z
    constructor
    · intro h
      obtain ⟨f,hf,rfl⟩ := mem_image.mp h
      exact mem_image.mpr ⟨adj f, mem_image_of_mem _ (mem_univ _),
        ((redCode f).mp (by simpa [selected,allowed] using hf)).symm⟩
    · intro h
      obtain ⟨a,ha,rfl⟩ := mem_image.mp h
      obtain ⟨f,_,rfl⟩ := mem_image.mp ha
      obtain ⟨g,hg⟩ := collapse f
      have e : adj g = adj f := congrArg Prod.fst hg
      exact mem_image.mpr ⟨g,mem_filter.mpr ⟨mem_univ _,Or.inr ((redCode g).mpr
        (by rw [e]; exact hg))⟩,hg⟩
  unfold count patterns
  rw [eq,card_image_iff]
  exact fun a _ b _ h => congrArg Prod.fst h

theorem fiberWeight (h : 0 < n) (f : W n) :
    ((fiber f).card : ℤ) * units (supp f) = 12 := by
  rw [fiberEq]
  exact localCheck _ (Finset.Nonempty.ne_empty ⟨_,mem f ⟨0,h⟩⟩)

theorem series (h : 0 < n) (b : Bool) :
    (∑ f : W n, if allowed b (supp f) then units (supp f) else (0:ℤ)) =
      (count b n : ℤ) * 12 := by
  rw [← sum_filter]
  change (∑ f ∈ selected b n, units (supp f)) = _
  rw [← sum_fiberwise_of_maps_to (g := @code n) (t := (selected b n).image code)
    (fun i hi => mem_image_of_mem _ hi)]
  have row (z) (hz : z ∈ (selected b n).image code) :
      (∑ g ∈ selected b n with code g = z, units (supp g)) = 12 := by
    obtain ⟨f,hf,rfl⟩ := mem_image.mp hz
    have H : (selected b n).filter (fun g => code g = code f) = fiber f := by
      ext g
      simp only [selected,fiber,mem_filter,mem_univ,true_and,and_iff_right_iff_imp]
      intro he
      have ha : adj g = adj f := congrArg Prod.fst he
      have h0 := (mem_filter.mp hf).2
      simpa only [allowed,redCode,he,ha] using h0
    rw [H]
    calc
      _ = ∑ _g ∈ fiber f, units (supp f) := by
        refine sum_congr rfl fun g hg => ?_
        have e : fiber g = fiber f := by
          have he := (mem_filter.mp hg).2
          unfold fiber
          simp only [he]
        have a := fiberWeight h g
        rw [e] at a
        have hpos : 0 < (fiber f).card := card_pos.mpr ⟨f,mem_filter.mpr ⟨mem_univ _,rfl⟩⟩
        exact mul_left_cancel₀ (by exact_mod_cast hpos.ne' : ((fiber f).card : ℤ) ≠ 0)
          (a.trans (fiberWeight h f).symm)
      _ = 12 := by rw [sum_const,nsmul_eq_mul]; exact fiberWeight h f
  rw [sum_congr rfl row, sum_const,nsmul_eq_mul]
  rfl

def withinSet (s t : Finset V) : ℤ := if s ⊆ t then 1 else 0
theorem box (t : Finset V) :
    (∑ f : W n, withinSet (supp f) t) = (t.card : ℤ)^n := by
  have hx : (univ.filter fun f : W n => supp f ⊆ t).card = Fintype.card (Fin n → ↥t) := by
    rw [← card_univ]
    symm
    refine card_bij (fun f _ i => (f i).val) ?_ ?_ ?_
    · intro f _
      refine mem_filter.mpr ⟨mem_univ _,?_⟩
      intro a ha
      obtain ⟨i,_,rfl⟩ := mem_image.mp ha
      exact (f i).property
    · intro f _ g _ he
      funext i
      exact Subtype.ext (congrFun he i)
    · intro f hf
      exact ⟨fun i => ⟨f i,(mem_filter.mp hf).2 (mem f i)⟩,mem_univ _,rfl⟩
  unfold withinSet
  rw [← sum_filter, sum_const, hx, Fintype.card_fun]
  simp

-- Exact expansion in indicators of subsets. Checked on the fifteen nonempty supports.
def classesSum (s : Finset V) : ℤ :=
  (6) * withinSet s {0,1,2,3} +
  (-3) * withinSet s {1,2,3} +
  (-3) * withinSet s {0,2,3} +
  (2) * withinSet s {2,3} +
  (-3) * withinSet s {0,1,3} +
  (2) * withinSet s {1,3} +
  (2) * withinSet s {0,3} +
  (-3) * withinSet s {0,1,2} +
  (2) * withinSet s {1,2} +
  (2) * withinSet s {0,2} +
  (2) * withinSet s {0,1}

theorem classesLocal : ∀ s : Finset V, s ≠ ∅ →
    (if allowed false s then units s else (0:ℤ)) = classesSum s := by
  decide +kernel


-- Exact expansion in indicators of subsets. Checked on the fifteen nonempty supports.
def patternsSum (s : Finset V) : ℤ :=
  (6) * withinSet s {0,1,2,3} +
  (-6) * withinSet s {1,2,3} +
  (-3) * withinSet s {0,2,3} +
  (5) * withinSet s {2,3} +
  (-3) * withinSet s {0,1,3} +
  (3) * withinSet s {1,3} +
  (1) * withinSet s {3} +
  (-6) * withinSet s {0,1,2} +
  (8) * withinSet s {1,2} +
  (3) * withinSet s {0,2} +
  (-4) * withinSet s {2} +
  (5) * withinSet s {0,1} +
  (-4) * withinSet s {1} +
  (1) * withinSet s {0}

theorem patternsLocal : ∀ s : Finset V, s ≠ ∅ →
    (if allowed true s then units s else (0:ℤ)) = patternsSum s := by
  decide +kernel


theorem classFormula (h : 0 < n) :
    2 * (classes n : ℤ) = 4^n - 2*3^n + 2*2^n := by
  have s := series h false
  rw [count_all] at s
  have e (f : W n) := classesLocal (supp f)
    (Finset.Nonempty.ne_empty ⟨_,mem f ⟨0,h⟩⟩)
  simp only [e,classesSum,sum_add_distrib,← mul_sum,box] at s
  norm_num [Finset.card_insert_of_notMem] at s
  linarith

theorem patternFormula (h : 0 < n) :
    2 * (patterns n : ℤ) = 4^n - 3*3^n + 4*2^n - 1 := by
  have s := series h true
  rw [count_patterns] at s
  have e (f : W n) := patternsLocal (supp f)
    (Finset.Nonempty.ne_empty ⟨_,mem f ⟨0,h⟩⟩)
  simp only [e,patternsSum,sum_add_distrib,← mul_sum,box] at s
  norm_num [Finset.card_insert_of_notMem] at s
  linarith

theorem gap (h : 0 < n) :
    2 * ((classes n : ℤ) - patterns n) = 3^n - 2*2^n + 1 := by
  linarith [classFormula h,patternFormula h]

theorem atTwenty :
    classes 20 = 546270078063 ∧ patterns 20 = 544527734438 ∧
      classes 20 - patterns 20 = 1742343625 := by
  have hc := classFormula (n:=20) (by decide)
  have hp := patternFormula (n:=20) (by decide)
  rw [show (4:ℤ)^20 - 2*3^20 + 2*2^20 = 1092540156126 by decide] at hc
  rw [show (4:ℤ)^20 - 3*3^20 + 4*2^20 - 1 = 1089055468876 by decide] at hp
  omega
#print axioms classFormula
#print axioms patternFormula
#print axioms gap
#print axioms atTwenty
end Four
