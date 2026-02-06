from pyalex import Works, config
import pandas as pd
from tqdm import tqdm

# ---------------- CONFIG ----------------
TOPIC_ID = "T10560"   # Diabetes
START_YEAR = 2015
END_YEAR = 2024
EMAIL = "test@example.com"

config.email = EMAIL

print("\n>>> Stage 5B: Highly Cited Diabetes Papers (Top 1% & 10%) <<<\n")


def get_journal_name(work):
    """
    Safely extract journal / venue name
    """
    try:
        loc = work.get("primary_location")
        if loc and loc.get("source"):
            return loc["source"].get("display_name")
    except:
        pass
    return "Unknown / No Journal"


def fetch_highly_cited_papers():

    works = Works().filter(
        **{
            "topics.id": TOPIC_ID,
            "from_publication_date": f"{START_YEAR}-01-01",
            "to_publication_date": f"{END_YEAR}-12-31"
        }
    ).paginate(per_page=200)

    records = []

    for page in tqdm(works):
        for w in page:

            cnp = w.get("citation_normalized_percentile")
            if not cnp:
                continue

            if not (cnp.get("is_in_top_1_percent") or cnp.get("is_in_top_10_percent")):
                continue

            records.append({
                "Title": w.get("display_name"),
                "Year": w.get("publication_year"),
                "Journal": get_journal_name(w),
                "Citations": w.get("cited_by_count", 0),
                "Top_1_percent": cnp.get("is_in_top_1_percent", False),
                "Top_10_percent": cnp.get("is_in_top_10_percent", False)
            })

    return pd.DataFrame(records)


# --------------- RUN ----------------
df = fetch_highly_cited_papers()

df.to_excel("Stage5B_Highly_Cited_Diabetes.xlsx", index=False)

print("\n✅ Stage 5B completed successfully!")
print(f"📊 Total highly cited papers found: {len(df)}")
print("📁 Output saved: Stage5B_Highly_Cited_Diabetes.xlsx")
