from .common import get_json

async def search_crossref(query: str, rows: int = 10):
    data = await get_json("https://api.crossref.org/works", {"query": query, "rows": min(max(rows, 1), 100)})
    output = []
    for item in data.get("message", {}).get("items", []):
        output.append({
            "title": (item.get("title") or [""])[0],
            "source": "crossref",
            "source_id": item.get("DOI"),
            "doi": item.get("DOI"),
            "url": item.get("URL"),
            "publication_year": (item.get("published", {}).get("date-parts") or [[None]])[0][0],
            "abstract": item.get("abstract"),
            "metadata": item,
        })
    return output
