# Which orders should a delivery team review first?

[中文说明](README.zh-CN.md) · [English report](https://angelblue1119.github.io/olist-delivery-risk/report.html) · [Slides](Delivery.pptx) · [Bilingual dashboard](https://angelblue1119.github.io/olist-delivery-risk/)

**Python · Supply chain analytics · scikit-learn · Monte Carlo simulation**

![Daily review comparison showing 154 late orders found with shortest promise, 124 with logistic regression, 88 with random forest and 67.1 on average at random](comparison.svg)

A Brazilian e-commerce team has enough time to review one order in ten each day. Would a machine learning model find more late deliveries than a simple rule?

**The shortest delivery promises led in this historical test.** With the same 1,857 checks, this rule identified 30 more late orders than logistic regression. The rule was added after inspecting model results, so a fresh test is needed.

| Daily review strategy | Late orders found | Share of 672 late orders |
|---|---:|---:|
| Shortest promised window first | 154 | 22.9% |
| Logistic regression | 124 | 18.5% |
| Random forest | 88 | 13.1% |
| Random selection, mean of 2,000 simulations | 67.1 | 10.0% |

Only 8.29% of orders flagged by the leading rule were late. Before committing staff time, test the rule prospectively and compare outreach with normal service. The analysis measures detection. The effect on delivery times or costs remains unknown.

## Study design

- Collapse 112,650 item rows to order level and verify customer and seller joins. Count a delivery as late only after the promised calendar day.
- Fit on 71,023 orders placed before May 2018 and delivered before June. Evaluate 18,603 eligible delivered orders placed in June–August 2018. Excluding undelivered orders limits applicability to live queues.
- Use purchase information and the recorded promise, assuming it was available at checkout. Compare daily top-ranked lists at 5%, 10%, 20% and 30% capacity.
- Review [discrimination and calibration](metrics.csv), [workload simulations](capacity.csv), [monthly segments](segments.csv) and [audit counts](audit.json). Both fitted models had higher Brier error than the training-rate baseline.

## Reproduce locally

Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) separately. Keep the original ZIP outside the repository. Use Python 3.13 in a virtual environment.

```sh
python -m pip install -r requirements.txt
python analysis.py /path/to/olist.zip
python check.py
python build_site.py
```

The analysis overwrites the CSV and JSON outputs. The site builder reads the aggregate files and refreshes the comparison chart and bilingual dashboard for this study. Open `docs/index.html` locally. The report, slides and original Chinese dashboard are static snapshots. For GitHub Pages, use the `main` branch and `/docs` directory.

## Provenance

Educational portfolio study of public, anonymized data from Olist. AI assisted with code, analysis and writing. No affiliation with Olist. No production deployment or independently verified business impact. The [source dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and the adapted data and charts in this project are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes include joins, filtering, derived variables, aggregation and simulation. No raw order records are included.
