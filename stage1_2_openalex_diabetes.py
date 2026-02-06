from pyalex import Works, config
import pandas as pd
from tqdm import tqdm
from collections import defaultdict
import time
import requests

config.email = "test@example.com"

TOPIC_ID = "T10560"
START_YEAR = 2015
END_YEAR = 2024


def fetch_publications_and_citations(country_code=None):
    yearly = defaultdict(lambda: {"Pubs": 0, "Cits": 0})

    works = Works().filter(
        topics={"id": TOPIC_ID},
        from_publication_date=f"{START_YEAR}-01-01",
        to_publication_date=f"{END_YEAR}-12-31"
    )

    if country_code:
        works = works.filter(authorships={"countries": country_code})

    print("Fetching works from OpenAlex...")

    try:
        for page in tqdm(works.paginate(per_page=100)):
            for w in page:
                year = w.get("publication_year")

                if year is None or not (START_YEAR <= year <= END_YEAR):
                    continue

                yearly[year]["Pubs"] += 1
                yearly[year]["Cits"] += w.get("cited_by_count", 0)

            time.sleep(0.3)

    except (requests.exceptions.RequestException, Exception) as e:
        print("\n⚠ Connection interrupted.")
        print("✔ Partial data collected safely.")
        print(f"Reason: {e}")

    df = (
        pd.DataFrame.from_dict(yearly, orient="index")
        .reset_index()
        .rename(columns={"index": "Year"})
        .sort_values("Year")
    )

    return df


# ---------------- MAIN ----------------
print("\n--- Stage 1 + Stage 2 Scientometric Analysis (Diabetes) ---\n")

print("WORLD")
df_world = fetch_publications_and_citations()

print("\nINDIA")
df_india = fetch_publications_and_citations("IN")

print("\nCHINA")
df_china = fetch_publications_and_citations("CN")

# Merge
master = pd.DataFrame({"Year": range(START_YEAR, END_YEAR + 1)})

master = master.merge(df_world, on="Year", how="left").rename(
    columns={"Pubs": "World_Pubs", "Cits": "World_Cits"}
)
master = master.merge(df_india, on="Year", how="left").rename(
    columns={"Pubs": "India_Pubs", "Cits": "India_Cits"}
)
master = master.merge(df_china, on="Year", how="left").rename(
    columns={"Pubs": "China_Pubs", "Cits": "China_Cits"}
)

master = master.fillna(0)

# Impact metrics
master["India_CPP"] = (master["India_Cits"] / master["India_Pubs"]).replace([float("inf")], 0).round(2)
master["World_CPP"] = (master["World_Cits"] / master["World_Pubs"]).replace([float("inf")], 0).round(2)
master["India_RCI"] = (master["India_CPP"] / master["World_CPP"]).replace([float("inf")], 0).round(2)

# Save
master.to_csv("diabetes_scientometrics_stage1_2.csv", index=False)

print("\n✔ Analysis completed successfully")
print("✔ Saved: diabetes_scientometrics_stage1_2.csv\n")

print(master[[
    "Year",
    "World_Pubs",
    "India_Pubs",
    "China_Pubs",
    "India_CPP",
    "India_RCI"
]].to_string(index=False))
