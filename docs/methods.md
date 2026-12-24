# How I checked the pipeline

[Case study](Uncle_Joes_Case_Study.pdf) · [Project overview](../README.md) · [Aggregate data](../data/README.md)

## 1. Keep order totals and line items separate

An order can contain several drinks. If I join its total to every drink and then sum that column, I overstate revenue. I kept orders and line items at their own levels of detail, standardized sizes and prices, and kept the source identifier during cleaning. Daily order reconciliation used the source and business date. The forecast comparison used summed item sales by date.

Cloud Storage received files, Eventarc delivered file events and Cloud Run loaded sales into BigQuery. I retained raw data to make the clean tables auditable. The reported daily comparison produced these results.

| POS system | Days checked | Order count differences | Sales total differences |
|---|---:|---:|---:|
| Cornfield | 377 | 0 | 0 |
| JoePOS | 377 | 0 | 0 |
| Wabash | 377 | 0 | 0 |

These systems cover the same period. Matching counts and dollars can still hide offsetting mistakes. The [offline example](../demo/README.md) uses an independent closing report, includes missing groups on either side and tests a case where two errors cancel out. It uses a smaller store-by-day example.

### Why the highest sales total needs context

The November 8 [order snapshot](../data/pos.csv) summarizes 387,452 order rows and $3,966,591.67 in simulated sales. JoePOS recorded 173,315 orders and Wabash recorded 87,865. Their sales ratio of about 1.97 is almost exactly the order count ratio. The average order value across all systems was $10.24, calculated from unrounded totals.

![Order counts and average order value for three systems](../assets/sales.svg)

The system names identify data sources. They do not identify a controlled comparison of stores or establish the effect of choosing a particular point-of-sale product. I would next divide sales by active store-days for each system. That breakdown is unavailable here.

## 2. Use separate signals for alerts and explanations

Live sales and reviews arrived through Pub/Sub. On November 16, I compared a deduplicated set of stream records with the combined sales view. Both returned 1,829 sale lines and $10,677.77. A location check returned 65 store rows and 65 distinct stores with no blank city or state values.

The store report compared the latest three days of sales with the store’s own history. A quiet feed could make sales look weak even when registers were busy. I would establish that the stream was healthy before recommending staffing changes.

For customer feedback I used the rating field directly. Every 15 minutes, a scheduled query counted distinct one-star review IDs by store over the preceding 60 minutes. Each store with at least two qualified. Cloud Monitoring watched the number of result rows and opened an incident when this was positive.

| Sylvania, December 3, 2026 (Eastern) | Evidence |
|---|---|
| 2:12:37 pm | First one-star review in the eight-review extract |
| 2:22 pm | Reconstructed window contained 2 one-star reviews |
| 2:36:59 pm | Last one-star review in the extract, 24 minutes 22 seconds after the first |
| 2:37 pm | Reconstructed window contained 8 |
| 2:44 pm | Monitoring incident opened |

### Would a stricter threshold have helped?

Before the incident, the largest count I found was a single one-star review at any store in a rolling hour. I used two as an initial trigger. A higher threshold would have postponed the first qualifying check in this case. That single case cannot determine the best threshold for the chain.

| Minimum count | 2:22 pm, count 2 | 2:37 pm, count 8 |
| --- | --- | --- |
| 2 | Qualifies | Qualifies |
| 3 through 8 | Below threshold | Qualifies |
| 9 | Below threshold | Below threshold |

These two rows of [saved checks](../data/incident.csv) are retrospective. The original scheduled SQL counted distinct IDs. The separate eight-row incident export omits IDs, so I could cross-check the timing and topics but could not repeat ID-based deduplication on the extract. In a longer pilot, I would log confirmed service issues, repeat notifications and missed incidents before revising the rule.

A reconstructed window is a count from saved timestamps. It cannot establish email delivery latency. Store identity and the text of a complaint play different roles. The count identifies a store to investigate. The comments help a manager decide what to check. No operational improvement was measured.

## 3. Check model labels against human judgments

I assigned a sentiment and a primary topic to 50 reviews before comparing the results with Gemini. One customer briefly discussed staff friendliness and then described a nearby order mix-up. When neither issue had priority, my labeling rule chose the first specific observation. Clarifying that short service comments count changed this example from order accuracy to staff interactions.

| Match to my original labels | First prompt | Revised prompt | Change |
|---|---:|---:|---:|
| Sentiment | 50/50 | 50/50 | 0 percentage points |
| Main topic | 46/50 | 48/50 | +4 percentage points |

On inspection, I attributed two of the original four topic disagreements to my own labels, one to the model and one to an ambiguous example. Both versions used the same sample. I would check ten new comments each week, label them before consulting the model and bring missed complaints to the manager’s attention. A future evaluation should include a separate test set and a second human reviewer.

### Count gains and losses separately

I compared the two saved model outputs with the workbook by review ID. Of 50 IDs, both prompts matched the topic on 46, the second gained two and lost none, and neither matched on two. One gain involved a service comment and the other an ambiguous example. The notes flag both persistent disagreements as possible human labeling errors. I left the original reference labels unchanged.

There were 48 distinct texts. Repeated texts had consistent labels. Counting each distinct text once gives 44/48 matches before and 46/48 after. The [grouped comparison](../data/topic_pairs.csv) also shows that only one original review was labeled order accuracy. One correct prediction cannot establish reliable performance on that topic.

The final chain snapshot included 478 positive, 103 negative and 92 mixed labels. A customer can praise drink quality or complain about it, so I would read the comments before interpreting the topic counts. These two aggregate distributions do not establish the number of negative reviews for each topic.

## 4. Separate range coverage from point error

BigQuery ML produced a 14-day ARIMA_PLUS forecast beginning November 30. The project snapshot contains 11 completed days, through December 10. I excluded the three unavailable actuals from every error measure.

| Measure | How it is calculated | Result |
|---|---|---:|
| Interval coverage | Count of actuals between the two 80% prediction bounds, divided by observed days | 10/11 |
| Mean absolute error | Average of the absolute daily dollar errors | $347.70 |
| Mean absolute percentage error | Average of absolute daily error divided by that day’s actual sales | 3.43% |

![Daily forecasts and observed sales](../assets/forecast.svg)

**Which errors matter for planning?** On December 6, sales were $459.16 above the point forecast. The relative error was the largest of the 11 days, 6.08%, yet sales remained inside the interval. Across all 11 dates the model forecast too little on eight and too much on three. Signed errors (actual minus forecast) summed to +$1,460.65, whereas the absolute daily misses summed to $3,824.75. These figures describe forecast errors only. They do not measure sales losses.

**Timing check.** The model was created during November 30 Eastern time. The 11-day comparison includes that date to match the original brief. Restricting the evaluation to December 1–10 leaves 9 of 10 days in range, $336.56 mean absolute error and 3.37% mean absolute percentage error. Neither comparison has enough data to evaluate long-run performance.

The two error averages are additional portfolio calculations from the saved daily results. All observed actuals are positive. On December 7, the forecast was $11,070.77, the lower bound was $10,471.96 and sales were $10,452.73. The point forecast missed by $618.04. The lower bound missed by only $19.23.

I would compare several rolling forecast windows with a simple same-weekday baseline using only sales available at each forecast origin and inspect errors by weekday before drawing staffing conclusions. Eleven days cannot establish long-run calibration.

## 5. Costs in context

The course project showed $1.02 in usage charges for October 24 through December 11. Discounts and promotional credits brought the displayed bill to zero. An operating budget would need actual event volumes, storage retention, query frequency and inference usage at commercial traffic levels.

