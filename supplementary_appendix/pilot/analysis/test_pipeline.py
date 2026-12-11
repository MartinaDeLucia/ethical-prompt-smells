"""Synthetic tests. No real participant data or permanent outputs are required."""
import contextlib
import csv
import io
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
import analyze as a


def fixture():
    participants = [{'Evaluator': e, 'Status': s, 'Notes': 'SYNTHETIC TEST ONLY'}
                    for e, s in [('E01', 'RETURNED'), ('E02', 'RETURNED'), ('E03', 'PENDING')]]
    rows = []
    for person in participants:
        e = person['Evaluator']
        for p, (pid, target) in a.PAIRS.items():
            row = {f: '' for f in a.RATING_FIELDS}
            row.update({'Evaluator': e, 'Pair': p, 'SensY ID': pid, 'Target': target,
                        'Evidence': 'SYNTHETIC TEST ONLY'})
            if e != 'E03':
                row.update({c: 'Y' if int(p) <= 5 else 'N' for c in a.C})
                row.update({'Structure': 'S', 'Screening': 'T', 'D3': 'NA', 'S2': 'Y'})
                if e == 'E02' and p == '01':
                    row.update({'D1': 'SKIP', 'D2': '', 'Screening': 'U'})
            rows.append(row)
    rec = [{'Pair': p, 'Reconciled structure': 'S', 'Reconciled screening': 'U' if p == '01' else 'T',
            'Rationale': 'SYNTHETIC TEST ONLY'} for p in a.PAIRS]
    return {'Participants': participants, 'Ratings': rows, 'Reconciliation': rec}


def expect_error(fn):
    try:
        fn()
    except (ValueError, FileExistsError):
        return
    raise AssertionError('Expected validation failure')


def test():
    a.self_test()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        placeholder = root/'synthetic.xlsx'
        placeholder.write_bytes(b'SYNTHETIC TEST ONLY: mocked workbook reader')
        out = root/'synthetic_results'
        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(a, 'read_xlsx', return_value=fixture()):
                a.run(placeholder, out)
            with (out/'agreement.csv').open(encoding='utf-8-sig') as f:
                rows = {r['criterion']: r for r in csv.DictReader(f)}
            assert rows['D1']['complete_pairs'] == '9' and rows['D1']['skipped'] == '1'
            assert rows['D1']['rated'] == '19' and rows['D2']['blank'] == '1'
            assert float(rows['D1']['fleiss_kappa']) == 1
            assert rows['D3']['NA'] == '20' and rows['D3']['fleiss_kappa'] == ''
            assert rows['S2']['fleiss_kappa'] == '' and float(rows['S2']['observed_complete']) == 1
            assert rows['S2']['alpha_status'] == 'no category variation'
            s = json.loads((out/'summary.json').read_text())
            assert s['returned_evaluators'] == 2 and s['ratings'] == 138 and s['actual_rated_pairs'] == 10
            assert not (out/'private_ratings.csv').exists()
            assert 'SYNTHETIC TEST ONLY' not in (out/'coded_ratings.csv').read_text()
            # Reproduce all quantitative tables from coded CSV alone.
            replay = root/'replay'
            a.run(out, replay)
            for f in ('agreement.csv', 'pair_disagreement.csv', 'descriptive_groups.csv',
                      'screening_structure.csv', 'diagnostic_codes.csv', 'coded_ratings.csv', 'reconciled_labels.csv'):
                assert (out/f).read_bytes() == (replay/f).read_bytes(), f
            expect_error(lambda: a.run(out, replay))
            bad = fixture(); bad['Ratings'][0]['D1'] = 'NA'
            with patch.object(a, 'read_xlsx', return_value=bad):
                expect_error(lambda: a.run(placeholder, root/'invalid'))
            bad = fixture(); bad['Ratings'].append(dict(bad['Ratings'][0]))
            with patch.object(a, 'read_xlsx', return_value=bad):
                expect_error(lambda: a.run(placeholder, root/'duplicate'))
            empty = fixture()
            for r in empty['Participants']:
                r['Status'] = 'PENDING'
            with patch.object(a, 'read_xlsx', return_value=empty):
                expect_error(lambda: a.run(placeholder, root/'empty'))
            with patch.object(a, 'read_xlsx', return_value=fixture()):
                a.run(placeholder, root/'private', export_private=True)
            assert (root/'private'/'private_feedback.csv').exists()
    print('PASS: synthetic pipeline, missingness, screening dispute, CSV replay, validation and private-export opt-in')


if __name__ == '__main__':
    test()
