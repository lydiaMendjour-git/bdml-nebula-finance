# Demo video script — NEBULA (about 4 minutes, English)

Before recording: open the app once (the first load can take a minute), then click **English** in the left sidebar. Keep the default filters.
For each page: 👉 what to show on screen, then 🎙️ what to say. Scroll slowly while you talk.

---

**1. Home & problem (~20 s)**
👉 Show the banner, the 5 KPI cards, then the risk-level donut and the map of France.
🎙️ "Hello, I'm presenting NEBULA, a dashboard that spots fragile companies early. I worked on almost 120,000 real French companies. Based on their latest accounts, 36% are at high or critical risk, and about 4% close down within two years. The map already shows that risk is not the same everywhere."

**2. Data & quality (~20 s)**
👉 Show the funnel, then the missing-values chart, then open "Sources".
🎙️ "All the data is public. Using the data.gouv.fr API, I collected 3.4 million balance sheets from INPI and joined them with Insee's Sirene company register. The funnel shows the cleaning: duplicates removed, a sample, and finally 352,619 financial years analysed. Here we see the missing values: almost a third of the accounts are partially confidential."

**3. Dashboard (~25 s)**
👉 Show the KPI cards with the red and green arrows, the donut, then CLICK a sector in the "Risk levels by sector" bars, then click "Clear sector selection".
🎙️ "In 2024, 29% of companies are at high or critical risk, and almost 9% have negative equity. The arrows compare with the previous year. If I click on a sector, the whole app is filtered on that sector."

**4. Trends (~20 s)**
👉 Show the small charts at the top, the stacked areas, then the flow diagram.
🎙️ "Here we follow the trends year by year. The share of at-risk companies falls by 3.7 points between 2020 and 2024. But the flow diagram shows that between 2023 and 2024, one company in five moved up at least one risk level."

**5. Client portfolio (~15 s)**
👉 Type a name in the search box, show the table, then the treemap of turnover at risk.
🎙️ "The portfolio ranks every company from the riskiest to the safest. I can search for a company, export the list, and see the turnover at risk by sector."

**6. Client sheet (~20 s)**
👉 Show the gauge, the radar, then the waterfall chart.
🎙️ "The company sheet shows the risk score on a gauge and the warning signs. The radar compares the company with its sector, and the waterfall explains what pushes its score up or down."

**7. Sectors & territories (~20 s)**
👉 Show the map, switch indicator with the buttons at the top, then CLICK a region in the bars at the bottom.
🎙️ "On the map, Seine-Saint-Denis ranks first with an average score of 46. I can switch indicators, and click on a region to filter the whole app."

**8. Benchmark (~15 s)**
👉 Show the "France = 100" bars, then the radar.
🎙️ "The benchmark compares sectors, regions or company sizes, with an index where France equals 100."

**9. ML model (~30 s)**
👉 Show the table of the 3 models, the ROC curves, the SHAP chart, then scroll down to the slider and move it.
🎙️ "I compared three models to predict a closure within 24 months: logistic regression, random forest and XGBoost. They were trained on 2020-2021 accounts and tested on 2022. XGBoost was selected, with an AUC of 0.72. The SHAP chart shows that repayment capacity matters most. With this slider, if we flag 10% of companies, we catch about a third of the closures."

**10. What-if simulator (~15 s)**
👉 Move a slider (for example "Equity ratio") and show the before/after gauges.
🎙️ "The simulator lets me change a company's ratios and immediately see the effect on its score."

**11. Segmentation (~15 s)**
👉 Show the profile map, then the profile radar.
🎙️ "With k-means clustering, I group companies into financial profiles. The 'Fragile' profile has the highest score, around 65."

**12. Alerts & reports (~20 s)**
👉 Show the 4 cards, the treemap, then the Pareto chart.
🎙️ "This page lists companies that are getting worse: in 2024, 9,791 alerts, including 1,141 companies whose equity turned negative. The treemap and the Pareto chart show that trade has the most alerts."

**13. Recommendations (~25 s)**
👉 Show the evidence-based findings, the "closure rate by signal" chart, then the list of recommendations.
🎙️ "The findings are computed automatically. The most serious signal is a turnover drop of 30% or more: 7.7% of these companies close, versus 3.9% on average. Negative equity comes next, at 6.6%. So I recommend enhanced monitoring of critical companies, an automatic alert on these signals, and targeted follow-up of the most exposed sectors and departments."

**14. Methodology (~15 s)**
👉 Show the pipeline diagram, then in the left sidebar switch to Français and to light mode.
🎙️ "Finally, this diagram sums up the whole pipeline, from the API to the score. The app is available in French and English, in dark or light mode. The score is a decision-support tool, to be combined with human analysis. Thank you!"
