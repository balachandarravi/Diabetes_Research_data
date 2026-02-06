from pyalex import Works
import pandas as pd
from tqdm import tqdm

# ---------------- CONFIG ----------------
TOPIC_ID = "T10560"      # Diabetes
START_YEAR = 2015
END_YEAR = 2025
OUTPUT_FILE = "India_Diabetes_Papers_2015_2025.csv"
# --------------------------------------

def uniq_join(values):
    return "; ".join(sorted(set(v for v in values if v)))

def fetch_indian_diabetes_papers():
    rows = []

    works = (
        Works()
        .filter(
            **{
                "topics.id": TOPIC_ID,
                "authorships.countries": "IN",
                "publication_year": f"{START_YEAR}-{END_YEAR}",
            }
        )
        .paginate(per_page=200)
    )

    print("\nFetching Indian diabetes papers (2015–2025)...\n")

    for page in tqdm(works):
        for w in page:
            title = w.get("title", "")
            citations = w.get("cited_by_count", 0)
            doi = w.get("doi", "")

            # -------- SOURCE / JOURNAL / PUBLISHER --------
            source = ""
            publisher = ""
            oa_status = ""

            loc = w.get("primary_location")
            if loc:
                oa_status = loc.get("is_oa")
                src = loc.get("source")
                if src:
                    source = src.get("display_name", "")
                    publisher = src.get("publisher", "")

            # -------- AUTHORS & INSTITUTIONS --------
            authors = []
            institutions = []

            for auth in w.get("authorships", []):
                author = auth.get("author")
                if author:
                    authors.append(author.get("display_name"))

                for inst in auth.get("institutions", []):
                    institutions.append(inst.get("display_name"))

            # -------- FUNDERS --------
            funders = []
            for f in w.get("funders", []):
                funders.append(f.get("display_name"))

            rows.append({
                "Title": title,
                "DOI": doi,
                "Source (Journal)": source,
                "Publisher": publisher,
                "Open Access": oa_status,
                "Authors": uniq_join(authors),
                "Institutions": uniq_join(institutions),
                "Citations": citations,
                "Funders": uniq_join(funders),
            })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch_indian_diabetes_papers()

    if df.empty:
        print("\n⚠️ No records fetched — check internet or filters.")
    else:
        df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
        print(f"\n✅ DONE: {len(df)} papers saved to '{OUTPUT_FILE}'")
