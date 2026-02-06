from pyalex import Works, config
import pandas as pd
from collections import defaultdict, Counter
from tqdm import tqdm

# ---------------- CONFIG ----------------
TOPIC_ID = "T10560"   # Diabetes
START_YEAR = 2015
END_YEAR = 2024
EMAIL = "test@example.com"

config.email = EMAIL

print("\n>>> Stage 4B: Indian Institution – International Collaboration <<<\n")

def fetch_institutional_collaboration():

    works = Works().filter(
        **{
            "topics.id": TOPIC_ID,
            "from_publication_date": f"{START_YEAR}-01-01",
            "to_publication_date": f"{END_YEAR}-12-31",
            "authorships.countries": "IN"
        }
    ).paginate(per_page=200)

    inst_collab_count = defaultdict(int)
    inst_partner_countries = defaultdict(list)

    for page in tqdm(works):
        for w in page:

            indian_insts = set()
            foreign_countries = set()

            for auth in w.get("authorships", []):
                countries = auth.get("countries", [])

                for inst in auth.get("institutions", []):
                    if inst.get("country_code") == "IN":
                        indian_insts.add(inst.get("display_name"))
                    else:
                        for c in countries:
                            foreign_countries.add(c)

            if foreign_countries:
                for inst in indian_insts:
                    inst_collab_count[inst] += 1
                    inst_partner_countries[inst].extend(foreign_countries)

    rows = []
    for inst, count in inst_collab_count.items():
        top_country = Counter(inst_partner_countries[inst]).most_common(1)[0][0]
        rows.append([inst, count, top_country])

    df = pd.DataFrame(
        rows,
        columns=["Institution", "International_Collab_Papers", "Top_Collab_Country"]
    )

    return df.sort_values("International_Collab_Papers", ascending=False)


# ---------------- RUN ----------------
df = fetch_institutional_collaboration()

if df.empty:
    print("⚠ No data returned.")
else:
    df.to_excel("Stage4B_Indian_Institution_International_Collab.xlsx", index=False)
    print("\n✅ Stage 4B completed!")
    print("📁 Output saved: Stage4B_Indian_Institution_International_Collab.xlsx")
 