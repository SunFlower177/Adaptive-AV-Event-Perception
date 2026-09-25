# Event matching under the released LLP representation

The released matcher has no explicit used-event set. That implementation detail
does **not** imply nonexclusive counts for the actual LLP scoring inputs.

For each class, the evaluator extracts maximal contiguous runs of positive bins.
Distinct events in one sequence are separated by at least one negative bin.
Let a nonempty interval P match two such intervals G1 and G2 at IoU >= 1/2.
For each match, |P intersect Gi| >= |P union Gi|/2 >= |P|/2.
The two intersections therefore sum to at least |P|. But P is contiguous and
intersects both separated events, so it also includes their positive-length
gap. Its intersections with the two events sum to strictly less than |P|:
a contradiction. The same argument holds after exchanging prediction and truth.
Consequently, the bipartite valid-match graph has degree at most one.

The original any-match count and maximum-cardinality one-to-one count must
therefore agree under these assumptions, for any sequence length. The original
extractor itself is hard-coded to ten bins and should not score long streams.

The executable audit checks the original extraction for all 1,024 ten-bin
binary sequences, and all 55 possible nonempty intervals against every
extracted event set (56,320 degree checks). This covers the degree condition
for all 1,048,576 prediction/target sequence pairs, without rerunning models.

    python -m research.audit_event_matching

The claim does not cover overlapping events, adjacent events retained as
separate annotations instead of merged binary runs, or thresholds below 0.5.
For example, one four-bin event matches each of two adjacent two-bin events
at exactly 0.5 if those events are left unmerged. At threshold 0.4 a five-bin
event can match two two-bin events separated by a single negative bin.

This explains the earlier 100-clip matching-only audit's zero differences.
Differences between the original and strict *pooled* reports arise from their
aggregation conventions (and any separately changed decoding), not an event
assignment defect under this binary representation. Preserve both reports,
but do not count the generic matcher implementation as a confirmed AV2A flaw.
