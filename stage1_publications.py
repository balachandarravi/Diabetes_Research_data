import requests
import pandas as pd
import time

# =========================
# CONFIGURATION
# =========================
TOPIC_ID = "T10560"       # Diabetes Mellitus
START_YEAR = 2015
END_YEAR = 2024
EMAIL = "test@example.com"
BASE_URL = "https://api.openalex.org/works"
PER_PAGE = 200
SLEEP_TIME = 0.15        # polite delay

# =========================
# FUNCTION: fetch year-wise papers
# =========================
def fetch_yearly_stats(year, country_code=None):
    """
    Fetch total publications and total citations for a given year.
    """
    filter_params = (
        f"topics.id:{TOPIC_ID},"
        f"from_publication_date:{year}-01-01,"
        f"to_publication_date:{year}-12-31"
    )

    if country_code:
        filter_params += f",authorships.countries:{country_code}"

    params = {
        "filter": filter_params,
        "per-page": PER_PAGE,
        "mailto": EMAIL
    }

    cursor = "*"
    total_pubs = 0
    total_cits = 0

    while cursor:
        params["cursor"] = cursor
        r = requests.get(BASE_URL, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()

        results = data.get("results", [])
        if not results:
            break

        for paper in results:
            total_pubs += 1
            total_cits += paper.get("cited_by_count", 0)

        cursor = data.get("meta", {}).get("next_cursor")
        time.sleep(SLEEP_TIME)

    return total_pubs, total_cits

# =========================
# MAIN EXECUTION
# =========================
print("\n--- Stage 2B: TRUE Citation Impact Analysis ---\n")

records = []

for year in range(START_YEAR, END_YEAR + 1):
    print(f"Processing year {year}...")

    w_pubs, w_cits = fetch_yearly_stats(year)
    i_pubs, i_cits = fetch_yearly_stats(year, "IN")
    c_pubs, c_cits = fetch_yearly_stats(year, "CN")

    records.append({
        "Year": year,
        "World_Pubs": w_pubs,
        "World_Cits": w_cits,
        "India_Pubs": i_pubs,
        "India_Cits": i_cits,
        "China_Pubs": c_pubs,
        "China_Cits": c_cits
    })

# =========================
# BUILD DATAFRAME
# =========================
df = pd.DataFrame(records)

def safe_div(a, b):
    return round(a / b, 3) if b != 0 else 0

df["World_CPP"] = df.apply(lambda x: safe_div(x["World_Cits"], x["World_Pubs"]), axis=1)
df["India_CPP"] = df.apply(lambda x: safe_div(x["India_Cits"], x["India_Pubs"]), axis=1)
df["China_CPP"] = df.apply(lambda x: safe_div(x["China_Cits"], x["China_Pubs"]), axis=1)

df["India_RCI"] = df.apply(lambda x: safe_div(x["India_CPP"], x["World_CPP"]), axis=1)
df["China_RCI"] = df.apply(lambda x: safe_div(x["China_CPP"], x["World_CPP"]), axis=1)

# =========================
# OUTPUT
# =========================
print("\nFinal Scientometric Table — TRUE Impact (Stage 2B)")
print("=" * 130)

cols = [
    "Year",
    "World_Pubs", "World_CPP",
    "India_Pubs", "India_CPP", "India_RCI",
    "China_Pubs", "China_CPP", "China_RCI"
]

print(df[cols].to_string(index=False))
print("=" * 130)

df.to_csv("stage2B_true_citation_impact.csv", index=False)

print("\nSaved file: stage2B_true_citation_impact.csv")
print("Data source: OpenAlex | Topic:", TOPIC_ID)
