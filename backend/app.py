from fastapi import FastAPI, HTTPException

from fetch import SEARCH_QUERY, TARGETS_QUERY, run_query
from transform import to_dataframe

app = FastAPI(title="Target Explorer API")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/diseases")
def search_diseases(q: str):
    data = run_query(SEARCH_QUERY, {"queryString": q})
    return data["search"]["hits"]


@app.get("/api/diseases/{efo_id}/targets")
def disease_targets(efo_id: str, size: int = 25):
    data = run_query(
        TARGETS_QUERY, {"efoId": efo_id, "page": {"index": 0, "size": size}}
    )
    if data["disease"] is None:
        raise HTTPException(status_code=404, detail="Disease not found")
    df = to_dataframe(data)
    return {
        "disease": data["disease"]["name"],
        "count": data["disease"]["associatedTargets"]["count"],
        "targets": df.to_dict(orient="records"),
    }
