import Std
/-!
The length-three part of the real-quaternion trial theorem.
An integer matrix identity, checked on all columns by the Lean kernel.
Input word a b c, output c q b p a. No generated matrix or native decision.
The decoder is scaled by 4 to keep every calculation in the integers.
-/
namespace AkiLadder
set_option maxRecDepth 10000
set_option maxHeartbeats 8000000

structure Q where
  r : Int
  x : Int
  y : Int
  z : Int
deriving DecidableEq, Repr

def zero : Q := ⟨0,0,0,0⟩
def i : Q := ⟨0,1,0,0⟩
def j : Q := ⟨0,0,1,0⟩
def k : Q := ⟨0,0,0,1⟩

instance : Add Q := ⟨fun a b => ⟨a.r+b.r,a.x+b.x,a.y+b.y,a.z+b.z⟩⟩
instance : Neg Q := ⟨fun a => ⟨-a.r,-a.x,-a.y,-a.z⟩⟩
instance : Sub Q := ⟨fun a b => a + -b⟩
instance : Mul Q := ⟨fun a b =>
  ⟨a.r*b.r-a.x*b.x-a.y*b.y-a.z*b.z, a.r*b.x+a.x*b.r+a.y*b.z-a.z*b.y,
   a.r*b.y-a.x*b.z+a.y*b.r+a.z*b.x, a.r*b.z+a.x*b.y-a.y*b.x+a.z*b.r⟩⟩

inductive Axis where | I | J | K
deriving DecidableEq

open Axis
def unit : Axis → Q
  | I => i
  | J => j
  | K => k

structure Data7 where
  ii : Q
  ij : Q
  ik : Q
  ji : Q
  kj : Q
  sk : Q
  js : Q

def measure (a b c : Axis) : Data7 :=
  let f := fun p q : Q => unit c * q * unit b * p * unit a
  ⟨f i i, f i j, f i k, f j i, f k j, f (j+k) k, f j (j+k)⟩

def relation (r : Data7) : Int :=
  r.ii.r + r.ii.x + r.ij.z + r.ik.z + r.ji.y - r.ji.z + r.js.r

-- Two inverse peels. Given the unknown jk and ki slots, compute
-- 4 C_ab by summing F(p,q) (p × a) (q × b) over the nine axis pairs.
def peel (x y z : Q) : Axis → Q
  | I => z*j - y*k
  | J => x*k - z*i
  | K => y*i - x*j

def coeff (r : Data7) (u v : Q) (a b : Axis) : Q :=
  let d := peel r.ii r.ji v a
  let e := peel r.ij (r.js-u) r.kj a
  let f := peel r.ik u (r.sk-u) a
  peel d e f b

def decode4 (r : Data7) : Axis → Axis → Q :=
  let h := fun a b => -(coeff r zero zero a b).r
  let t := h K J
  let z := -(h J I)
  let y := h K I + z
  let u : Q := ⟨t,2*t-h I I,y,z⟩
  let v : Q := ⟨h I K+y,-(h I J)-y+z,t-h J J,-(h J K)⟩
  coeff r u v

theorem parity (a b c : Axis) : relation (measure a b c) = 0 := by
  cases a <;> cases b <;> cases c <;> decide +kernel

-- D M = 4 Id, written as 3 x 3 quaternion entries for each basis word.
def row (f : Axis → Q) := (f I, f J, f K)
def grid (f : Axis → Axis → Q) := (row (f I), row (f J), row (f K))

theorem seven (a b c : Axis) :
    grid (decode4 (measure a b c)) =
    grid (fun x y => if x = a ∧ y = b then
      unit c + unit c + unit c + unit c else zero) := by
  cases a <;> cases b <;> cases c <;> decide +kernel

#print axioms parity
#print axioms seven
end AkiLadder
