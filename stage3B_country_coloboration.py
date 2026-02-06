from pyalex import Works, config
import pandas as pd
from collections import Counter
from tqdm import tqdm
import time

# ---------------- CONFIG ----------------
config.email = "test@example.com"   # put your email
TOPIC_ID = "T10560"                 # Diabetes
START_YEAR = 2015
END_YEAR = 2024
PER_PAGE = 200
SLEEP_TIME = 0.3                    # protects from OpenAlex blocking
# --------------------------------------

print("\n--- Stage 3B: Country-wise Collaboration Analysis (India) ---\n")

def fetch_india_collaborations():
    works = (
        Works()
        .filter(
            topics={"id": TOPIC_ID},
            authorships={"countries": "IN"},
            from_publication_date=f"{START_YEAR}-01-01",
            to_publication_date=f"{END_YEAR}-12-31",
        )
    )

    country_counter = Counter()
    total_india_pubs = 0

    print("Fetching Indian diabetes publications...")

    for page in tqdm(works.paginate(per_page=PER_PAGE)):
        for w in page:
            total_india_pubs += 1
            countries = set()

            for auth in w.get("authorships", []):
                for c in auth.get("countries", []):
                    if c != "IN":
                        countries.add(c)

            for c in countries:
                country_counter[c] += 1

        time.sleep(SLEEP_TIME)

    return country_counter, total_india_pubs


# --------- RUN ANALYSIS ----------
collab_counts, total_pubs = fetch_india_collaborations()

df = (
    pd.DataFrame(collab_counts.items(), columns=["Collaborating_Country", "Joint_Pubs"])
    .sort_values(by="Joint_Pubs", ascending=False)
)

df["Share_%"] = (df["Joint_Pubs"] / total_pubs * 100).round(2)

# --------- SAVE OUTPUT ----------
output_file = "Stage3B_India_Country_Collaboration.csv"
df.to_csv(output_file, index=False)

print("\n✅ Stage 3B completed successfully!")
print(f"📄 Output saved as: {output_file}\n")

print(df.head(10))
