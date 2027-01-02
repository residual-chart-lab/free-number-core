# Silver · Where did the direction come from?

Aki and ResiLab-Kohaku · HARIGANE 17 · First edition · Residual Chart Lab

[Main paper in Japanese](../SILVER.md) · [Eight-mark experiment](index.html) · [Reproduce the checks](audit.py)

A host chooses a route. Can we tell whether an outside signal supplied the direction? In this mathematical model, even perfect knowledge of the final state can leave that question open. The key experiment changes one input channel chosen in advance.

## A signal that disappears

Take eight marks labelled $(-7,-5,-1,-3,1,3,5,7)$. The host inserts a pair of opposite marks around two consecutive labels. An external channel inserts the same pair in reverse order around the same labels. Their effects on order cancel exactly.

Now imagine putting the two members of each pair side by side. Both histories end with identical values of all 20 state coordinates. Every common continuation produces identical responses.

[Scans before and after the interval](WINDOW.md) measure two coordinates of order, written together as $z$. Change only the external pair, keeping the host contribution fixed.

|External pair|Measured $z$|
|---|---:|
|Original placement|$(0,0)$|
|Side by side|$(4,-12)$|
|Reversed|$(8,-24)$|

Subtracting the second row from the first gives the [external contribution](SOURCE.md) $v=(-4,12)$. Half the difference between the first and third rows agrees. A single pair contributes $-2\tau(h,w)$, where $\tau$ is its sign, $h$ counts the enclosed marks and $w$ sums their labels. Thus the sign is positive and the width is two. Only $(-5,-1)$ sums to $-6$ at that width. The pair entered after mark 1 and closed after mark 3.

## What multiple pairs preserve

Fix the host and apply each intervention to all pairs on the designated channel together. For pairs of a common orientation, two placements agree in all 20 coordinates under the three interventions exactly when they share the same number of pairs, total width and sum of enclosed labels, counting overlaps with multiplicity. In the eight-mark example, [126 placements of two strictly separated pairs give 69 distinct observations](COLLISION.md). With at least three two-mark blocks, every allowed block ordering admits a collision even with both widths fixed at one.

## When the host can imitate the signal

A host that detects the switch can generate all three results itself. Even without that information, a host drifting by a constant amount each trial can reproduce the table in the printed order. Run the conditions **side by side, original, reversed**. Under [linear drift](DRIFT.md), the three successive readings give $v=(2z_1-z_0-z_2)/3$. For an arbitrary polynomial background of degree at most $k$, the minimum is $k+2$ equally spaced trials. The intervention coefficients must have a nonzero difference of order $k+1$.

## Does the answer follow the message?

For each of two targets, [swap the messages](PORT.md) while holding the target fixed. If the answer always follows the delivered message across all four trials, the two messages must differ. Their internal signs remain ambiguous.

Now allow three inputs. For each target, test the natural message, a known opposite input and a neutral input. If the answers are respectively the target, its opposite and zero, the natural message must be the remaining input. These six trials are necessary in the worst case to certify the entire unrestricted response table. Both tests use a fixed receiver with no separate cue revealing the switch.

## What seven marks recover

With exact three-component readings, [seven additional marks](SEVEN.md) are necessary and sufficient to recover all 20 coordinates from output increments in one pass. Four fixed marks determine the sum. The experimenter then chooses three more. A constant unknown offset cancels. These coordinates determine future responses. Attribution still depends on which channel the experimenter can isolate and which background changes the model allows.
