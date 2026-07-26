# EquityLens

**A command-line simulator modeling the childhood cancer survival gap between high-income and low-income healthcare settings.**

## Why this exists

I was diagnosed with Burkitt lymphoma at age 7 — one of the fastest-growing human cancers, with a cell doubling time of roughly 25 hours. In high-income countries, cure rates exceed 90%. In low-income African countries, survival drops to around 45% at four years.

Same disease. Same biology. Different odds.

I survived. Most of my numbers didn't have to be as bad as they could have been, and I spent years afterward doing community outreach with Childhood Cancer International (CCI) Cameroon trying to understand why the gap exists and what actually closes it.

This tool is my attempt to make that gap *legible* — not as a statistic you read once and forget, but as something you can interact with. Change the diagnosis delay. Change the chemo access. Watch the number move. The disease doesn't change. The system around it does.

## What it does

`equitylens` is a Python CLI tool with three commands:

- **`simulate`** — run a single scenario with your own inputs (diagnosis delay, chemo access, nutrition status, follow-up adherence) and see the modeled survival probability.
- **`compare`** — see the high-income vs low-income baseline side by side, with the modeled gap between them.
- **`report`** — generate a written report (to screen or file) for a given scenario, suitable for sharing or including in advocacy material.

## Installation

```bash
git clone https://github.com/jcs-27/equitylens.git
cd equitylens
python3 equitylens.py --help
```

No dependencies beyond the Python 3 standard library.

## Usage

```bash
# Compare baseline survival between settings
python3 equitylens.py compare

# Run a custom simulation
python3 equitylens.py simulate --setting low-income --delay 30 --chemo-access 0.6 --nutrition moderate --followup 0.7

# Generate a report file
python3 equitylens.py report --setting low-income --delay 45 --chemo-access 0.5 --nutrition poor --followup 0.5 --output report.txt
```

### Parameters

| Flag | Description | Range |
|------|-------------|-------|
| `--setting` | Healthcare setting | `high-income` / `low-income` |
| `--delay` | Days between symptom onset and diagnosis | integer |
| `--chemo-access` | Fraction of standard-of-care chemotherapy access | 0.0 – 1.0 |
| `--nutrition` | Patient nutritional status | `good` / `moderate` / `poor` |
| `--followup` | Follow-up care adherence | 0.0 – 1.0 |

## The model

The simulation starts from published baseline survival figures for endemic Burkitt lymphoma (~90% high-income, ~45% low-income at 4 years) and applies bounded multiplicative factors for diagnostic delay, treatment access, nutritional status, and follow-up adherence — the four systemic factors most consistently identified in the literature as driving outcome disparities in resource-limited settings.

**This is an educational and advocacy tool, not a clinical or diagnostic instrument.** It does not predict outcomes for any real patient and must never be used to inform treatment decisions. The goal is to make a systemic, population-level gap visible and interactive — not to model any individual's risk.

## About

Built by Njooh Jim-Carey Toh — Burkitt lymphoma survivor, former CCI Cameroon community outreach volunteer, and software engineer building toward automotive and health-systems engineering work.

GitHub: [github.com/jcs-27](https://github.com/jcs-27)
