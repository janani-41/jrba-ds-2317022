# A/B Test Decision Memo: One-Page Checkout

**To:** Mr. Senthil Kumar, Owner, Nesavu Handlooms  
**From:** Janani, Trainee Data Scientist  
**Subject:** August 2025 One-Page Checkout Experiment Results  

## 1. Question
Did the new one-page checkout (Group B) increase the share of website visitors who place an order compared to the old checkout (Group A), and did it bring in higher revenue per visitor?

## 2. Was the test fair and big enough?
Yes. Before the test, we calculated that at least **10,317 users per group** were needed to reliably detect a +0.80 percentage point lift from a 4.00% baseline (at 80% power and 5% significance). Over 4 weeks, we collected **12,018 users in Group A** and **11,982 users in Group B**, exceeding the required sample size. The Sample Ratio Mismatch (SRM) check gave a **p-value of 0.8162** (well above the 0.01 threshold), confirming that the 50/50 random traffic split worked fairly without technical bias.

## 3. Results

| Metric | Old Checkout (A) | New Checkout (B) | Lift / Difference | 95% Confidence Interval | p-value |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Users** | 12,018 | 11,982 | -36 users | — | 0.8162 (SRM) |
| **Conversion Rate** | 3.88% | 4.63% | +0.75 percentage points | +0.24 to +1.27 points | 0.0038 |
| **Revenue per User** | Rs 78.45 | Rs 81.56 | +Rs 3.11 | — | 0.5886 |

Overall conversion rose by **+0.75 percentage points** ($z = 2.896$, $p = 0.0038$), and the entire 95% confidence interval (+0.24 to +1.27 points) sits cleanly above zero. However, average revenue per user increased by only **Rs 3.11** ($p = 0.5886$), which is not statistically significant because buyers on the new checkout spent slightly less per order on average.

## 4. Segments
Breaking down conversion by device shows different patterns across platforms:
* **Android (14,226 users):** Conversion jumped from 3.43% to 4.70% (+1.26 points, $p = 0.0001$, Bonferroni $p = 0.0003$), driving most of the overall gain.
* **Desktop (6,003 users):** Conversion rose from 4.46% to 5.29% (+0.83 points, $p = 0.1343$, Bonferroni $p = 0.4029$), a positive direction but not statistically significant.
* **iOS (3,771 users):** Conversion appeared to drop from 4.63% to 3.31% (-1.32 points, raw $p = 0.0384$). Because we checked 3 device segments simultaneously, false positives become more likely; after applying the **Bonferroni correction**, the iOS p-value rises to **0.1152** (not statistically reliable).

## 5. Recommendation
**Roll out the new one-page checkout to Android and Desktop users, and run a targeted follow-up check on iOS.** The overall conversion gain (+0.75 points) is statistically solid and strongly validated on Android. While the apparent iOS drop is not statistically reliable after Bonferroni correction, we should inspect the iOS checkout layout for any Safari-specific UI friction and monitor iOS conversion and average order value (AOV) closely over the next two weeks before making a permanent global change.

## 6. Limits
* **No significant revenue lift:** Higher conversion did not translate into statistically significant revenue per visitor ($p = 0.5886$), suggesting new buyers may be purchasing lower-priced items or using fewer add-ons.
* **Non-festival period:** The 4-week test ran in August; buyer behavior and cart sizes during peak festival rushes (such as Deepavali or Pongal) could differ.
* **Short-term metric only:** The experiment measured immediate checkout completion and did not track order returns, cancellations, or repeat purchases.