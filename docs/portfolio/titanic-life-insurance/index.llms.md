# Who would I insure on the Titanic? Pricing life cover from a passenger list

Dashboards

Data analysis

Machine learning

The Titanic dataset seen as an insurer would see it: a GLM rating table, a decision on every applicant, and what a flat price would have cost.

Published

December 2026

Data: 1,313 Titanic passengers (Vanderbilt Biostatistics) Tools: Python, Polars, statsmodels, great_tables, hvPlot, Observable JS, Quarto

[Open the dashboard](../../portfolio/titanic-life-insurance/dashboard.llms.md)

## The challenge

Almost every Titanic project asks the same question: who survived? I asked the question an insurer would ask instead. **If I had sold life cover to these passengers, who would I have insured, and at what price?**

That changes what the data is allowed to do. An underwriter prices a policy *before* the ship sails. The application shows cabin class, sex, age and who you’re travelling with. It doesn’t show which lifeboat you’ll be in. So survival and lifeboat numbers can’t be used as inputs. They become the claims record that the prices are checked against.

I worked through four questions:

1.  **What drives the price?** Which factors earn a place in the rating table, and how much does each one move the risk?
2.  **Who gets a policy?** Which applicants are accepted at standard rates, accepted with a loading, or declined?
3.  **What do you do with an incomplete application?** More than half the passengers have no recorded age.
4.  **Why not charge everyone the same?** What would a single flat price have cost the insurer?

## The approach

- **Use only pre-voyage information.** The model sees class, sex, age band and size of travelling party. A party is everyone with the same surname in the same class. Lifeboat, body number and survival are kept out.
- **Fit a logistic GLM, as pricing teams do.** Each factor level becomes an odds *relativity* against a base risk: a 3rd-class man aged 13 to 29 travelling alone, the largest group. The model is a binomial GLM in statsmodels. Each factor was tested with a likelihood-ratio test before it went in.
- **Score on passengers the model hasn’t seen.** Every loss ratio and calibration check uses 5-fold out-of-fold predictions, not in-sample fits.
- **Turn risk into decisions.** A predicted death probability under 20% is *Preferred*, under 50% *Standard*, under 75% *Rated* (accepted with a loading), and anything higher is declined. Premiums are set at expected claims ÷ 80%, an 80% target loss ratio.
- **Make it usable.** The last dashboard page is an underwriting desk built in Observable JS. You pick an applicant and it returns a decision, a risk premium and a breakdown of how the price was built, using the same model coefficients.

One caveat applies throughout. The prices are conditional on the voyage ending as it did. They rank risk *given* the disaster, so they’re relative prices, not real-world premiums.

## What the data says

- **Class and sex set the price, and age and party size adjust it.** A 1st-class woman’s odds of a claim are 0.007 times the base. Passengers over 50 are ×3.1 and travelling parties of five or more are ×3.5. Port of embarkation looks important on its own, but adds nothing once class is in the model (p = 0.52), so it was left out.
- **I would insure 46% of the passenger list.** Women in 1st and 2nd class get the best rates. 3rd-class women and 1st-class men are accepted with a loading. Almost every man in 2nd and 3rd class is declined. The model ranks risk well on unseen passengers (Gini 0.68, AUC 0.84).
- **A missing age mostly stands in for class.** 73% of 3rd-class passengers have no age, against 30% in 1st class. On its own, a missing age looks alarming: those passengers died at 75% against 56%. Once class and sex are priced, it adds only ×1.41 to the odds, and the 95% interval (0.93 to 2.14) includes 1. Declining incomplete applications would have left 73% of 3rd class uninsured. Keeping “not given” as its own rating level writes the whole book and still hits the target.
- **A flat price fails twice.** At one price for everyone, 1st-class women run an 8% loss ratio while 3rd-class men run 108%. When buyers can judge their own risk, the safe ones don’t buy. The first year comes in at a 99% loss ratio against the 80% target, and repricing pushes the premium up 24%.

## What was delivered

- A five-page dashboard: Overview, Rating Model, Missing Ages, Flat vs Risk Pricing and an interactive Underwriting Desk
- A documented rating table with relativities, confidence intervals and a test for each factor, built with great_tables
- A recommendation for incomplete applications: price the missing age as its own level. Don’t decline those applicants, and don’t guess their ages.

[Open the dashboard →](../../portfolio/titanic-life-insurance/dashboard.llms.md)
