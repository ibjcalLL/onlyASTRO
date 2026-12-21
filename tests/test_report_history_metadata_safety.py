from core.report_history_store import normalize_history

def test_non_finite_metadata_numbers_are_omitted():
    rows = normalize_history([{'name': 'A', 'date': 'today', 'text': 'report',
                              'metadata': {'ok': 2.5, 'nan': float('nan'), 'inf': float('inf')}}])
    assert rows == [{'name': 'A', 'date': 'today', 'text': 'report', 'metadata': {'ok': '2.5'}}]

def test_metadata_keys_and_values_remain_bounded_and_scalar_only():
    rows = normalize_history([{'name': 'A', 'date': 'today', 'text': 'report',
                              'metadata': {'x' * 100: 'v' * 300, 'bad': object()}}])
    assert len(next(iter(rows[0]['metadata']))) == 80
    assert len(next(iter(rows[0]['metadata'].values()))) == 200
    assert 'bad' not in rows[0]['metadata']