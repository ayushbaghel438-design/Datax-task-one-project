"""Task 1 - Data Cleaning & Preprocessing (Pandas)
Run:  python clean_data.py
"""
import re, json
import numpy as np, pandas as pd

RAW, OUT, LOG = "data/raw_customers.csv", "data/cleaned_customers.csv", "data/change_log.json"
log = {}

# 1) LOAD ------------------------------------------------------------
df = pd.read_csv(RAW)
log["rows_raw"], log["cols_raw"] = len(df), df.shape[1]
log["nulls_before"] = int(df.isnull().sum().sum())

# 2) COLUMN NAMES: lowercase, no spaces/brackets ---------------------
def clean_col(c):
    c = c.strip().lower()
    c = re.sub(r"\(.*?\)", "", c)          # (k$), (1-100) hata do
    c = re.sub(r"[^a-z0-9]+", "_", c).strip("_")
    return c
df.columns = [clean_col(c) for c in df.columns]
df = df.rename(columns={"annual_income": "annual_income_k", "spending_score": "spending_score"})

# 3) FAKE-NULLS ko real NaN banao + text strip -----------------------
fake_null = ["", " ", "n/a", "na", "-", "none", "null", "nan"]
obj_cols = df.columns  # saare columns text ki tarah read hue hain
for c in obj_cols:
    df[c] = df[c].astype("string").str.strip()
    df.loc[df[c].str.lower().isin(fake_null), c] = pd.NA
log["nulls_after_fake_null_fix"] = int(df.isnull().sum().sum())

# 4) DUPLICATES ------------------------------------------------------
before = len(df)
df = df.drop_duplicates()
log["exact_duplicates_removed"] = before - len(df)
before = len(df)
df = df.dropna(subset=["customer_id"]).drop_duplicates(subset="customer_id", keep="first")
log["duplicate_customer_id_removed"] = before - len(df)

# 5) TEXT STANDARDIZATION --------------------------------------------
df["full_name"] = df["full_name"].str.title()
df["gender"] = df["gender"].str.lower().map(
    {"m": "Male", "male": "Male", "f": "Female", "female": "Female"})
country_map = {"india": "India", "ind": "India",
               "usa": "USA", "u.s.a": "USA", "us": "USA", "united states": "USA",
               "uk": "United Kingdom", "u.k.": "United Kingdom", "united kingdom": "United Kingdom",
               "canada": "Canada", "can": "Canada", "australia": "Australia", "aus": "Australia"}
df["country"] = df["country"].str.lower().map(country_map)
df["membership"] = df["membership"].str.title()
df["email"] = df["email"].str.lower()
log["unique_gender_after"] = sorted(df["gender"].dropna().unique().tolist())
log["unique_country_after"] = sorted(df["country"].dropna().unique().tolist())

# 6) NUMERIC CLEANING (age, income, score) ---------------------------
def to_num(s):
    return pd.to_numeric(s.astype("string").str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce").astype("float64")
df["age"] = to_num(df["age"])
inc = df["annual_income_k"].astype("string")
# "$45,000" -> 45 (k$) ; baaki already k$ me hain
is_dollar = inc.str.contains(r"\$", na=False)
df["annual_income_k"] = to_num(inc)
df.loc[is_dollar, "annual_income_k"] = df.loc[is_dollar, "annual_income_k"] / 1000
df["spending_score"] = to_num(df["spending_score"])
df["customer_id"] = to_num(df["customer_id"])

# 7) DATE -> datetime -> dd-mm-yyyy ----------------------------------
def parse_date(x):
    if pd.isna(x): return pd.NaT
    x = str(x)
    if re.match(r"^\d{4}/\d{2}/\d{2}$", x): return pd.to_datetime(x, format="%Y/%m/%d")
    if re.match(r"^\d{2}-\d{2}-\d{4}$", x): return pd.to_datetime(x, format="%d-%m-%Y")
    if re.match(r"^\d{2}/\d{2}/\d{4}$", x): return pd.to_datetime(x, format="%m/%d/%Y")
    if re.match(r"^\d{2} [A-Za-z]{3} \d{4}$", x): return pd.to_datetime(x, format="%d %b %Y")
    try: return pd.to_datetime(x, format="%B %d, %Y")
    except Exception: return pd.NaT
df["signup_date"] = df["signup_date"].apply(parse_date)
log["unparseable_dates"] = int(df["signup_date"].isnull().sum())

# 8) OUTLIERS ---------------------------------------------------------
# Age: valid range 18-100, baaki invalid -> NaN (baad me impute)
bad_age = ~df["age"].between(18, 100) & df["age"].notna()
log["invalid_age_set_to_nan"] = int(bad_age.sum())
df.loc[bad_age, "age"] = np.nan
# Income: IQR method se cap (winsorize) - data delete nahi karte
q1, q3 = df["annual_income_k"].quantile([.25, .75]); iqr = q3 - q1
lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
out_inc = (df["annual_income_k"] > hi) | (df["annual_income_k"] < lo)
log["income_outliers_capped"] = int(out_inc.sum()); log["income_upper_limit"] = round(float(hi), 1)
df["annual_income_k"] = df["annual_income_k"].clip(lo, hi)
df["spending_score"] = df["spending_score"].clip(1, 100)

# 9) MISSING VALUES ---------------------------------------------------
log["missing_before_imputation"] = df.isnull().sum().astype(int).to_dict()
for c in ["age", "annual_income_k", "spending_score"]:      # numeric -> median
    df[c] = df[c].fillna(df[c].median())
for c in ["gender", "country", "membership"]:               # categorical -> 'Unknown'
    df[c] = df[c].fillna("Unknown")
df["email"] = df["email"].fillna("not_provided")
df["signup_date"] = df["signup_date"].fillna(df["signup_date"].median())  # date -> median date
df = df.dropna(subset=["customer_id"])

# 10) DATA TYPES ------------------------------------------------------
df["customer_id"] = df["customer_id"].astype(int)
df["age"] = df["age"].round().astype(int)
df["annual_income_k"] = df["annual_income_k"].round(1)
df["spending_score"] = df["spending_score"].round().astype(int)
for c in ["full_name", "gender", "country", "membership", "email"]:
    df[c] = df[c].astype("string")
for c in ["gender", "country", "membership"]:
    df[c] = df[c].astype("category")

# 11) SAVE ------------------------------------------------------------
df = df.sort_values("customer_id").reset_index(drop=True)
log["rows_clean"], log["cols_clean"] = len(df), df.shape[1]
log["nulls_after"] = int(df.isnull().sum().sum())
log["dtypes_final"] = df.dtypes.astype(str).to_dict()
out = df.copy(); out["signup_date"] = out["signup_date"].dt.strftime("%d-%m-%Y")
out.to_csv(OUT, index=False)
json.dump(log, open(LOG, "w"), indent=2)
print(json.dumps(log, indent=2)); print(out.head())
