from pyalex import Works, config
import pandas as pd
from collections import defaultdict
from tqdm import tqdm

# ------------- CONFIG -------------
TOPIC_ID = "T10560"  # Diabetes
START_YEAR = 2015
END_YEAR = 2024
EMAIL = "test@example.com"

config.email = EMAIL

print("\n>>> Stage 5A: Top Journals in Diabetes Research <<<\n")

def fetch_top_journals():

    works = Works().filter(
        **{
            "topics.id": TOPIC_ID,
            "from_publication_date": f"{START_YEAR}-01-01",
            "to_publication_date": f"{END_YEAR}-12-31"
        }
    ).paginate(per_page=200)

    journal_stats = defaultdict(lambda: {"papers": 0, "cites": 0})

    for page in tqdm(works):
        for w in page:

            primary_loc = w.get("primary_location")

            # ✅ SAFE GUARD
            if not primary_loc:
                continue

            source = primary_loc.get("source")
            if not source:
                continue

            journal = source.get("display_name")
            if not journal:
                continue

            journal_stats[journal]["papers"] += 1
            journal_stats[journal]["cites"] += w.get("cited_by_count", 0)

    rows = []
    for journal, vals in journal_stats.items():
        cpp = round(vals["cites"] / vals["papers"], 2) if vals["papers"] > 0 else 0
        rows.append([journal, vals["papers"], vals["cites"], cpp])

    df = pd.DataFrame(
        rows,
        columns=["Journal", "Total_Papers", "Total_Citations", "CPP"]
    )

    return df.sort_values("Total_Papers", ascending=False)


# ----------- RUN -----------
df = fetch_top_journals()

df.to_excel("Stage5A_Top_Journals_Diabetes.xlsx", index=False)

print("\n✅ Stage 5A completed successfully!")
print("📁 Output saved: Stage5A_Top_Journals_Diabetes.xlsx")
