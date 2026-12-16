# Stochastic Default Intensity and Credit Portfolio Risk

A reduced-form **CIR (Cox-Ingersoll-Ross) default-intensity model**, estimated by exact maximum likelihood on market credit spreads and tested out of sample against the standard constant-hazard benchmark. It is applied to maturity-dependent CDS pricing and one-year credit portfolio loss, VaR and economic capital, then extended with jumps to test default clustering.

**Full write-up:** [`report/Stochastic_Default_Intensity_and_Credit_Portfolio_Risk.pdf`](report/Stochastic_Default_Intensity_and_Credit_Portfolio_Risk.pdf) (13 pages, framed for a bank's credit portfolio and economic-capital committee).

## The question

The common shortcut converts a credit spread `s` into a constant hazard rate `h = s / (1 - recovery)` and assumes today's default intensity persists at every horizon. Baa-implied intensity in fact ranges from 2.1% to 10.2% since 1990 and reverts toward about 4% after each stress episode. Does a mean-reverting stochastic intensity improve maturity-dependent pricing and economic capital?

## Model

`dλ = κ(θ − λ) dt + σ√λ dW`, default is the first arrival of a Cox process with intensity λ, and survival has a closed form `S(t) = A(t) · exp(−B(t) λ0)`. With σ → 0 and λ0 = θ it nests the constant hazard. Defaults are conditionally independent given the intensity path, so the common intensity path is the only source of default correlation.

## Data and design

| | |
|---|---|
| Intensity series | Moody's Baa and Aaa spreads over 10-year Treasury (FRED `BAA10Y`, `AAA10Y`), recovery fixed at 40% |
| Discount rate | 5-year Treasury (FRED `DGS5`), 4.67% |
| Estimation | Weekly data, 1990 to 2014 (1,305 weeks): OLS start values, then exact noncentral chi-square likelihood |
| Test | 2015 to Nov 2026 (619 weeks), parameters held fixed, 567 one-year-ahead forecasts, no look-ahead |
| Simulation | Exact noncentral chi-square transitions (no discretisation bias, intensity stays positive), 50,000 paths, fixed seed 2026 |

Estimated parameters: κ = 0.270, θ = 4.07%, σ = 0.043, half-life 2.6 years, Feller ratio 12.1 (condition holds comfortably).

## Results

**Out-of-sample forecast error (RMSE, bps)**

| Period | CIR | Constant hazard | 95% band coverage |
|---|---|---|---|
| 2016 to 2019 | 84 | 96 | 94.7% |
| 2020 to 2021 | 124 | 137 | 76.2% |
| 2022 to 2026 | 57 | 52 | 98.0% |
| **All** | **83** | **90** | 92.8% |

CIR wins overall but not after 2022, where its forecast is biased upward by 34 bps; re-estimating on 2012 to 2021 raises the bias to 42 bps, which points to a regime change rather than stale parameters.

**Term structure.** In March 2020 the constant hazard prices five years of crisis-level risk and overstates the 5-year CDS spread by 77 bps (428 vs. 351 bps under CIR).

**Portfolio risk, USD 100mm book, March 2020 start, 99% VaR / unexpected loss**

| Model | EL | VaR 99% | UL |
|---|---|---|---|
| Constant hazard | 3.79 | 4.14 | 0.35 |
| CIR | 3.79 | 4.65 | 0.86 |

Both models match expected loss. On a granular book idiosyncratic risk diversifies away, and only systematic intensity risk is left. The constant hazard sets it to zero, so it understates economic capital by about 2.5x.

**Stress tests (10,000 names).** Expected loss rises 43% at the December 2008 starting intensity and moves about ±25% with recovery (25% to 55%). Intensity volatility ×1.5 leaves expected loss unchanged but raises unexpected loss by 46%.

**Jump extension (JCIR).** Weekly changes have kurtosis 8.3; seven jump weeks (4σ threshold) fall in 2001, 2008, 2009 and 2011. Jumps raise unexpected loss by 34% and the 99.9% VaR from 2.87 to 3.53, but default correlation barely changes (0.05% to 0.06%), consistent with the excess clustering documented by Das, Duffie, Kapadia and Saita (2007).

![Out-of-sample forecasts](figures/fig2_out_of_sample.png)
![Loss distributions](figures/fig4_loss_distribution.png)
![Jump clustering](figures/fig7_jump_clustering.png)

## Limitations (also in the report)

- Spreads contain liquidity and risk premia, so the intensities exceed physical default rates and the capital figures are market-implied.
- The Baa index describes an average borrower; single names need their own CDS curves.
- Recovery is fixed at 40%; parameters are not stable across regimes; one common factor cannot create contagion.
- Not suitable for single-name decisions or regulatory capital without independent validation.

## Instructor feedback and next steps

The course instructor's written feedback was: *"Very good implementation of stochastic default intensity and its application to credit portfolio risk. Further investigate the relationship between market-implied credit spreads and actual default probabilities."*

I agree this is the main open issue, and it is the first item on the roadmap. The model currently treats spread-implied (risk-neutral) intensity as if it measured default risk, but a spread also pays for liquidity and for the risk premium that compensates investors for bearing default risk in bad states. The planned work:

1. Compare the spread-implied one-year default probability against realised default frequencies by rating, using published historical default studies, and estimate the ratio of risk-neutral to physical intensity over time.
2. Calibrate the intensity on physical default rates and add an explicit risk-premium term, so that pricing uses the risk-neutral measure and capital uses the physical measure.
3. Replace the single long-run level θ with a regime-switching level to address the post-2022 forecast bias.

This extension is not implemented yet; the repository contains the submitted version of the project.

## Reproduce

```bash
pip install -r requirements.txt
python get_data.py                   # downloads FRED series to data/fred_raw.csv (not redistributed here)
jupyter notebook credit_intensity_cir.ipynb
```

`get_data.py` trims the data to 9 Nov 2026 so that results match the report exactly. The ICE BofA indices (used only for the 2023 to 2026 rating cross-section) are not stored in this repository because of their redistribution terms.

`credit_intensity_cir_with_outputs.html` is the executed notebook with all tables and figures.

## Files

| File | Contents |
|---|---|
| `credit_intensity_cir.ipynb` | Full pipeline: data, CIR estimation, validation, CDS pricing, portfolio simulation, stress tests, jump extension |
| `credit_intensity_cir_with_outputs.html` | The same notebook, executed, with outputs |
| `report/` | PDF report |
| `get_data.py` | FRED data download |
| `figures/` | Selected figures |

Individual project for a graduate Advanced Topics in Finance course (Northeastern University, Fall 2026). Implementation and drafting used Claude (Anthropic), as declared in the submission. Radhika Kitturkar.
