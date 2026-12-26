# zippto-night-owl-analysis
End-to-end unit economics, data quality audit, and A/B test analysis evaluating the profitability of Zippto's midnight-to-4 AM grocery delivery launch.


# Zippto Night Owl: Unit Economics & Experiment Analysis Report

- **Live Interactive Dashboard:** https://zippto-night-owl-rishav.streamlit.app/
- **GitHub Repository:** https://github.com

---

## M6. Executive CFO Memo (1-Page Decision Brief)

**TO:** Chief Financial Officer (CFO), Zippto  
**FROM:** Data Analytics Team  
**DATE:** December 2026  
**SUBJECT:** Decision on Midnight-to-4 AM ("Night Owl") Operations & Free-Delivery Subsidy  

### Executive Decision
**1. Immediately discontinue the blanket Free-Delivery subsidy for night orders.**  
**2. Continue Night Owl operations in Bengaluru and Mumbai (with a ₹499 minimum order value), while pausing or consolidating dark stores in Hyderabad and Gurugram until night order density improves.**

### Three Pieces of Evidence
1. **Variable Unit Economics Are Positive, But Fixed Store Overhead Drives Losses:**  
   At the order level, night deliveries generate **+₹45.86/order** in contribution margin after rider (₹58) and packaging (₹7) costs. However, spreading the **₹2,300/night fixed store cost** across 16 night-enabled stores over 56 nights (₹20,60,800 total) pushes net night contribution margin to **-₹24.37/order** (-₹7,15,102 total net loss over 8 weeks). By contrast, daytime orders yield **+₹94.87/order**.
2. **Severe City-Level Divergence:**  
   Losses are heavily concentrated in low-volume cities. **Bengaluru (-₹4.70/order)** and **Mumbai (-₹12.35/order)** are near breakeven (~170–180 orders/night across 4 stores), whereas **Hyderabad (-₹54.67/order)** and **Gurugram (-₹53.49/order)** burn over ₹50 per order because fixed store costs are spread over ~90 orders/night.
3. **Free Delivery Failed to Build a Habit and Destroyed Margin:**  
   While the `free_delivery` experiment generated an overall **+14.85% lift** in night orders per assigned user (`0.7467` vs `0.6501`, `p = 1.66e-10`), it did **not** attract new night users (conversion `21.53%` vs `21.18%`, `p = 0.377`) or increase basket size (AOV `₹475.54` vs `₹474.54`, `p = 0.707`). Worse, the lift exhibited a steep **novelty decay**—dropping from **+36.57% in Week 9 to -0.03% by Week 16**—while reducing contribution margin per user by **-33.13%** (`₹25.70` vs `₹38.44` before store cost). Night users also showed **zero daytime halo effect** (`3.44` post-launch day orders/user for both night and non-night users).

### Key Risks & Mitigations
* **Volume Drop Risk upon Removing Free Delivery:** Removing the ₹15 fee waiver may reduce repeat frequency among price-sensitive night buyers. *Mitigation:* Replace blanket free delivery with a **₹499 minimum order value (MOV)** threshold for free delivery (up from current ₹475 night AOV) to lift gross margin per basket.
* **Customer Churn in Paused Cities:** Shutting all 4 night stores in Hyderabad and Gurugram abruptly may alienate high-frequency night regulars (85.72% repeat rate). *Mitigation:* Consolidate to **1–2 central hub stores per city** with wider delivery radii rather than running 4 under-utilized stores.

---

## M1. Data Quality Audit & Fixes

| Dataset / Issue | Affected Rows | Root Cause & Fix Applied | Before -> After Count |
| :--- | :--- | :--- | :--- |
| **Mixed UTC & IST Timestamps (`orders.csv`)** | **102,224** rows in UTC (`Z` suffix); **238,025** in naive IST | `legacy_pos` logged timestamps in UTC (`...Z`), while `app` logged IST. Converted UTC rows to `Asia/Kolkata` (+5:30 IST) before applying the `00:00–04:00 IST` window. | `340,249` raw timestamps -> `0` null timestamps after IST standardization |
| **Test Orders (`orders.csv`)** | **917** rows | Identified via `is_test == True`, `order_id` starting with `T`, or `customer_id` starting with `C_TEST`. Excluded prior to deduplication. | `340,249` -> `339,332` valid non-test rows |
| **Refunds as Separate Negative Rows (`orders.csv`)** | **10,128** rows (`status == REFUNDED`, `gmv < 0`) | Refund rows carry a `-R` suffix on `order_id` (e.g., `O0306630-R`). Separated before deduplication and linked via stripped `orig_order_id`. | `10,128` raw refund rows -> `10,055` unique valid refunds linked (`73` exact duplicates removed) |
| **Duplicate Order Rows (`orders.csv`)** | **3,562** positive order rows | Cross-system sync duplicates between `app` and `legacy_pos` for the same `order_id`. Deduplicated keeping `app` record. | `329,204` positive rows -> `325,642` unique orders (`316,981` `DELIVERED`, `8,661` `CANCELLED`) |
| **City Spelling Variants (`orders.csv`)** | **102,359** non-canonical rows | Standardized `Bombay` -> `Mumbai`, `Bangalore`/`BLR`/`bengaluru` -> `Bengaluru`, `Gurgaon`/`gurugram` -> `Gurugram`, `Hyd`/`hyderabad` -> `Hyderabad`. | `13` raw city strings -> `4` canonical cities |
| **Master Tables (`customers`, `stores`, `riders`, `cost_riders`, `exp`)** | `0` duplicates / `0` nulls | Audited all 5 dimension tables; enforced `dayfirst=True` date parsing on `DD-MM-YYYY` dates and preserved boolean/numeric dtypes. | `42,000` customers, `28` stores (`16` night-enabled), `240` riders, `24` hours, `42,000` experiment users |

---

## M2. Unit Economics Build-Up (Since Launch: Weeks 9–16)

| Hour Band | Orders | Avg Net GMV (₹) | Avg Net Revenue (₹) | Avg Variable Cost (₹) | CM Before Store Cost (₹) | Fixed Store Cost / Order (₹) | Net Contribution Margin / Order (₹) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **00:00–04:00 (Night)** | 29,343 | ₹462.13 | ₹110.86 | ₹65.00 | **+₹45.86** | ₹70.23 | **-₹24.37** |
| **04:00–12:00 (Morning)** | 30,545 | ₹562.70 | ₹136.24 | ₹41.00 | **+₹95.24** | ₹0.00 | **+₹95.24** |
| **12:00–18:00 (Afternoon)** | 49,634 | ₹566.86 | ₹137.13 | ₹41.00 | **+₹96.13** | ₹0.00 | **+₹96.13** |
| **18:00–24:00 (Evening)** | 64,204 | ₹564.28 | ₹136.55 | ₹42.83 | **+₹93.73** | ₹0.00 | **+₹93.73** |

### Night Contribution Margin by City (Since Launch)

| City | Night Orders | Night-Enabled Stores | CM Before Store Cost (₹) | Fixed Night Store Cost (₹) | Total Night CM (₹) | Net CM / Night Order (₹) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bengaluru** | 10,070 | 4 | ₹4,67,873.64 | ₹5,15,200.00 | -₹47,326.36 | **-₹4.70** |
| **Mumbai** | 8,973 | 4 | ₹4,04,367.85 | ₹5,15,200.00 | -₹1,10,832.15 | **-₹12.35** |
| **Gurugram** | 5,239 | 4 | ₹2,34,956.73 | ₹5,15,200.00 | -₹2,80,243.27 | **-₹53.49** |
| **Hyderabad** | 5,061 | 4 | ₹2,38,499.58 | ₹5,15,200.00 | -₹2,76,700.42 | **-₹54.67** |

---

## M3. The 12 Business Questions — Answer Table

| # | Question | Answer | Python / Pandas Query Logic |
| :--- | :--- | :--- | :--- |
| **1** | How many delivered orders are there after cleaning (all 16 weeks)? | **316,981** | `len(orders_clean)` after removing test rows, separating `-R` refunds, deduplicating `order_id`, and filtering `status == 'DELIVERED'`. |
| **2** | What is the net GMV (GMV minus refunds) by city since launch? Rank the cities. | **1. Bengaluru:** ₹32,121,169.32<br>**2. Mumbai:** ₹29,161,178.50<br>**3. Gurugram:** ₹17,015,338.94<br>**4. Hyderabad:** ₹16,814,771.92 | `launch_orders.groupby('city')['net_gmv'].sum().sort_values(ascending=False)` where `net_gmv = gmv + refund_gmv`. |
| **3** | What share of orders since launch are night orders (%)? | **16.89%** (29,343 / 173,726) | `(launch_orders['day_part'] == 'Night').mean() * 100` where `Night` is `00:00 <= hour < 04:00 IST`. |
| **4** | What is the average order value (GMV) of night and day orders since launch? | **Night:** ₹475.08<br>**Day:** ₹575.30 | `launch_orders.groupby('day_part')['gmv'].mean()` |
| **5** | What is the on-time % (delivered within promised minutes) for night and day orders since launch? | **Night:** 80.31%<br>**Day:** 66.58% | `(launch_orders['delivered_minutes'] <= launch_orders['promised_minutes']).groupby(launch_orders['day_part']).mean() * 100` |
| **6** | What is the contribution margin per order for night and day orders since launch? | **Night:** -₹24.37<br>**Day:** +₹94.87 | `(sum(net_rev - var_cost) - (16 * 56 * 2300)) / orders` for Night; `(sum(net_rev - var_cost)) / orders` for Day. |
| **7** | Which city has the most negative contribution margin per night order? | **Hyderabad** (-₹54.67 / order) | City-level `(sum(cm_before_store) - (4 * 56 * 2300)) / night_orders`. |
| **8** | What is the night repeat rate (% of night customers with 2+ night orders since launch)? | **85.72%** (7,687 / 8,968 customers) | `(night_orders.groupby('customer_id')['order_id'].count() >= 2).mean() * 100` |
| **9** | What is the refund rate (refunded GMV as % of GMV) for night and day orders since launch? | **Night:** 2.73%<br>**Day:** 1.82% | `(abs(sum(refund_gmv)) / sum(gmv)) * 100` grouped by `day_part`. |
| **10** | How many duplicate order rows did you remove? | **3,562** order duplicates *(plus 73 exact refund duplicates = 3,635 total)* | `before_dedup_orders - len(orders_pos.drop_duplicates(subset=['order_id']))` |
| **11** | How many raw rows have timestamps stamped in UTC? | **102,224** | `raw_orders['created_at'].str.strip().str.endswith('Z').sum()` |
| **12** | Experiment: night orders per assigned user in free-delivery vs control since launch, and % lift? | **Free-delivery:** 0.7467 (15,754 / 21,098)<br>**Control:** 0.6501 (13,589 / 20,902)<br>**Lift:** **+14.85%** | Left-join `experiment_assignment.csv` with `night_orders` counts per user, compute group means, and `(treat - ctrl) / ctrl * 100`. |

---

## M4. A/B Experiment Statistical Readout (`free_delivery` vs `control`)

* **Randomisation & SRM Check:** `21,098` (`free_delivery`) vs `20,902` (`control`); Chi-square SRM `p = 0.3389` (no sample ratio mismatch). Pre-launch order frequency (`3.41` vs `3.41` orders/user) and city proportions are balanced across both groups.
* **Statistical Significance & Confidence Intervals (Welch's t-test):**

| Metric | Control | Free Delivery | Diff | Lift % | 95% CI | p-value |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

