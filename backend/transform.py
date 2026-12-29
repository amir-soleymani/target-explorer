import pandas as pd
import json


def to_dataframe(data):
    rows = data["disease"]["associatedTargets"]["rows"]
    records = []

    for row in rows:
        scores = {s["id"]: s["score"] for s in row["datasourceScores"]}
        records.append({
            "symbol":row["target"]["approvedSymbol"],
            "ensembl_id":row["target"]["id"],
            "score":row["score"],
            "clinical_precedence":scores.get("clinical_precedence", 0),
            "europepmc":scores.get("europepmc", 0)
        }
        )
        
        
        

    df = pd.DataFrame(records)
    return df

if __name__ == "__main__":
    with open("data/ms_targets.json", "r") as fp:
        data = json.load(fp)

    df = to_dataframe(data)

    print(df.sort_values("europepmc", ascending=False).head(10))

