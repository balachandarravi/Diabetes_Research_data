from pyalex import Works, config
import pandas as pd
from tqdm import tqdm
import time

# ---------------- CONFIG ----------------
config.email = "test@example.com"
TOPIC_ID = "T10560"     # Diabetes
START_YEAR = 2015
END_YEAR = 2024

PER_PAGE = 200
MAX_WORKS_PER_YEAR = 300   # safety cap
SLEEP_SEC = 1.2
# ---------------------------------------

def is_international(work):
    countries = set()
    for auth in work.get("authorships", []):
        for c in auth.get("countries", []):
            countries.add(c)
    return len(countries) > 1


records = []

print("\n--- Stage 3C: Citation Advantage of International Collaboration ---\n")

for year in range(START_YEAR, END_YEAR + 1):
    print(f"Processing {year}...")

    works = (
        Works()
        .filter(
            topics={"id": TOPIC_ID},
            from_publication_date=f"{year}-01-01",
            to_publication_date=f"{year}-12-31",
            authorships={"countries": "IN"}
        )
        .select(["cited_by_count", "authorships"])
    )

    collected = 0

    for page in works.paginate(per_page=PER_PAGE):
        for w in page:
            cites = w.get("cited_by_count", 0)
            intl = is_international(w)

            records.append({
                "Year": year,
                "Type": "International" if intl else "Domestic",
                "Citations": cites
            })

            collected += 1
            if collected >= MAX_WORKS_PER_YEAR:
                break

        if collected >= MAX_WORKS_PER_YEAR:
            break

    time.sleep(SLEEP_SEC)

# ---------------- ANALYSIS ----------------
df = pd.DataFrame(records)

summary = (
    df.groupby(["Year", "Type"])["Citations"]
      .mean()
      .unstack(fill_value=0)
      .round(2)
      .reset_index()
)

summary["Citation_Advantage"] = (
    summary["International"] / summary["Domestic"]
).round(2)

summary = summary.rename(columns={
    "Domestic": "Domestic_CPP",
    "International": "International_CPP"
})

print("\nStage 3C Results:\n")
print(summary.to_string(index=False))

summary.to_csv("Stage3C_Citation_Advantage.csv", index=False)
print("\nSaved → Stage3C_Citation_Advantage.csv")
