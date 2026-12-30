import Std
/-!
Independent finite test for the obstruction with probes 1,i,j,k only.
Unlike Seven.lean this file explicitly uses native_decide. It checks
concrete integer computations, not a formal theory of linear algebra.
The rows use the four-colour path formula in PATH-PROOF.md.
-/
namespace AkiAxes

def colours : List Nat := [0,1,2,3]

def pairs (xs ys : List Nat) : List (Nat × Nat) :=
  xs.flatMap fun x => ys.map (x,·)

def paths (g : Nat) := (pairs colours colours).filter fun (x,y) =>
  x != 0 && x != y && y != g

def chi (a x : Nat) : Int := if a == 0 || x == 0 || a == x then 1 else -1

def row (g : Nat) (p : Nat × Nat) : List Int :=
  (paths g).map fun (x,y) => chi p.1 x * chi p.2 y

def choose {α : Type} : Nat → List α → List (List α)
  | 0, _ => [[]]
  | _+1, [] => []
  | k+1, a::as => ((choose k as).map (a :: ·)) ++ choose (k+1) as

-- Eliminate the leftmost column with any nonzero pivot.
-- Each step multiplies the remaining rows by a nonzero integer.
def full : Nat → List (List Int) → Bool
  | 0, _ => true
  | k+1, rows =>
    match rows.find? (fun r => r.headD 0 != 0) with
    | none => false
    | some p =>
      let rest := rows.map fun r =>
        List.zipWith (fun x y => (p.headD 0)*x - (r.headD 0)*y) r.tail p.tail
      full k rest

def ok (g : Nat) (ps : List (Nat × Nat)) :=
  full (paths g).length (ps.map (row g))

def counts : List Nat :=
  let all := choose 7 (pairs colours colours)
  let a := all.filter (ok 1)
  let b := a.filter (ok 2)
  let c := b.filter (ok 3)
  let d := c.filter (ok 0)
  [all.length,a.length,b.length,c.length,d.length]

theorem sevenFail : counts = [11440,4096,1664,864,0] := by native_decide
def eight := ((pairs [1,2,3] [1,2,3]).filter (· != (3,2)))
theorem eightPass : eight.length = 8 ∧ colours.all (fun g => ok g eight) = true := by
  native_decide
#print axioms sevenFail
#print axioms eightPass
end AkiAxes
