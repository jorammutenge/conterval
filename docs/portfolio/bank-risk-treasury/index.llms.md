# Where should a company keep its cash? Bank risk for treasurers, 2008 to 2023

Dashboards

Data analysis

Finance

Twenty years of FDIC call reports and every bank failure since 2005, turned into a bank-risk policy a corporate treasurer can run each quarter.

Published

December 2026

Data: 563,000 quarterly call reports from every US bank, 2005 to 2026, and the FDIC’s list of failed banks (FDIC BankFind API) Tools: Python, Polars, statsmodels, great_tables, hvPlot, Observable JS, Quarto

[Open the dashboard](../../portfolio/bank-risk-treasury/dashboard.llms.md)

## The challenge

A company’s operating cash rarely fits under the \$250,000 the FDIC insures. Payroll, tax and supplier payments pass through a few bank accounts, and the balance above the limit is an unsecured loan to the bank. When Silicon Valley Bank failed in March 2023, 86% of its deposits were uninsured, and many of them belonged to companies that needed the money to pay staff that week.

I looked at the question from the treasurer’s seat. **Using only what banks publish, which banks are safe for balances above the insurance limit, and how would I know if one stopped being safe?**

I compared the two recent waves of failures:

1.  **2008 to 2012**, when 465 banks failed during the financial crisis.
2.  **2023**, when five banks failed, three of them among the largest failures in US history.

If both waves look the same in the data, one screen is enough. If they don’t, the treasurer needs two.

## The approach

- **Use only public data, as it was available at the time.** Every bank files a call report each quarter, and the FDIC publishes it about 60 days later. A failure is matched only to reports that were public before it happened, so nothing in the analysis relies on hindsight.
- **Compare each bank with its peers.** Each ratio (capital, bad loans, return on assets, commercial property lending, brokered and uninsured deposits, unrecorded securities losses) is turned into a percentile among all banks that quarter. That puts 2009 and 2023 on the same scale.
- **Build a credit early-warning model.** A logistic GLM in statsmodels, fitted on 2007 to 2009 reports, estimates the chance a bank fails within a year of its report going public. It was then tested on 2011 and 2012, years it never saw.
- **Add a run-risk screen the credit model can’t provide.** Two tests: are more than half of deposits uninsured, and are the unrecorded losses on held-to-maturity bonds above a quarter of equity?
- **Turn the signals into a policy.** Each bank lands in one of three tiers each quarter: *Standard* (normal limits), *Capped* (cap the uninsured balance and review quarterly) or *Insured only* (keep balances under \$250k or use an insured sweep).
- **Name failed banks only.** Banks that are still operating appear as anonymous dots and counts. The Bank Check page scores figures the user types in and compares them with summarised percentiles, so no live bank is named or ranked.

## What the data says

- **The two waves failed for different reasons.** In their last public report, the 2008 to 2012 failures had the lowest capital of any banks (median 1st percentile) and some of the most bad loans (98th). The 2023 failures had ordinary loan books (57th percentile) but more uninsured deposits than almost any bank (98th percentile).
- **The credit model works on credit failures.** On 2011 and 2012, years it wasn’t trained on, 98% of failures were in its riskiest 10% a year ahead. It also caught 8 of the 11 failures since 2024, which look like 2008 again.
- **It missed 2023.** It ranked SVB at the 75th percentile and First Republic at the 83rd, inside the band where a treasurer would see nothing unusual. SVB’s problem was invisible to a credit model: deposits were 86% uninsured, and losses on held-to-maturity bonds came to 98% of its equity.
- **The run screen flagged them.** In December 2022 only 28 of about 4,700 banks failed both run tests, SVB and First Republic among them. Signature failed the uninsured test.
- **Together they make a usable policy.** Applied to each failed bank’s last public report, the policy would have capped or restricted 98% of the 2008 to 2012 failures, 80% of the 2023 failures and 73% of those since 2024, while leaving more than 80% of banks on standard terms today.

## What was delivered

- A six-page dashboard: Overview, Two Crises, Credit Model, Run Risk, Treasury Policy and an interactive Bank Check
- A credit early-warning model with odds multipliers, confidence intervals and an out-of-time test, documented with great_tables
- A three-tier counterparty policy with written triggers and actions, back-tested on every failure since 2008
- A Bank Check page where a treasurer types in a bank’s published ratios and gets its tier, credit percentile and run-test results

[Open the dashboard →](../../portfolio/bank-risk-treasury/dashboard.llms.md)
