from .common import get_json

async def search_europe_pmc(query: str, page_size: int = 10):
    data = await get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search", {
        "query": query, "format": "json", "pageSize": min(max(page_size, 1), 100)
    })
    output = []
    for item in data.get("resultList", {}).get("result", []):
        output.append({
            "title": item.get("title", ""),
            "source": "europe_pmc",
            "source_id": item.get("id"),
            "doi": item.get("doi"),
            "url": ("https://europepmc.org/article/MED/" + item["pmid"]) if item.get("pmid") else None,
            "publication_year": int(item["pubYear"]) if str(item.get("pubYear", "")).isdigit() else None,
            "study_type": item.get("pubType"),
            "abstract": item.get("abstractText"),
            "metadata": item,
        })
    return output
