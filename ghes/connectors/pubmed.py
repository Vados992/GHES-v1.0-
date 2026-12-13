from .common import get_json

async def search_pubmed(query: str, retmax: int = 10):
    search = await get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", {
        "db": "pubmed", "term": query, "retmode": "json", "retmax": min(max(retmax, 1), 100)
    })
    ids = search.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    data = await get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", {
        "db": "pubmed", "id": ",".join(ids), "retmode": "json"
    })
    result = data.get("result", {})
    output = []
    for pmid in ids:
        item = result.get(pmid, {})
        output.append({
            "title": item.get("title", ""),
            "source": "pubmed",
            "source_id": pmid,
            "doi": next((x.get("value") for x in item.get("articleids", []) if x.get("idtype") == "doi"), None),
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "publication_year": int(item["pubdate"][:4]) if item.get("pubdate", "")[:4].isdigit() else None,
            "study_type": item.get("pubtype", [None])[0],
            "abstract": None,
            "metadata": item,
        })
    return output
