# Outerfields | Production Performance Dashboard

A visual analytics case study on how a video production studio can measure workflow efficiency, identify bottlenecks, and communicate operational performance to prospective clients.

**Tableau Public · Excel · Data visualization · Business intelligence**

[Explore the interactive Tableau dashboard](https://public.tableau.com/app/profile/anthony.mbogo/viz/Project_17770919115780/Dashboard1) | [View metric definitions and verification notes](analysis/tableau-notes.md)

## My contribution

I’m Anthony Mwangi Mbogo. This was a collaborative DATA 2301 project. Andre developed the project concept and outlined the intended visuals. I translated that direction into most of the Tableau dashboard designs, helping turn the business questions into practical visual components. I also presented the target audience and the bottleneck analysis, explaining how delivery performance, editing and revision rounds relate to production timelines.

Our intended audience was a prospective client or investor who needed to understand operational reliability quickly. The dashboard brings production volume, client-level metrics, editor performance, revision rounds and video types into one view.

## Project at a glance

| Metric | Verified result |
|---|---:|
| Video tasks | 336 |
| Clients and editors | 5 each |
| Time period | May 2024 – April 2026 |
| Mean total production days | 8.61 days |
| Approvals on or before the due date | 263 of 336 (78.3%) |

![Verified summary of production timelines, revisions, video types, and approval reliability over time.](assets/verified-production-metrics.png)

*The summary above is a portfolio review visualization recreated in Python from the original team workbook. All figures are calculated from its Raw Data sheet.*

## Key findings

- **Editing was the largest measured component of production time.** Mean editing time was 4.36 days, approximately 50.6% of mean total production time.
- **Videos requiring revisions took longer.** Mean production time rose from 7.01 days for zero revisions (220 tasks) to 10.99 for one revision (103 tasks) and 16.77 for two revisions (13 tasks).
- **Production time varied by format.** Organic social videos averaged 7.81 days. Video sales letters (VSLs) averaged 11.11 days.
- **Approval reliability increased over the observed period.** On-time approval was 57.1% in the partial Q2 2024 period and 95.5% in April 2026 (the final, partial Q2 period). Sample sizes and the simulated setting limit what can be concluded about the change.

## Original Tableau dashboard

[Open the published dashboard on Tableau Public](https://public.tableau.com/app/profile/anthony.mbogo/viz/Project_17770919115780/Dashboard1)

![Original Tableau Public dashboard design, captured before the portfolio metric review.](assets/tableau-dashboard-as-published.png)

*Original design snapshot. The portfolio review identified a date-type issue in the original on-time calculation and a few aggregation choices that affect interpretation. Use the verified summary above for numerical findings. The [review notes](analysis/tableau-notes.md) explain the differences and how to correct the workbook.*

## Business recommendations

Test a standard quality-control checklist before client review, monitor revision frequency, and prioritize editor workflow coaching where turnaround is longer. Use format-specific average production times when setting delivery expectations. Track approval timeliness with date-aware calculations and keep full year-quarter labels in trend views.

These are proposed workflow improvements. The data do not establish that a change would cause faster delivery or produce revenue.

## Reproducing the metrics

The [analysis folder](analysis/) contains aggregate tables and a Python verification script. The script checks unique task IDs, parses timestamp fields with time zones, verifies all deadline flags, and recreates the charts.

To recalculate the aggregates locally using the original team workbook:

~~~sh
python -m pip install -r requirements.txt
python analysis/verify_metrics.py path/to/Outerfields_Chart_Data.xlsx
~~~

Task-level data and unrelated marketing/customer files are excluded from this repository. The native workbook can be explored through the Tableau Public project.

## Credits and limitations

**DATA 2301 · University of Texas at Arlington · Spring 2026**  
Team project by Andre Bishop, Alexis, and Anthony Mwangi Mbogo.

The final presentation identifies the data as simulated, modeled on real ClickUp operational patterns. The data include 336 tasks, 34 source fields, five clients and five editors. They describe a single course scenario. No financial impact or causal improvement was independently established, and the first and last calendar quarters are partial.

