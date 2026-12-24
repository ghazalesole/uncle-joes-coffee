# Aggregate data

The files summarize a Purdue retail simulation from fall 2026. They contain no customer text, individual identifiers or cloud configuration. Each CSV has a header row and uses UTF-8.

| File | One row represents | Source and scope |
|---|---|---|
| [audit.csv](audit.csv) | One point-of-sale system | Summary of the November 8 daily reconciliation. The three systems cover the same 377 days. |
| [reviews.csv](reviews.csv) | One sentiment or topic | BigQuery label totals in the December 11 snapshot, alongside grouped counts for the December 3 Sylvania incident. Within each sample, add either the sentiments or the topics. Adding both counts each review twice. |
| [incident.csv](incident.csv) | A timeline milestone | December 3 review extract, retrospective counts and Cloud Monitoring record. Eastern clock times truncated to the minute. The last event is a notification with no new count observation. |
| [evaluation.csv](evaluation.csv) | One labeling task | Manual review workbook and November 29 memo. Agreements count matches against the same 50 human labels for each prompt. |
| [forecast.csv](forecast.csv) | One calendar day across the chain | BigQuery ML results and daily item sales from the December 11 results screens. All amounts are USD. Empty actuals for December 11–13 indicate unavailable observations at the time. |

Only aggregate results were available for the full audit and label distributions. The code checks their consistency and recalculates forecast errors. Reproducing the original cloud run would require the private feeds, transformations and environment.

## Rebuild the figures

From the root of the extracted project, run the following command using Python 3.9 or newer. It needs only the standard library.

```sh
python tools/build.py
```

The script checks the saved results and writes five SVG files in `assets/` and a self-contained `index.html`. The web page includes its own chart markup, data and controls. Edit `tools/template.html` for text changes before rebuilding. The checks, annotations, narrative and PDF refer to this fixed snapshot. If you substitute a different dataset, review them separately. The PDF is a separate print edition.


## Additional portfolio analysis

| File | Source | How to read it |
| --- | --- | --- |
| [pos.csv](pos.csv) | November 8 BigQuery output by source system | The saved query counted order rows and summed order totals. Divide each sales total by its order count. The combined average uses total sales divided by total orders. The query capture date is not an individual trading date. |
| [rule.csv](rule.csv) | December 2 rolling-hour check and configured alert | Maximum count observed in the earlier check, monitoring cadence, lookback length and configured trigger. The earlier check found no qualifying pairs. It did not measure a long-run false-alert rate. |
| [topic_pairs.csv](topic_pairs.csv) | Human review workbook and both model outputs, paired by review ID | The first four counts partition the 50 reviews by whether each prompt matched the original human topic. The last three columns repeat the analysis after keeping one copy of each identical review text. The underlying text and IDs stay private. |

Run `python tools/analysis.py` to recalculate the summary. Run `python -m unittest discover -s tools -v` to verify the calculations. The sales totals and label counts are supplied as aggregates. They cannot reproduce raw data cleaning or model inference.

The alert threshold comparison uses two saved one-hour windows from a single event. Both include the start of the excerpt. The cumulative counts in these two rows equal the counts for those windows. The first rating and the incident-opening time are separate milestones, excluded from the comparison.

An optional `node tools/check_report.cjs` test runs the dashboard logic against a small simulated document. Node.js 18+ suffices for this check. There are no extra dependencies, and opening the dashboard does not require Node.js.
