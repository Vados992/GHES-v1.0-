from .common import get_json

async def search_clinical_trials(query: str, page_size: int = 10):
    data = await get_json("https://clinicaltrials.gov/api/v2/studies", {
        "query.term": query, "pageSize": min(max(page_size, 1), 100),
        "format": "json", "countTotal": "false"
    })
    output = []
    for study in data.get("studies", []):
        protocol = study.get("protocolSection", {})
        ident = protocol.get("identificationModule", {})
        design = protocol.get("designModule", {})
        status = protocol.get("statusModule", {})
        nct = ident.get("nctId")
        output.append({
            "title": ident.get("briefTitle", ""),
            "source": "clinicaltrials_gov",
            "source_id": nct,
            "doi": None,
            "url": f"https://clinicaltrials.gov/study/{nct}" if nct else None,
            "publication_year": None,
            "study_type": design.get("studyType"),
            "abstract": protocol.get("descriptionModule", {}).get("briefSummary"),
            "metadata": {"overallStatus": status.get("overallStatus"), "phase": design.get("phases", [])}
        })
    return output
