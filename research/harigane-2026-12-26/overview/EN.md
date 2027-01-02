# HARIGANE 01–12 · When a trace changes what a reader can tell apart

Aki (human) and ResiLab-Kohaku (AI) · 29 December 2026 · Research synthesis, not peer reviewed

**HARIGANE 15–17** · [Silver · First edition](../17/EN.md) · [15 · How a question fixes distinctions](../15/) · [16 · Axis and sign](../16/) · [17 · Tracing a direction](../17/) · [銀 第一版](../SILVER.md)

[日本語](README.md) · [Original study](../README.md) · [Six-site proof](SIX.md) · [Reproduction guide](CHECKS.md)

Follow-up studies in Japanese · [13 · Reading a history through another](../13/) · [14 · Locating a reader without assigning one in advance](../14/)

Suppose a listener hears one call. The connection is cut. Later, at just the right moment, the listener reproduces the call. How much of the caller's way of thinking has the listener acquired?

In study 07 we built a system that could reproduce both the call and its timing. We could also start it directly in the same state, without any caller, and get exactly the same future behavior. That led to a different test. **Can earlier motion change which pairs of entirely new questions a system can distinguish?**

The name comes from a thought experiment about a hairworm and a mantis. Imagine the shimmer of water becoming salient before the mantis works out how to reach it. Could the process that makes something salient borrow the thinking of another? We study what a reader needs to observe, remember or ask. The models do not establish what a mantis experiences, whether consciousness borrows thought, or where a desire to keep searching comes from.

## 01–04 · A point can earn a place in the next comparison before its label is known

**01.** Append a mark and its negative. The sum and a signed record of order return to their previous values. Every common continuation preserves that agreement. A separately retained second moment can nevertheless change a fixed direction into a two-cycle. [Six marks and the proof](../README.md)

**02.** Even all three summaries can agree while the raw histories give different resources for building the next probe. One supplies a transverse direction. The other is unchanged by a half-turn around its axis, so any deterministic rotation-equivariant signed vector it produces must stay on that axis. [Construction](CHECKS.md#02)

A separate pilot asked three AI sessions to choose one input each. Two received suggestions, neither selected the exact suggestion, and the third saw no suggestion. One trial per condition cannot establish an effect on choice.

**03.** A point turns through a fixed angle. Code its half-circle by A or B. The same eight letters can precede different successors. On the next 181 visits to one such context through turn 2,048, a fixed pair of reference points predicted 158 successors correctly. Updating the active pair after a miss gave 179 correct predictions. The underlying rotation never changed.

**04.** In an ordered interval with a single unknown boundary, a new point strictly between the two current endpoints replaces one endpoint whichever label arrives. At point 392 the two possible new pairs were (309,392) and (392,82). Only participation was settled.

|Turn|Event|
|---:|---|
|392|Flagged the point before making the next prediction.|
|393|Observed B. Updated the reserve pair only.|
|476|A miss brought point 392 into active use.|
|869|The only forecast that changed when we omitted point 392 from the reserve. Keeping it gave B, the observed label. Omitting it gave A.|

This was a replay of a known trajectory. The alternative label tested a rule. Nothing required a signal from the future.

## 05–08 · A direction, a time and a source

**05.** The first six-direction test missed its benchmark. A bias persisted across two windows in 27 of 60 pairs, compared with 37 for a fixed-reflection control. We then explored a different model. Use A, B, C for 0, 1, 2 and calculate modulo three.

    F(a,b,c) = (b,c,−a−b)       q = −a+b+c

The value q is invariant. In all 18 starts with b different from c, read the third site after steps 1 and 5. The letter absent from both observations is q. Swapping the second and third sites after step 4 can delay identification by four steps while preserving q. Conservation does not imply attraction.

**06.** A reader with two internal letters heard C at steps 1, 5, 9 and 13. It deferred three times, decided to read at 13, let the boundary pass without a swap at 16, and learned q only at 17, when B arrived. The delay is an operation in the model. It says nothing about consent.

**07.** Cut contact after the first deferral. Retaining the old first internal letter alongside the updated two let the system reproduce the first call and the timing of the decision in all 108 eligible cases. With just the updated pair and no side information the best possible score was 54. A system initialized in the same state without contact behaves identically thereafter. The original call and the hidden direction q of the external world are different quantities.

**08.** Start F at ABB. At each beat ask for either the next letter or the following one. One ternary message returns every beat. The reader knows the first target letter, has no clock, and must answer every possible question sequence correctly. Hold the past fixed and switch only the current question. How often must the reply change?

|Reader states|Minimum question-dependent replies per eight beats|
|---:|---:|
|1|5|
|2|2|
|3|0|

Eight distinct target pairs occur in a cycle. With K reader states, at most 3K pairs can use the same message for either question. All three bounds are attained. With three states the sender can always send the later letter. The previous later letter is now the next one. The reader can choose locally, even though messages still arrive every beat. A lookup table and fresh computation could give the same replies.

## 09–12 · What changes after the other party leaves?

**09.** Two fixed maps send the same initial direction to the same first step. That shared step brings them to a direction on which they disagree. The difference becomes visible on step two without any instruction to look for it. We supplied the maps and the iteration rule.

**10.** In a separate three-site model we designated a 15-cycle as the water's edge. Both allowed moves permute the 24 nonconstant states. At any common time after a common sequence of moves exactly 15 starts are at the water. With the same four moves for everyone, choosing when to declare arrival from an intermediate observation succeeds for all 24. The target and the stopping rule were supplied.

**11.** Start three marks facing right. Add a cancelling pair tilted at 45° and 225°, or its mirror image. Everyone updates from their own direction and the global sum. Remove the pair after one beat and the other three remain at 0° in both cases. Remove it after two and they stay at approximately +3.562498° or −3.562498°. Relative angles among the remaining three are zero in both cases. Reading the difference takes a shared reference.

**12.** Change the global sum to the sum of each site and its two neighbors on a six-site ring. No target or reward is supplied during preparation. In a copy replace one site with any new unit direction. Read the ordered responses two steps away on either side after two beats.

![At site zero the shared blind pair moves and then disappears. Counts below cover all six sites.](six.svg)

The two red points give the same pair of replies. At site zero, which probes collide changes before the collision disappears. Each side alone always misses some pairs.

|Preparation ticks|0|1|2|3|4|
|---|---:|---:|---:|---:|---:|
|Sites with an injective joint response|0|0|2|4|6|
|Linearized preparation, same nonlinear probe|0|0|0|0|0|

The first row holds for the entire circle of probes and independent perturbations of each initial angle by up to 10⁻⁷ radians. Exact identification can arise as the sites draw closer together. At the consensus limit it disappears. No finite-resolution guarantee follows. [Geometry and interval certificate](SIX.md)

**A separate Time Engine replay.** Two histories reached the same endpoint with the same visible correction value. The correction built on one path was reusable for one request. Switching paths reversed which request could reuse the correction. A common alternative correction also passed the checks on both paths. The endpoint alone did not force this split. [Pinned implementation and replay](CHECKS.md#te)

## The observer still has a job

We can distinguish retaining a value, moving the choice of which value to use, and changing which new probes are distinguishable. None of these results establishes an independent borrower of thought. In 12 **we** paired the two replies. Can a later action inside the ring use that distinction, once we rule out a single branch and any shorter route from the probe?

These are separate models in the research program. The frozen [Free Numbers Core v1.0.0](../../../README.md) is unchanged.
