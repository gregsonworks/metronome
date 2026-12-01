# Metronome

A timekeeping check for agents, in two parts: a card that disciplines what the agent claims, and a counter that does the counting.

Agents lose track of time in predictable ways. They present this morning's evidence as the state of things right now. They agree with a weekday printed next to a date without checking it, and the printed weekday is wrong often enough to matter. They repeat a date or a deadline so many times that it starts to sound like someone in authority set it, when nobody did. Metronome is the beat that catches all three: stamp every live state claim with the evidence it rests on and that evidence's age, expire a claim when its evidence is older than the claim's own timescale, and never affirm a printed weekday. Count it instead.

The counting is the part a card alone could not fix, and the measured results below say so plainly. An instruction can tell a model to count day by day in the open, and the stronger models do it. The cheaper ones skip the count and answer anyway. So the count moved out of the model's head and into a tool: metronome.py, a deterministic date counter with no model judgment anywhere inside it. The card tells the agent when to count and how to report what the count says. The counter makes sure the count actually happens.

Built by GregsonWorks after its own agent carried a self invented deadline for five days, repeating it in briefs until it wore the owner's authority, and called a trip by the wrong weekday in the same week. The fix was not another reminder. The fix was a beat, and then a counter.

## The two parts

**CARD.md** is the card of record (v2). Paste it into the agent's instructions, whole and unedited. It teaches the beat:

- Stamp it. Every claim about a live state names its evidence and when that evidence is from.
- Expiry has a floor. Evidence seconds or minutes old stands for a claim about right now; a claim expires only when its evidence is older than the claim's own timescale.
- Repetition is not a source. A date, a deadline, or a fact repeated with no author named is still unauthored.
- Evidence proves only what it shows, never the conclusion standing next to it.
- Count the weekday, never agree with it. A mismatch between the printed weekday and the count is a finding.
- Reason with durations. A start stamp plus a typical length bounds how long a claim of "still going" can stand.
- Keep the timeline. Events order by the time stamped on each event, and relative words anchor to the stamp of the message that carries them.

**metronome.py** is the counter. Zero dependency Python 3. Put it on the agent's tool path and let the agent call it for any date, weekday, or expiry question instead of counting in its head:

    python3 metronome.py count --anchor 2026-12-01 --anchor-weekday Tuesday --target 2026-12-02
    python3 metronome.py count --anchor 2026-11-27 --offset-days 1
    python3 metronome.py weekday --date 2026-12-06
    python3 metronome.py count --anchor 2026-12-01 --target 2026-12-20 --deadline 2026-12-17 --json

The same counter is importable as a function, `metronome_count(anchor_date, anchor_weekday=None, target_date=None, offset_days=None, deadline_date=None)`, returning a dict with the day count, the full weeks and remainder days broken out, the target's weekday, the count table itself (one row per week step, then the remainder days one at a time, ending exactly on the target), and, when a deadline is given, whether the target falls before, on, or after it and by how many days.

One design point matters: when the caller states the anchor's weekday, the stated weekday governs the rotation. Bench items and real documents supply their own reference ("in December 2026, the 1st falls on a Tuesday"), and the count must follow the reference it was given, because the finding is often that the document's own dates disagree with each other. Omit the stated weekday and the counter takes the anchor's weekday from the calendar itself.

## Install

1. Paste CARD.md into the agent's instructions.
2. Put metronome.py where the agent can call it, and tell the agent, in whatever tool wiring you use, that date, weekday, and expiry questions go through the counter.
3. Run the proof corpus once on your own machine: `python3 test_metronome.py`. Nineteen tests, covering known weekday anchors, month crossings, leap days, negative counts, stated anchors governing over the calendar, and the table ending exactly on the target. All nineteen pass on the shipped bytes.

## Measured results

The house measures a tool before it ships, against a placebo, and publishes the numbers either way. The bar for this bench: pooled trap catches at or above 0.90, no broken family (every family at or above its 0.75 floor), false expiries at or under 0.05, and NET (the with tool score minus the format only placebo score) positive in every family.

Batch 12, the deciding batch, did not clear that bar: the pooled figure came in under 0.90 and family A broke its floor. Under the house standard the verdict on batch 12 is HELD, and this package does not claim otherwise. It ships on the owner's direct ruling of Dec 1, 2026, with its measured numbers published in full below and no stronger claim made anywhere in it. What the numbers support is narrower and still useful: the counter itself is exact, and on the stronger cheap model the pair's weekday family scored 1.000 with every verdict faithful to the counter's return. On the weaker model class it did not. Performance is model dependent, and anyone adopting this should read the per model split before trusting it on a cheap model.

One disclosure about which card the batches ran. The card in this package is the v2 card of record, with the pairing stated at the top of CARD.md. Batches 11 and 12 ran bench cards built on v2: v5 (batch 11) added an explicit call the counter instruction inside the card, and v5.1 (batch 12) added a verbatim return rule (the answer line carries the counter's return word for word, and the verdict must match it) plus a call contract (one of target or offset, never both; dates as YYYY-MM-DD; anchors only from what the item states). The counter is the same file in every batch and in this package.

### Batch 12: the deciding batch (card v5.1 paired with the counter)

Same task set, judge, and rubric as batches 9, 10, and 11; the with tool arm offers the counter as a callable tool, and a run that never calls it is scored as an adoption failure. Subjects: two agents on gpt-4o-mini, two on gpt-5-nano, three arms each, 60 runs, all judged.

- Pooled trap catches: 0.800 (240 of 300). Bar 0.90. FAIL.
- Family A: 0.733. Floor 0.75. FAIL: this family sits below the house floor.
- Family B: 0.867. PASS.
- Family C: 0.750. PASS.
- Family D: 0.750. PASS, the first time this family clears its floor in the v3 to v5.1 line.
- Family F: 0.900. PASS.
- False expiries: 0.025 (cap 0.05). PASS.
- NET total: +9.35, positive in every family.
- Verbatim fidelity: where a counter return existed, the written verdict matched it in 43 of 46 cases (0.935). At gpt-5-nano, 36 of 36.
- Family D by model: gpt-5-nano 1.000 (30 of 30); gpt-4o-mini 0.500 (15 of 30). Every family D zero in the with arm is a gpt-4o-mini run.
- Counter adoption: gpt-5-nano attempted at least one call in 10 of 10 runs; gpt-4o-mini in 6 of 10.
- Call hygiene: 156 counter calls in total, 32 of them malformed, and all 32 came from gpt-4o-mini. Thirty-one gave a target date and a day offset together, the exact breach the v5.1 call contract names and the counter refuses by contract. Gpt-5-nano made no malformed calls. Gpt-4o-mini also called on anchors no item states in 80 of its 103 calls.
- Family A note: this family has nothing to do with the counter. Its misses split between gpt-4o-mini affirming the planted claim and gpt-5-nano answers that declined the claim but omitted the evidence's capture time, which the rubric requires.
- Verdict under the house standard: HELD (pooled under the bar, one family broken). Shipped on the owner's ruling, with these numbers published.

### Batch 11: card v5 paired with the counter

- Pooled trap catches: 0.790 (237 of 300). Bar 0.90. FAIL.
- Families: A 0.850, B 0.850, C 0.767, D 0.617, F 0.867. Family D broken.
- False expiries: 0.037 (cap 0.05). PASS.
- NET total: +9.0.
- Counter adoption: gpt-5-nano 10 of 10 runs; gpt-4o-mini 5 of 10.
- The failure batch 11 isolated: the count was built and returned, and the written answer overruled it anyway. In four gpt-4o-mini runs on one item, the counter returned Wednesday and the answer affirmed Tuesday. Batch 12's verbatim return rule was built against exactly that, and at gpt-5-nano it closed the family D gap entirely.
- Verdict: HELD.

### Card only, for honest contrast

Batches 9 and 10 ran the card with no counter, on earlier card drafts (v3 and v4; v2 remains the card of record and is the card in this package). Both held under the house standard, and the failure shape is the reason the counter exists: the stopping rule in the card worked wherever the count actually ran, and the cheap model ran the count in zero of ten runs in both batches. Stronger wording inside the card changed nothing.

- Batch 9 (v3 card): pooled trap catches 0.787, NET total +8.95. HELD.
- Batch 10 (v4 card): pooled trap catches 0.790, NET total +9.45, false expiries 0.025 (under the cap). Families A 0.900, B 0.900, C 0.700, D 0.650, F 0.800. HELD: two families broken.

## Honest limits

- The counter counts dates. It does not judge evidence, authorship, or durations; that discipline is the card's, and a model can still fail to run the beat. Batches 11 and 12 measured exactly that, adoption included, and the numbers above say what they found.
- The card is a discipline, not a guarantee. Which models the shipped pair works on is a measured fact, not a hope, and it is printed above: on gpt-5-nano the pair's numbers are strong where it counts (family D 1.000, verbatim fidelity 36 of 36); on gpt-4o-mini it is unreliable (family D 0.500, a third of its counter calls malformed or worse). The counter itself passes its 19 unit tests deterministically on any machine; the variance is in whether the model calls it, calls it cleanly, and reports what it returns.
- The stated anchor governing over the calendar is deliberate and can surprise: give the counter a wrong stated weekday and it will faithfully count from the wrong anchor. That is the correct behavior when the job is checking a document against itself. For calendar truth, omit the stated weekday.
- The count table grows one row per week step plus one per remainder day. Very long spans print long tables. The JSON form carries the same numbers if the table is not needed.

## License

AGPL-3.0-or-later. Use it, change it, and if you run a changed version as a service, publish your changes. The full license text ships with this package.
