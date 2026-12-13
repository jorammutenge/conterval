Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Passengers priced from the passenger list

1,313

Book death rate, the claim rate to beat

66%

Applicants I would insure (not declined)

46%

Model ranking power on unseen passengers (Gini)

0.68

Underwriting decision by class and sex (share of each group)

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Which passengers would I give life insurance?

Who gets a policy?

**Women in 1st and 2nd class, at the best rates.** 100% of 1st-class women and 100% of 2nd-class women qualify. The model gives a 1st-class woman an average 6% chance of a claim, against 88% for a 3rd-class man.

Who pays more?

**3rd-class women and 1st-class men are accepted with a loading.** 80% and 77% of them land in the *Rated* tier.

Who gets declined?

**Almost every man in 2nd and 3rd class.** 94% and 97% of them are declined. Overall, 46% of the passenger list clears underwriting.

How the tiers work

Each passenger gets a death probability from a logistic GLM fitted on what was known before the voyage. Below 20% is *Preferred*, up to 50% is *Standard*, up to 75% is *Rated* (accepted with a loading), and anything higher is declined.

Prices here are conditional on the voyage ending as it did. They rank risk *given* the disaster, so read them as relative prices, not real-world premiums.

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Base risk: 3rd-class man, 13-29, travelling alone

86%

Odds relativity for a 1st-class woman vs the base

×0.007

Area under the ROC curve, 5-fold cross-validation

0.84

Rating factors as odds relativities (base level = 1.00)

|  | Passengers | Observed death rate | Relativity | 95% interval |
|----|----|----|----|----|
| Class and sex |  |  |  |  |
| 1st-class woman | 143 | 6% | 0.01 | 0.00 to 0.02 |
| 2nd-class woman | 107 | 12% | 0.02 | 0.01 to 0.04 |
| 3rd-class woman | 213 | 63% | 0.20 | 0.13 to 0.31 |
| 1st-class man | 179 | 67% | 0.25 | 0.16 to 0.40 |
| 2nd-class man | 173 | 86% | 1.08 | 0.62 to 1.87 |
| 3rd-class man (base) | 498 | 88% | 1.00 |  |
| Age band |  |  |  |  |
| 0-12 | 52 | 31% | 0.12 | 0.05 to 0.27 |
| 13-29 (base) | 262 | 60% | 1.00 |  |
| 30-49 | 240 | 56% | 1.11 | 0.68 to 1.82 |
| 50+ | 79 | 57% | 3.08 | 1.42 to 6.66 |
| Not given | 680 | 75% | 1.41 | 0.93 to 2.14 |
| Travelling party |  |  |  |  |
| Alone (base) | 684 | 71% | 1.00 |  |
| 2-4 | 527 | 56% | 0.96 | 0.70 to 1.33 |
| 5+ | 102 | 81% | 3.49 | 1.69 to 7.18 |
| A relativity multiplies the base odds of a claim. Below 1 is cheaper than the base, above 1 is dearer. Each one holds the other factors fixed. |  |  |  |  |

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Predicted vs actual death rate by risk decile (out-of-fold)

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Does each factor earn its place? (likelihood-ratio tests)

| Factor | df | χ² | p-value | Decision |
|----|----|----|----|----|
| Class and sex | 5 | 491.7 | 5.0 × 10⁻¹⁰⁴ | Kept |
| Age band | 4 | 51.5 | 1.8 × 10⁻¹⁰ | Kept |
| Travelling party | 2 | 15.3 | 4.8 × 10⁻⁴ | Kept |
| Port of embarkation | 3 | 2.3 | 5.2 × 10⁻¹ | Rejected |
| Not used as inputs: lifeboat, body number and survival. Those are claims data, not application data. |  |  |  |  |

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

3rd-class passengers with no age recorded

73%

Death rate when no age was recorded

75%

Extra risk from a missing age once class and sex are priced

×1.41

Share of passengers with no recorded age, by class

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Three ways to handle an application with no age

| Option | Policies written | 3rd class covered | Loss ratio on no-age policies | Loss ratio, whole book |
|----|----|----|----|----|
| Decline any application without an age | 633 | 27% | none written | 80% |
| Rate 'not given' as its own age band | 1,313 | 100% | 80% | 80% |
| Fill the age from the passenger's title | 1,313 | 100% | 82% | 80% |
| Target loss ratio is 80%. Scored on out-of-fold predictions. |  |  |  |  |

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

What the missing ages tell an underwriter

**A missing age looks like a red flag, but it mostly stands in for class.** Passengers with no age died at 75% against 56%, odds 2.4× higher. Once class and sex are priced, the extra risk shrinks to ×1.41, with a 95% interval of 0.93 to 2.14.

**Declining incomplete applications would mean walking away from 3rd class.** Only 27% of 3rd-class passengers could be written. Filling the age in from the title comes close, at a 82% loss ratio on those policies against the 80% target, because a title already says a lot about age. Keeping "not given" as its own rating level is the recommended option. It writes the whole book, hits the target, and needs no guessed ages.

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

First-year loss ratio at one flat price (target 80%)

99%

Loss ratio on 1st-class women at the flat price

8%

Rise in the flat price once low risks walk away

+24%

Loss ratio by group, flat price vs risk-based price (dashed line = 80% target)

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Year-one take-up at one flat price

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

Why one price fails

**A flat price makes the safest customers pay for the riskiest.** At one price for all, 1st-class women run a 8% loss ratio and 3rd-class men 108%. Risk-based prices bring every group close to the 80% target.

**Then the subsidisers leave.** When buyers can judge their own risk, only 1% of 1st-class women buy, against 64% of 3rd-class men. Low-risk passengers are 19% of the list but 1% of buyers, so the first year runs at a 99% loss ratio. Repricing on the buyers who stayed lifts the price 24% and cuts the book from 623 to 511 policies.

The dashed line on the take-up chart is 50%, the take-up for every group at a risk-based price. Take-up assumes a passenger buys half the time when the price equals their own expected cost, and less often the worse value it is.

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

``` js
html`<div class="quote-grid">
  <div class="quote-card decision" style="border-left: 6px solid ${glm.colors[quote.tier]}">
    <div class="quote-label">Decision</div>
    <div class="quote-value">${quote.tier}</div>
    <div class="quote-sub">${quote.verdict}</div>
  </div>
  <div class="quote-card">
    <div class="quote-label">Chance of a claim</div>
    <div class="quote-value">${quote.pct(quote.p)}</div>
    <div class="quote-sub">Book average ${quote.pct(glm.book)}</div>
  </div>
  <div class="quote-card">
    <div class="quote-label">Price index</div>
    <div class="quote-value">${Math.round(quote.index)}</div>
    <div class="quote-sub">Book average = 100</div>
  </div>
  <div class="quote-card">
    <div class="quote-label">Risk premium for ${quote.money(cover)}</div>
    <div class="quote-value">${quote.tier === "Decline" ? "Not offered" : quote.money(quote.premium)}</div>
    <div class="quote-sub">Expected claims ÷ ${quote.pct(glm.target)} target loss ratio</div>
  </div>
</div>
<div class="quote-grid two">
  <div class="quote-card">
    <div class="quote-label">How the price is built</div>
    <table class="dash-table">
      <thead><tr><th>Factor</th><th>Applicant</th><th>Odds relativity</th></tr></thead>
      <tbody>
        <tr><td>Base: 3rd-class man, 13-29, alone</td><td></td><td>${quote.pct(1 / (1 + Math.exp(-glm.intercept)))} risk</td></tr>
        ${quote.parts.map(d => html`<tr><td>${d.label}</td><td>${d.level}</td><td>×${d.rel.toFixed(2)}</td></tr>`)}
        <tr class="total"><td>Combined</td><td>${quote.seg}</td><td>${quote.pct(quote.p)} risk</td></tr>
      </tbody>
    </table>
  </div>
  <div class="quote-card">
    <div class="quote-label">Check against the claims record</div>
    <p class="quote-text">${quote.n === 0
      ? "No passenger on the list matched this profile exactly, so the price rests on the model alone."
      : html`<strong>${quote.n}</strong> passenger${quote.n === 1 ? "" : "s"} on the list matched this profile, and
         <strong>${quote.died}</strong> died (${quote.pct(quote.died / quote.n)}). The model priced the profile at ${quote.pct(quote.p)}.
         ${quote.n < 10 ? " The group is small, so the price leans on the whole book rather than this cell alone." : ""}`}</p>
    <p class="quote-text muted">Prices are conditional on the voyage ending as it did. They rank risk, they are not real-world premiums.</p>
  </div>
</div>`
```

Expand ![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAyNCAyNCIgc3R5bGU9ImhlaWdodDoxZW07d2lkdGg6MWVtOyIgYXJpYS1oaWRkZW49InRydWUiIHJvbGU9ImltZyI+PHBhdGggZD0iTTIwIDVDMjAgNC40IDE5LjYgNCAxOSA0SDEzQzEyLjQgNCAxMiAzLjYgMTIgM0MxMiAyLjQgMTIuNCAyIDEzIDJIMjFDMjEuNiAyIDIyIDIuNCAyMiAzVjExQzIyIDExLjYgMjEuNiAxMiAyMSAxMkMyMC40IDEyIDIwIDExLjYgMjAgMTFWNVpNNCAxOUM0IDE5LjYgNC40IDIwIDUgMjBIMTFDMTEuNiAyMCAxMiAyMC40IDEyIDIxQzEyIDIxLjYgMTEuNiAyMiAxMSAyMkgzQzIuNCAyMiAyIDIxLjYgMiAyMVYxM0MyIDEyLjQgMi40IDEyIDMgMTJDMy42IDEyIDQgMTIuNCA0IDEzVjE5WiIgLz48L3N2Zz4=)

![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNiAxNiIgY2xhc3M9ImJpIGJpLWNoZXZyb24tbGVmdCBjb2xsYXBzZS1pY29uIiBzdHlsZT0iZmlsbDpjdXJyZW50Q29sb3I7IiBhcmlhLWhpZGRlbj0idHJ1ZSIgcm9sZT0iaW1nIj4KICAgICAgPHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTEuMzU0IDEuNjQ2YS41LjUgMCAwIDEgMCAuNzA4TDUuNzA3IDhsNS42NDcgNS42NDZhLjUuNSAwIDAgMS0uNzA4LjcwOGwtNi02YS41LjUgMCAwIDEgMC0uNzA4bDYtNmEuNS41IDAgMCAxIC43MDggMHoiIC8+CiAgICA8L3N2Zz4=)
