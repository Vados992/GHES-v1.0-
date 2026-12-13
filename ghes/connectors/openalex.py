from .common import get_json

async def search_openalex(query: str, per_page: int = 10):
    data = await get_json("https://api.openalex.org/works", {
        "search": query, "per-page": min(max(per_page, 1), 100)
    })
    output = []
    for item in data.get("results", []):
        year = item.get("publication_year")
        output.append({
            "title": item.get("title", ""),
            "source": "openalex",
            "source_id": item.get("id"),
            "doi": (item.get("doi") or "").removeprefix("https://doi.org/") or None,
            "url": item.get("doi") or item.get("id"),
            "publication_year": year,
            "study_type": None,
            "abstract": None,
            "metadata": item,
        })
    return output
