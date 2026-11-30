# Summary of Changes (Task 1)

- **Rows:** 1060 -> 1000 (45 exact duplicates + 15 duplicate Customer IDs removed)
- **Columns renamed:** `Customer ID, Full Name, Gender , Age, Country, Annual Income (k$), Spending Score (1-100), Signup Date, Membership, Email` -> `customer_id, full_name, gender, age, country, annual_income_k, spending_score, signup_date, membership, email`
- **Missing values filled:** age 80, email 60, income 45, spending_score 40, gender 35, signup_date 30, country 25, membership 20 (total 335 cells across 8 columns; 0 nulls remain)
- **Standardized:** gender (2 values), country (5 values), names (Title Case), email (lowercase)
- **Converted to numeric:** age (`"34 yrs"`), annual income (`"$45,000"` -> 45)
- **Dates:** 5 mixed formats -> `dd-mm-yyyy` (datetime internally)
- **Outliers:** 30 invalid ages set to NaN then imputed; 8 income outliers capped at 202k (IQR rule)
- **Final dtypes:** int (customer_id, age, spending_score), float (annual_income_k), datetime (signup_date), category (gender, country, membership), string (full_name, email)
