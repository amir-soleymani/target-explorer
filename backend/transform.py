"""Turn the raw Open Targets response into a flat table.

Kept separate from fetch.py on purpose: this module touches no network, so it
can be tested with made-up data and reused by the API and the notebook alike.
"""

import json
from pathlib import Path

import pandas as pd


def to_dataframe(data: dict) -> pd.DataFrame:
    """Flatten the nested Open Targets response into one row per gene.

    Only clinical_precedence and europepmc are kept of the available evidence
    sources, because the others are almost always empty for this disease. A
    source a gene has no evidence from is recorded as 0 rather than missing, so
    the table can go straight into scikit-learn.
    """
    rows = data["disease"]["associatedTargets"]["rows"]
    records = []

    for row in rows:
        scores = {s["id"]: s["score"] for s in row["datasourceScores"]}
        records.append(
            {
                "symbol": row["target"]["approvedSymbol"],
                "ensembl_id": row["target"]["id"],
                "score": row["score"],
                "clinical_precedence": scores.get("clinical_precedence", 0),
                "europepmc": scores.get("europepmc", 0),
            }
        )

    df = pd.DataFrame(records)
    return df


if __name__ == "__main__":
    with open(Path(__file__).parent / "data" / "ms_targets.json") as fp:
        data = json.load(fp)

    df = to_dataframe(data)

    print(df.sort_values("europepmc", ascending=False).head(10))
