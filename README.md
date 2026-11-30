# Datax-task-one-project
# Task 1: Data Cleaning and Preprocessing

**Internship:** Data Analyst | **Tools:** Python (Pandas, NumPy), Jupyter Notebook

## Objective
Ek raw (messy) customer dataset ko clean aur analysis-ready banana: nulls, duplicates, inconsistent formats aur galat data types fix karna.

## Dataset
`data/raw_customers.csv` - 1060 rows x 10 columns (Mall Customer Segmentation style). Dataset jaan-boojhkar messy banaya gaya hai (`generate_messy_data.py`) taaki saari common problems dikhein. Koi bhi Kaggle dataset (Customer Personality Analysis, Mall Customers, etc.) is pipeline me thode column-name changes ke saath chal sakta hai.

## Project Structure
```
task1-data-cleaning/
├── data/
│   ├── raw_customers.csv        # messy input
│   ├── cleaned_customers.csv    # final output
│   └── change_log.json          # har step ke numbers
├── data_cleaning.ipynb          # step-by-step notebook (outputs ke saath)
├── clean_data.py                # same pipeline, script form
├── generate_messy_data.py       # raw data generator
├── SUMMARY_OF_CHANGES.md
└── README.md
```

## Problems Found and Fixes
| # | Problem | Fix |
|---|---|---|
| 1 | Column names me spaces/capitals/brackets (`Gender `, `Annual Income (k$)`) | lowercase + underscore (`gender`, `annual_income_k`) |
| 2 | Fake nulls (`N/A`, `NA`, `-`, blank) | Real `NaN` me convert kiya |
| 3 | 45 exact duplicate rows + 15 duplicate Customer IDs | `drop_duplicates()` (full row, phir `customer_id`) |
| 4 | Gender: `M, m, male, MALE, F, female...` | Sirf `Male` / `Female` |
| 5 | Country: `IND, india, U.S.A, UK...` | 5 standard names |
| 6 | Name me extra spaces / UPPER / lower | `strip()` + `title()` |
| 7 | Age `"34 yrs"`, Income `"$45,000"` (text) | Regex se numeric, `$45,000` -> `45` (k$) |
| 8 | Date 5 alag formats | `datetime` -> `dd-mm-yyyy` |
| 9 | Age = 250, -5, 0, 999; Income 900-1200 | Age: invalid -> NaN -> median; Income: IQR cap (upper limit 202) |
| 10 | Missing values | Numeric = median, Categorical = `Unknown`, Email = `not_provided`, Date = median date |
| 11 | Wrong dtypes | `customer_id`, `age`, `spending_score` = int; categorical columns = `category`; date = datetime |

## Result
| Metric | Before | After |
|---|---|---|
| Rows | 1060 | 1000 |
| Null values | 324 (after fake-null fix) | 0 |
| Duplicates | 60 | 0 |
| Date formats | 5 | 1 (`dd-mm-yyyy`) |

## How to Run
```bash
pip install pandas numpy jupyter
python generate_messy_data.py   # optional
python clean_data.py
# ya notebook: jupyter notebook data_cleaning.ipynb
```

## Key Learnings
- Missing values ke liye median outliers se safe hota hai.
- Outliers ko delete karne ki jagah cap karna better hai (data loss nahi hota).
- Cleaning ke baad hamesha validation karo (nulls = 0, unique ID, valid ranges).
