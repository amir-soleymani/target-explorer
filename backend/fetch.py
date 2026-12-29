import json
import requests
from pathlib import Path

API_URL = "https://api.platform.opentargets.org/api/v4/graphql"
DATA_DIR = Path(__file__).parent / "data"


TARGETS_QUERY = """
    query DiseaseTargets($efoId: String!, $page: Pagination!) {
        disease(efoId: $efoId) {
            id
            name
            associatedTargets(page: $page) {
                count
                rows {
                    target {
                        id
                        approvedSymbol
                    }
                score
                datasourceScores {
                    id
                    score
                    }
                }
            }
        }
    }
"""

SEARCH_QUERY = """
query FindDisease($queryString: String!) {
  search(queryString: $queryString, entityNames: ["disease"]) {
    hits {
      id
      entity
      name
      description
    }
  }
}
"""

def run_query (query, variables): 
    response = requests.post(API_URL, json={"query": query, "variables": variables}, timeout=30)
    response.raise_for_status()
    result = response.json()
    if "errors" in result:
        raise RuntimeError(result["errors"])
    return result["data"]


def main():
    data = run_query(TARGETS_QUERY, { "efoId": "MONDO_0005314", "page": { "index": 0, "size": 300 } })
    DATA_DIR.mkdir(exist_ok=True)
    out_path = DATA_DIR / "ms_targets.json"
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2)

    disease = data["disease"]
    print(f"Disease: {disease['name']}")

    print(f"Count: {disease['associatedTargets']['count']}")

    rows = disease["associatedTargets"]["rows"]
    symbols = [row["target"]["approvedSymbol"] for row in rows[0:3]]
    print(f"First three genes symbols: {', '.join(symbols)}")
    
if __name__ == "__main__":
    main()