# Uncle Joe’s Coffee

**Ghazale Soleimani** · Purdue University · Individual Google Cloud project · Fall 2026  
Retail simulation · BigQuery SQL · Pub/Sub · Looker Studio · Vertex AI · BigQuery ML

[**Explore the interactive dashboard**](https://ghazalesole.github.io/uncle-joes-coffee/) · [Read the three-page case study](docs/Uncle_Joes_Case_Study.pdf) · [Try the SQL examples](demo/README.md) · [Methods and limits](docs/methods.md)

## When should a store manager step in?

Across a simulated 65-store chain, Gemini labeled 71% of 673 reviews positive. At one Ohio store, **eight one-star reviews arrived in 24 minutes and 22 seconds**. I built a pipeline that could flag a local problem even when the chain average looked healthy.

![The Sylvania store had two qualifying ratings at 2:22 pm and eight at 2:37 pm. Monitoring opened an incident at 2:44 pm Eastern on December 3.](assets/incident.svg)

I used the **star rating** to decide when to alert. Every 15 minutes, a BigQuery query counted distinct one-star review IDs at each store over the previous hour. I used the **comments** to decide what to investigate. Six of the eight focused on wait time or drink quality. I would check the queue and drink preparation with the shift lead before changing staffing.

**Why two ratings?** The earlier rolling-hour check found a maximum of one. In the two reconstructed checks above, a threshold of two qualifies at 2:22 pm. Raising it to three moves the first qualifying check to 2:37 pm. These are retrospective counts. The monitoring record establishes when the incident opened, but the evidence cannot tell us when a manager read the email.

[![Interactive dashboard showing the two saved alert checks and the breakdown of all eight one-star reviews in Sylvania](assets/dashboard.png)](https://ghazalesole.github.io/uncle-joes-coffee/#reviews)

## Can I trust the sales report?

I standardized three point-of-sale formats in BigQuery and checked daily order counts and sales against each source. Both matched on all **377 days per system**. The November 8 order snapshot lets me explain why sales differed so much across systems.

![Sales of $3,966,591.67 across 387,452 orders. Average order value rounded to $10.24 for every point-of-sale system.](assets/sales.svg)

JoePOS recorded almost twice the sales of Wabash. The gap came almost entirely from order volume. Each system averaged $10.24 per order to the nearest cent. Before ranking stores, I would account for the different numbers of stores and trading days each system may cover.

## How the pipeline worked

![Cloud Storage, Eventarc and Cloud Run loaded historical sales. Pub/Sub carried live orders and reviews into BigQuery. Ratings drove alerts and Gemini labels supported Looker Studio reporting.](assets/architecture.svg)

| Question | Evidence | Decision |
| --- | --- | --- |
| Can the live report be used? | On November 16, the combined view and deduplicated feed both showed 1,829 sales lines and $10,677.77. | Check feed health before treating a sales drop as weak demand. |
| Did a clearer AI prompt help? | The revision gained two topic matches and lost none on the same 50 reviews. Agreement rose from 46/50 to 48/50. | Test fresh comments with a second human reviewer. |
| Is the forecast good enough for shift planning? | December 6 was inside the 80% interval but had the largest percentage miss, 6.08% of actual sales. | Check daily errors and store-level orders before changing a shift. |

## Explore the evidence offline

[Download the project ZIP](https://github.com/ghazalesole/uncle-joes-coffee/archive/refs/heads/main.zip), extract it and open `index.html` locally. The interactive report uses the [saved aggregate results](data/README.md). Try raising the review threshold from two to three, then compare December 6 and 7 in the forecast. The [topic comparison](assets/review-topics.svg) and [forecast figure](assets/forecast.svg) also open on their own.

From the project folder, use Python 3.9+ with SQLite 3.25+ and the standard library. On Windows, substitute `py -3` for `python`.

```sh
python tools/analysis.py
python demo/run.py
python demo/alert.py --reopen
python -m unittest discover -s demo -v
python -m unittest discover -s tools -v
```

The [first command](tools/analysis.py) recalculates the sales, forecast and review summaries. The fictional checks demonstrate how a missing receipt or repeated alert affects a report. In the second-incident replay, four checks meet or exceed the threshold but only two incidents open. Run `python demo/run.py --drop-order` to see a missing $5.80 receipt. The command exits with status 1 by design.

## Scope

I built the cloud pipeline for a Purdue course using simulated feeds. This portfolio edition includes new calculations, an offline dashboard and illustrative SQLite examples. The examples do not connect to the original deployment. The data cannot establish improvements in revenue, staffing or customer satisfaction.

I used ChatGPT for service explanations and feedback during the course, and AI assistance for the portfolio analysis, documentation, charts, examples and tests. The package excludes original course submissions, review text, account identifiers and credentials.
