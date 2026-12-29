"""Fetch disease-target associations from the Open Targets Platform.

Running this module as a script downloads one disease's associated targets and
saves the raw response to data/, so the rest of the project can work offline
and always against the same snapshot.
"""

import json
from pathlib import Path

import requests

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


def run_query(query: str, variables: dict) -> dict:
    """Send a GraphQL query to Open Targets and return its data block.

    Two different failures are possible and both are checked. The transport can
    fail, which raise_for_status catches. GraphQL also answers with HTTP 200
    when the query itself is wrong, putting the problem in an "errors" key, so
    a successful status code is not enough to trust the body.
    """
    response = requests.post(
        API_URL, json={"query": query, "variables": variables}, timeout=30
    )
    response.raise_for_status()
    result = response.json()
    if "errors" in result:
        raise RuntimeError(result["errors"])
    return result["data"]


def main() -> None:
    """Download one disease's targets and save them, printing a short summary."""
    data = run_query(
        TARGETS_QUERY, {"efoId": "MONDO_0005314", "page": {"index": 0, "size": 300}}
    )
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
