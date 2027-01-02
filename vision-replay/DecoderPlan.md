# O1aj · Can two malformed inputs pass reader agreement?

January 2, 2027. Source review and design before implementation or execution. Preserve the original [agreement study](ReaderPlan.md), its results and all O1 restrictions. This extension uses invented event objects only. No corpus, system installation, native decoding, model inference or outcome access.

## Why add a second comparison?

The first [reader check](reader_agreement.py) uses one Boolean for a lane vector of length four with all entries admissible. A three-element list and a four-element list containing an invalid value can both map to false. Equality on this flag does not establish equal shapes. Python also equates integers, booleans and some floating values even when their types are wrong for a schema field. The published test checked changes against a valid reference. Preserve that finding and separately test collisions between two malformed projections.

## Fixed interface

Two injected decoders receive the same nonempty bytes. Require full iteration of both with runtime warnings promoted to errors. Use independent extraction paths, one reading fields directly and the other using [align.extract](align.py). Retain event order before separating streams. A missing studied stream, unreadable field, unsupported numeric type, late exception or warning blocks the whole comparison. Never print rows or the input.

For selected camera and model records require plain non-Boolean integers in the full unsigned 32-bit range for frame identifiers and unsigned 64-bit range for clocks. Require literal Booleans for event validity and model variant. This is a representation check. Zero clocks, duplicate IDs and invalid flags are representable even when they cannot support a study window. Keep the later timing and eligibility gates separate.

For the lane vector retain its exact count and, separately, whether **all supplied entries** are finite and within [0,1]. Accept Python floats and integer stand-ins for invented data. Refuse Booleans, strings and nested values. Do not export or compare values, invalidity positions or magnitudes. A zero-length list has zero entries and no out-of-range entry. Agreement does not imply four entries or usable probabilities.

Return counts and equality by stream, equality of the event-kind sequence, and equality of the entire projected order. Use the names narrow, wide and model. Interleaved equality means equality of all selected fields and their order. Event-kind order alone cannot detect reversing two adjacent events of the same kind.

## Controls fixed in advance

* Compare two identical invented traces. Repeat with different valid lane values. Both procedures should agree. Change a single camera capture start by 1 ns. Only the corresponding stream and full interleaving should differ. Swap tied narrow and wide records. Only event-kind order and full interleaving should differ.
* Preserve two pairs of deliberately ambiguous inputs. Compare a length-three in-range list with a length-four list containing NaN and compare two equal-length short lists with and without an out-of-range entry. The older check should equate each pair and the extension should distinguish them. Two equally long, equally inadmissible lists with different bad entries must still agree. Compare empty and nonempty malformed lists as well.
* Test numeric type collisions on either side for camera and model clocks, both model IDs, camera ID, event validity and model variant. Check zero, maximum, one beyond maximum and negative scalar integers. Refuse invalid lane element types. Test a missing stream, missing field, empty bytes, constructor warning, late warning and a late exception. Confirm a matching zero timestamp can still fail the existing association gate.
* Check the report contains just the declared summary fields. Keep the original reader tests as a separate control. Any result pertains to the tested comparison layer, never to equivalence of two real readers or their packages.
