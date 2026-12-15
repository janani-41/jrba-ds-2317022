# Nesavu Handlooms — Data Science Assessment (`jrba-ds-2317022`)

End-to-end data wrangling, SQL KPI reporting, checkout A/B testing, weekly order forecasting, and automated `pytest` verification for Nesavu Handlooms.

## Setup & Installation

1. Clone the repository and open the folder:
   ```bash
   git clone [https://github.com/janani-41/jrba-ds-2317022.git](https://github.com/janani-41/jrba-ds-2317022.git)
   cd jrba-ds-2317022
Create and activate a virtual environment, then install dependencies:

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
How to Run
Run all commands from the repository's top folder:

Command	Purpose & Output
python analysis.py	Cleans data/orders.csv (1,212 raw rows to 1,196 clean rows), runs the 4 SQLite queries in queries.sql, prints KPIs, and generates out/orders_clean.csv, out/monthly_revenue.png, and out/late_by_courier.png.
python abtest.py	Evaluates the August 2025 checkout A/B test (data/experiment.csv) using SRM check, two-proportion z-test, Welch's revenue t-test, and Bonferroni-corrected device segment analysis.
python forecast.py	Splits data/weekly_orders.csv chronologically (88 train / 16 test weeks), compares OLS against an 8-week moving baseline, prints Pongal 2026 forecast (721, 95% PI 680–761), and saves out/forecast.png.
Running Automated Tests
Run the pytest suite covering stats_utils.py, analysis.py, abtest.py, and forecast.py:


python -m pytest -v

### Commit & Push

git add README.md
git commit -m "Update README with project overview, setup, and command table"
git push