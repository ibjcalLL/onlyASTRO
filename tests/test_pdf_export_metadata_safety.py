from core.report_export import _safe_export_metadata

def test_pdf_metadata_is_scalar_bounded_and_finite():
    result = _safe_export_metadata({'title': 'A' * 600, 'pages': 4, 'nan': float('nan'),
                                   'inf': float('inf'), 'bad': object(), 7: 'invalid-key'})
    assert len(result['title']) == 500
    assert result['pages'] == '4'
    assert 'nan' not in result and 'inf' not in result and 'bad' not in result
    assert 7 not in result

def test_pdf_metadata_accepts_missing_values_as_empty_mapping():
    assert _safe_export_metadata(None) == {}