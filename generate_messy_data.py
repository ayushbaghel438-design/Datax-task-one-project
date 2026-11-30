"""Raw (messy) customer dataset banata hai - Kaggle 'Mall Customer Segmentation' jaisa.
Agar Kaggle dataset use karna ho to is file ki zaroorat nahi, seedha raw CSV data/ me rakho."""
import numpy as np, pandas as pd, random
rng = np.random.default_rng(42); random.seed(42)
n = 1000
first = ["Aarav","Vivaan","Aditya","Ananya","Diya","Isha","Rohan","Priya","Karan","Sneha","Rahul","Neha","Arjun","Pooja","Amit","Kavya","John","Emma","Liam","Olivia"]
last  = ["Sharma","Verma","Singh","Patel","Gupta","Reddy","Khan","Joshi","Smith","Brown","Johnson","Davis"]
ids = np.arange(1001, 1001+n)
names = [f"{random.choice(first)} {random.choice(last)}" for _ in range(n)]
gender = rng.choice(["Male","Female"], n)
age = rng.integers(18, 70, n).astype(object)
country = rng.choice(["India","USA","United Kingdom","Canada","Australia"], n, p=[.5,.2,.1,.1,.1])
income = rng.integers(15, 140, n).astype(object)
spend = rng.integers(1, 100, n).astype(object)
dates = pd.to_datetime("2022-01-01") + pd.to_timedelta(rng.integers(0, 1000, n), unit="D")
member = rng.choice(["Silver","Gold","Platinum"], n)
email = [f"{nm.split()[0].lower()}.{nm.split()[1].lower()}{i}@example.com" for nm,i in zip(names, ids)]
df = pd.DataFrame({"Customer ID":ids,"Full Name":names,"Gender ":gender,"Age":age,"Country":country,
    "Annual Income (k$)":income,"Spending Score (1-100)":spend,"Signup Date":dates,"Membership":member,"Email":email})
# ---- mess daalte hain ----
g_map = {"Male":["Male","male","M","m","MALE"," Male"],"Female":["Female","female","F","f","FEMALE","Female "]}
df["Gender "] = [random.choice(g_map[g]) for g in df["Gender "]]
c_map = {"India":["India","india","INDIA","IND","India "],"USA":["USA","U.S.A","United States","usa","US"],
 "United Kingdom":["United Kingdom","UK","uk","U.K."],"Canada":["Canada","canada","CAN"],"Australia":["Australia","AUS","australia"]}
df["Country"] = [random.choice(c_map[c]) if random.random()<.45 else c for c in df["Country"]]
fmts = ["%d-%m-%Y","%Y/%m/%d","%d %b %Y","%m/%d/%Y","%B %d, %Y"]
df["Signup Date"] = [d.strftime(random.choice(fmts)) for d in df["Signup Date"]]
df["Full Name"] = [("  "+x.upper()+" ") if random.random()<.1 else (x.lower() if random.random()<.1 else x) for x in df["Full Name"]]
for i in rng.choice(n, 40, replace=False): df.at[i,"Age"] = f"{df.at[i,'Age']} yrs"
for i in rng.choice(n, 30, replace=False): df.at[i,"Age"] = rng.choice([250, -5, 0, 999])
for i in rng.choice(n, 60, replace=False): df.at[i,"Annual Income (k$)"] = f"${df.at[i,'Annual Income (k$)']},000"
for i in rng.choice(n, 10, replace=False): df.at[i,"Annual Income (k$)"] = rng.choice([900, 1200])
for col, k in [("Age",50),("Annual Income (k$)",45),("Spending Score (1-100)",40),("Gender ",35),("Country",25),("Signup Date",30),("Email",60),("Membership",20)]:
    df.loc[rng.choice(n, k, replace=False), col] = rng.choice([np.nan, "", "N/A", "NA", "-"], k)
df = pd.concat([df, df.sample(45, random_state=1)], ignore_index=True)          # exact duplicates
dup_id = df.sample(15, random_state=2).copy(); dup_id["Spending Score (1-100)"] = 50  # same ID, thoda alag data
df = pd.concat([df, dup_id], ignore_index=True).sample(frac=1, random_state=3).reset_index(drop=True)
df.to_csv("data/raw_customers.csv", index=False)
print("Raw shape:", df.shape)
