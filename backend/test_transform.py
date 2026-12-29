from transform import to_dataframe


def fake_data():
    return {
        "disease": {
            "name": "test disease",
            "associatedTargets": {
                "count": 2,
                "rows": [
                    {
                        "target": {"id": "ENSG1", "approvedSymbol": "AAA"},
                        "score": 0.9,
                        "datasourceScores": [
                            {"id": "clinical_precedence", "score": 0.5}
                        ],
                    },
                    {
                        "target": {"id": "ENSG2", "approvedSymbol": "BBB"},
                        "score": 0.1,
                        "datasourceScores": [],
                    },
                ],
            },
        }
    }


def test_returns_one_row_per_target():
    df = to_dataframe(fake_data())
    assert len(df) == 2


def test_symbol_read_correctly():
    df = to_dataframe(fake_data())
    assert df.iloc[0]["symbol"] == "AAA"


def test_clinical_precedence_accuracy():
    df = to_dataframe(fake_data())
    assert df.iloc[0]["clinical_precedence"] == 0.5


def test_missing_datasource_score_defaults_to_zero():
    df = to_dataframe(fake_data())
    assert df.iloc[1]["clinical_precedence"] == 0
