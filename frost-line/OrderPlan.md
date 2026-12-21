# Does a feasible frost blend admit a simple time course?

The [full-record test](FloorResults.md) lets each visit choose its own point on a line. Reordering entire rows has no effect on that test. A forward process has an additional constraint if the blend fraction must rise over time, or rise and then fall. We have seen the earlier measurements and fits. This is a retrospective check fixed before computing the order constraints.

## Available evidence

Use the six version 1 tables of [Spadaccia et al. (2023)](https://doi.org/10.5281/zenodo.7681502), CC BY 4.0, unchanged. Retain every time record, file identity and reported spread. The [associated study](https://doi.org/10.1016/j.icarus.2023.115503) includes frost thickness and morphology measurements. The columns of these six files supply observation time, temperature and its spread, and three bands of reflectance and polarization with their spreads. There is no thickness column, local surface correspondence or recorded interventions. We therefore test ordering restrictions on the **reported means** only. No inferred amount, timing of a phase change, physical reversibility or weather-order effect.

## Fixed comparisons

Use the same floor rule of max(reported SD, e) in reflectance units and the same unbounded choice of line endpoints within each file. Test each file at its first accepted grid value for that rule, taken directly from [the archived table](floors.txt), and separately at the common absolute floor 0.02. The first allowance examines what the existing fit permits and cannot be treated as an unseen evaluation. The second is a sensitivity test above all six thresholds, without calibration or visibility interpretation. Do not adjust either.

1. Recheck the free solution. Look for a pair of visits with strict separation in the same direction in every band. If there is none, mark the analysis unresolved for that file and allowance. If present, it forces all slopes to have one sign up to overall reversal. Orient the line so that each component increases. Call its coordinate the blend fraction after rescaling.
2. Test a nondecreasing and a nonincreasing fraction in acquisition order. Then test a nondecreasing followed by a nonincreasing fraction (one peak) and its reverse (one valley), separately at every interior visit as the nominated turn. Flat segments and multiple compatible turn labels are allowed. Count all compatible labels, without choosing a preferred turn or inferring a unique event. Keep both monotone comparisons separate.
3. Test a fraction nondecreasing or nonincreasing in the reported mean temperature. Equal reported temperatures require equal fractions. Count distinct temperatures per file and state when an arbitrary lookup would be vacuous. This ignores temperature uncertainty and tests a restricted mapping of the reported means. Failure of monotonicity cannot establish physical memory.
4. Reuse each order without a shared line, allowing three independent monotone coordinates with the same turn. Separate failure in even one band from failure of a joint fit across compatible bands. Report all cases at both allowances including negatives. Compare counts by file, without inference across records.

## Validity checks

For each requested order, propagate lower bounds to successors and upper bounds to predecessors. A contradiction in any band rules out independent fitting. Otherwise apply the archived exact line test to the tightened boxes. Justify why a feasible line through those boxes admits a common ordered choice in the original intervals. Verify the witness directly and verify failures by independent cycle inequalities and elimination, or an incompatible pair of interval endpoints. Independently calculate each bound by enumerating comparable pairs. Check every label under time reversal, both temperature orders including ties, and containment of accepted turns and decisions as the allowance increases. Use manufactured sequences including a plateau, equal temperatures, strict separation failure, and feasible separate bands with no shared line. Stop interpretation if these checks disagree.

Distribute original code and derived counts only. The observations are laboratory aggregates on regolith analogues. They are neither an engine performance test nor evidence of a temporal mechanism on a natural pond.
