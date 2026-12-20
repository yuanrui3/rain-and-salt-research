"""Corrupt one claim at a time in memory and require a specific rejection."""
from unittest.mock import patch

import check


def reject(text, reason):
    try:
        check.check(text)
    except ValueError as e:
        if str(e).startswith(reason):
            return
        raise
    raise AssertionError('Accepted a faulty claim or report')


def run():
    main = (check.ROOT/'PAPER.md').read_text(encoding='utf8')
    appendix = (check.ROOT/'Appendices.md').read_text(encoding='utf8')
    for source, extra, reason in (
        (main.replace('#a-mechanism', '#b-sensitivity'), appendix, 'appendix link'),
        (main, appendix.replace('## D. Registration', '## D. Shift'), 'appendix heading'),
        (main, appendix.split('## E. Measurement')[0], 'appendix count'),
    ):
        try:
            check.assemble(source, extra)
        except ValueError as error:
            if not str(error).startswith(reason):
                raise
        else:
            raise AssertionError('Accepted broken appendix structure')
    paper = check.read_article()
    check.check(paper)
    changes = [
        ('165 interior sites','221 interior sites','claim'),
        ('mean squared error in that signed change','mean absolute error in that signed change','claim'),
        ('every shared translation up to 2.5 mm','every shared translation up to 3 mm','claim'),
        ('0.288 mm for roughness','0.188 mm for roughness','claim'),
        ('0.034 mm for normals','0.34 mm for normals','claim'),
        ('At exact registration the table won','At exact registration the network won','claim'),
        ('let omission win either normal comparison.','let omission win either roughness comparison.','claim'),
        ('The roughness comparisons with omission remained strict.',
         'The roughness comparisons with omission also reversed.','claim'),
        ('all three methods tied.', 'no methods tied.', 'claim'),
        ('together over 34.53% of the offset range', 'together over 44.53% of the offset range', 'claim'),
        ('over 40.33% of offsets', 'over 40.32% of offsets', 'claim'),
        ('38.32% and 41.91%', '38.32% and 41.99%', 'claim'),
        ('fell by 9.25 × 10⁻⁹','fell by 7.25 × 10⁻⁹','claim'),
        ('rose by 17.82 × 10⁻⁹','fell by 17.82 × 10⁻⁹','claim'),
        ('net increase of 8.58 × 10⁻⁹','net decrease of 8.58 × 10⁻⁹','claim'),
        ('7.57 × 10⁻⁹', '7.58 × 10⁻⁹', 'claim'),
        ('16.15 × 10⁻⁹', '16.16 × 10⁻⁹', 'claim'),
        ('neither thickness nor rime reverses direction', 'thickness can reverse direction', 'claim'),
        ('They leave the sensitivity to omitting one storm unchanged.',
         'They eliminate the effect of omitting one storm.', 'claim'),
        ('rose by 8 L','fell by 8 L','claim'),
        ('3.5 L of extra tolerance','3 L of extra tolerance','claim'),
        ('Between passes 25 and 30','Between passes 20 and 30','claim'),
        ('It cannot identify a physical cause','It can identify a physical cause','claim'),
        ('43.75%', '43.76%', 'claim'),
        ('759,852', '759,853', 'claim'),
        ('bounded above by 10⁻⁹⁹', 'bounded below by 10⁻⁹⁹', 'claim'),
        ('15.18% or more','15.19% or more','claim'),
        ('at least one strict material reversal','every material reversal','claim'),
        ('Its exact value remains unknown.', 'Its exact value is known.', 'claim'),
        ('Its error against a common reference rose', 'Its error against a common reference fell', 'claim'),
        ('a network better reproduced normal vector changes', 'a table better reproduced normal vector changes', 'claim'),
        ('two groups of 128 nights each', 'two groups of 64 nights each', 'claim'),
        ('smaller errors on all four measures', 'larger errors on all four measures', 'claim'),
        ('two response differences included zero', 'two response differences excluded zero', 'claim'),
        ('roughness drift error was smaller', 'roughness drift error was larger', 'claim'),
        ('normal drift error was larger', 'normal drift error was smaller', 'claim'),
        ('0.000595 versus', '0.000596 versus', 'claim'),
        ('Both rankings held', 'Rankings reversed', 'claim'),
        ('6,906,894 ordered', '6,906,895 ordered', 'claim'),
        ('were 0.009881 and', 'were 0.009882 and', 'claim'),
        ('smaller errors of 0.000372', 'smaller errors of 0.000371', 'claim'),
        ('Here the target follows', 'Here the target ignores', 'claim'),
        ('2,774 quadruples', '2,775 quadruples', 'claim'),
        ('1,876 had nonzero', '1,875 had nonzero', 'claim'),
        ('erased none', 'erased one', 'claim'),
        ('rime on a fully melted surface', 'rime only on ice', 'claim'),
        ('Lower weight | Higher weight', 'Higher weight | Lower weight', 'table'),
        ('0.00127917', '0.00127918', 'table'),
        ('Roughness response drift', 'Normal response drift', 'table'),
        ('11.95%', '11.94%', 'table'),
        ('Last reading | Three readings', 'Three readings | Last reading', 'table'),
        ('164 previously inspected', '165 previously inspected', 'claim'),
        ('43 pairs with a 40-minute', '42 pairs with a 40-minute', 'claim'),
        ('another 32 minutes', 'another 20 minutes', 'claim'),
        ('656 combinations', '328 combinations', 'claim'),
        ('after the first step, eleven', 'at the midpoint, eleven', 'claim'),
        ('45, 42, 39 and 38 pairs', '45, 42, 38 and 39 pairs', 'claim'),
        ('16 fixed coordinates', '64 fixed coordinates', 'claim'),
        ('y(wet first, s) − y(dry first, s)', 'y(dry first, s) − y(wet first, s)', 'claim'),
        ('16.55%', '16.54%', 'claim'),
        ('10.54 and 9.97', '9.97 and 10.54', 'claim'),
        ('12 of 164 pairs', '13 of 164 pairs', 'claim'),
        ('0.82% before rounding', '0.83% before rounding', 'claim'),
        ('21.58% after rounding', '21.58% before rounding', 'claim'),
        ('rime drift rose', 'rime drift fell', 'claim'),
        ('Omitting pair 30', 'Omitting pair 31', 'claim'),
        ('26 of 164 with continuous frost', '26 of 67 with continuous frost', 'claim'),
        ('the same single pair', 'two different pairs', 'claim'),
        ('47 tied on both', '46 tied on both', 'claim'),
        ('fell in 28 pairs', 'fell in 26 pairs', 'claim'),
        ('rose slightly against', 'fell slightly against', 'claim'),
        ('99.02%', '99.20%', 'claim'),
        ('−0.005493', '+0.005493', 'claim'),
        ('applies only to endpoint error', 'covers both outcomes', 'claim'),
        ('512 synthetic windshield nights', '1024 synthetic windshield nights', 'claim'),
        ('cold-first response from the rain-first', 'rain-first response from the cold-first', 'claim'),
        ('180 seconds parked', '60 seconds parked', 'claim'),
        ('14 of 22', '14 of 21', 'claim'),
        ('479/508', '479/512', 'claim'),
        ('79.66%', '79.76%', 'claim'),
        ('31.3–34.4%', '31.3–34.5%', 'claim'),
        ('two replay steps', 'one replay step', 'claim'),
        ('off-plane lights', 'in-plane lights', 'claim'),
        ('post hoc check', 'planned check', 'claim'),
        ('32 for each of four surface phases', '64 for each of two surface phases', 'claim'),
        ('mutually nearest probes', 'arbitrary probes', 'claim'),
        ('both forecasts and all 128 nights', 'one forecast and all 128 nights', 'claim'),
        ('Across all 12 comparisons', 'Across all 11 comparisons', 'claim'),
        ('Each of the 8 material rankings', 'Each of the 7 material rankings', 'claim'),
        ('In 3 of those comparisons', 'In 4 of those comparisons', 'claim'),
        ('The original labels are known.', 'The original labels are missing.', 'claim'),
        ('exclude all four phases', 'include all four phases', 'claim'),
        ('a flat surface brightened', 'a tilted surface brightened', 'claim'),
        ('8 of 24 orders', '9 of 24 orders', 'claim'),
        ('4 of 4 excluded readings', '3 of 4 excluded readings', 'claim'),
        ('0 of 4 simultaneous targets', '4 of 4 simultaneous targets', 'claim'),
        ('Before applying the coverage mask', 'After applying the coverage mask', 'claim'),
        ('0.646 to 0.833 codes', '0.833 to 0.646 codes', 'claim'),
        ('+0.276872', '+0.276873', 'table'),
        ('−0.185395', '+0.185395', 'table'),
        ('+0.091477', '+0.091478', 'table'),
        ('Continuous frost | Eight-bit frost', 'Eight-bit frost | Continuous frost', 'table'),
        ('one pair contributed more', 'one pair contributed less', 'claim'),
        ('that pair contributed nothing', 'that pair contributed everything', 'claim'),
        ('one code at both weights', 'zero at both weights', 'claim'),
        ('23 to 34 squared codes', '22 to 33 squared codes', 'claim'),
        ('other 163 pairs collectively', 'other 163 pairs individually', 'claim'),
        ('common two-frame blend weights','independent two-frame blend weights','claim'),
        ('in all four comparisons. With forecast states','in two comparisons. With forecast states','claim'),
        ('six of eight material rankings','five of eight material rankings','claim'),
        ('Bounds were inconclusive','Bounds were decisive','claim'),
        ('any single mixture shared','one particular mixture shared','claim'),
        ('could reverse all 12 rankings','could reverse 11 rankings','claim'),
        ('in each of eight comparisons','in each of seven comparisons','claim'),
    ]
    for before, after, reason in changes:
        if paper.count(before) != 1:
            raise AssertionError(f'Update the test for {before!r}')
        reject(paper.replace(before, after), reason)

    # Ensure agreement is checked with the records, not just the other prose.
    original = check.rows
    faults = [
        ('shift/results.txt','8 normal neural omitted common',11,'second','shift sign'),
        ('shift/results.txt','8 rough table omitted common',10,'0.1','shift sign'),
        ('shift/results.txt','8 normal neural table common',5,'3521:3523','contact bracket'),
        ('shift/results.txt','8 rough neural table common',5,'20173:20174','claim'),
        ('shift/results.txt','8 normal table omitted separate',10,'-1e-8','shift sign'),
        ('shift/results.txt','12 normal neural table separate',5,'1:2','constant unstamped field'),
        ('shift/results.txt','14 rough table omitted common',5,'through_one','contact null'),
        ('path-bounds/results.txt', 'open all difference squares', 5, '-7.60e-9', 'claim'),
        ('path-bounds/results.txt', 'open all difference cross', 4, '1.60e-8', 'claim'),
        ('path-bounds/results.txt', 'open all both cross', 5, '0', 'path cancellation'),
        ('path-bounds/results.txt', 'gated all difference squares', 4, '0', 'path coverage'),
        ('path-bounds/results.txt', 'gated all difference C2', 5, '0', 'path contrast'),
        ('path-bounds/results.txt', 'open omit30 difference D2', 5, '0', 'path omission'),
        ('traffic/results.txt','LKT rounded all monotone',5,'4','traffic precision'),
        ('traffic/results.txt','LKT rounded ten monotone',5,'1','traffic coarse'),
        ('traffic/results.txt','hidden HSM rounded convex',4,'26','traffic thinning'),
        ('traffic/results.txt','UAT rounded odd convex',5,'17','table'),
        ('moments/results.txt','family material 512',8,'0.151','moment union'),
        ('moments/results.txt','family material 512',7,'0.151','group maximum'),
        ('moments/results.txt','10 outside material Combined 512',13,'0','moment polynomial'),
        ('moments/results.txt','family material 512',10,'0','moment threshold'),
        ('sampling/results.txt','family forecast 512',4,'-98','forecast probability'),
        ('sampling/results.txt','family material 4',8,'759853','sampling union'),
        ('sampling/results.txt','family material 512',8,'0','unobserved tail'),
        ('sampling/results.txt','10 outside material Combined 4',11,'1','sampling ties'),
        ('lookup/results.txt', 'longer:', 1, '129', 'windshield groups'),
        ('lookup/results.txt', 'finer lookup +0.00005079', 3, '1', 'reference comparisons'),
        ('lookup/results.txt', 'finer neural +0.00084429', 4, '0', 'reference comparisons'),
        ('lookup/results.txt', '2.5% +0.00030749', 3, '0.00001', 'streaming response intervals'),
        ('penalties/table.txt', 'lookup error roughness', 3, '1', 'lookup ranking'),
        ('penalties/table.txt', 'lookup error normal', 5, '0', 'lookup ranking'),
        ('penalties/table.txt', 'roughness one fidelity', 3, 'neural', 'lookup ranking'),
        ('penalties/table.txt', 'normal all fidelity', 3, 'lookup', 'lookup ranking'),
        ('penalties/codes.txt', 'all', 3, '0', 'code count'),
        ('penalties/codes.txt', 'base drift roughness', 3, '1', 'base drift'),
        ('penalties/codes.txt', 'neural error normal', 3, '1', 'conditional errors'),
        ('penalties/grid.txt', 'total', 3, '1', 'finite grid checks'),
        ('penalties/grid.txt', 'created', 3, '1', 'finite grid erasures'),
        ('penalties/results.txt', 'both', 4, '8', 'loss projections'),
        ('availability/assignment.txt', 'fold 2', 4, '31', 'night assignment'),
        ('availability/assignment.txt', 'coordinates 1', 3, '128', 'grid assignment'),
        ('penalties/influence.txt', 'joint byte L T T', 5, '46', 'joint coverage'),
        ('penalties/stages.txt', 'rms omit30 continuous_input', 6, 'H', 'stage direction'),
        ('penalties/stages.txt', 'ms all byte difference', 6, '0', 'signed terms'),
        ('penalties/exclusions.txt', 'changed direction omitting continuous_normal', 6, '31', 'same omitted pair'),
        ('chronology/results.txt', 'class 2 Combined negative', 5, '13', 'fixed reference'),
        ('sensitivity/transfer.txt', 'cell 10 outside Combined neural', 6, '0.9', 'omission baseline'),
        ('sensitivity/omit.txt', 'retained 10 outside Combined light', 5, '-0.1', 'common omitted'),
        ('sensitivity/identity.txt', 'phase 0', 2, '33', 'exchange geometry'),
        ('sensitivity/identity.txt', '2 plane forecast analytic', 4, '-0.025', 'exchange baseline'),
        ('sensitivity/identity.txt', '2 plane forecast table', 7, '0', 'exchange containment'),
        ('sensitivity/identity.txt', '2 outside material Replay', 9, 'False', 'exchange stability'),
        ('sensitivity/identity.txt', '2 plane material Replay', 10, '81', 'exchange count'),
        ('sensitivity/identity.txt', '2 plane forecast neural', 10, '1', 'exchange count'),
        ('sensitivity/identity.txt', '2 plane material WeatherFlag', 5, '-1e-10', 'exchange reversal'),
        ('sensitivity/identity.txt', '10 outside material Combined', 10, '2', 'claim'),
        ('contact/timing.txt', 'single', 4, '9', 'single sweep'),
        ('contact/missing.txt', 'asynchronous exact', 9, '1', 'exclusion counts'),
        ('penalties/counts.txt', 'byte main', 3, '[22,22]', 'contribution bounds'),
        ('penalties/counts.txt', 'continuous both', 7, '[0.833,0.833]', 'contribution bounds'),
        ('penalties/counts.txt', 'byte both', 6, 'abs31', 'pair identity'),
        ('display/balanced.txt','2 plane forecast analytic',9,'reversed','balanced verdict'),
        ('display/mixtures.txt','2 plane forecast table',6,'-0.001','local interval'),
        ('display/sharing.txt','10 outside forecast neural',16,'0.001','scope verdict'),
        ('display/sharing.txt','2 plane material Replay',4,'0.001','lighting scopes'),
        ('display/sharing.txt','10 outside material Combined',7,'stable','scope verdict'),
    ]
    for path, prefix, index, value, reason in faults:
        def modified(name):
            rows = original(name)
            if name == path:
                row, = [r for r in rows if r[:len(prefix.split())] == prefix.split()]
                row[index] = value
            return rows
        with patch.object(check, 'rows', modified):
            reject(paper, reason)
    check.check(paper)
    print(f'PASS {len(changes)} altered claims, {len(faults)} altered records and the original article')


if __name__ == '__main__':
    run()
