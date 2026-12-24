# ECO346-LAB-FA24-BED-079

N = 079. Focus country: Greenland (GRL). Focus district: Karachi South. Changes: W1 and D1.

Run `python code/w1.py` and `python code/d1.py` (needs pandas, geopandas, matplotlib, mapclassify, requests). Data are read from the course repository.

## W1: 2018 beside 2023

`figures/w1_solar_2018_vs_2023.svg` (Equal Earth, same palette and limits).

- Map units with a 2018 value (ISO_A3_EH): **171** (2023: 169)
- Greenland 2018: **0.0%**

**Prediction and result:** I was right: coverage was nearly the same (171 against 169; Lesotho and Ukraine lack 2023 values) and Greenland stayed at 0.0%. The maps also show what my prediction did not address: 134 of 169 comparable units rose, so 2018 looks much paler. The Chapter 7 idea is a common color scale: identical limits make a given color mean the same value in both years, so the darkening reflects data, not rescaling.

## D1: food insecure if fies_raw >= 5

`figures/d1_threshold_4_vs_5.svg`

- New Fisher–Jenks breaks (%): **0.00 | 3.91 | 8.71 | 15.49 | 28.64 | 49.86**
- Karachi South: **3.0%**, **class 1** (was 5.3%, class 1)

**Prediction and result:** I was right: Karachi South fell from 5.3% to 3.0% and stayed in class 1, because the stricter cutoff counts fewer households. Fisher–Jenks breaks also moved down, with the first upper break falling from 7.49% to 3.91%, so staying in class 1 was not automatic. The Chapter 7 idea is data-driven classification: breaks depend on the distribution being mapped, so the same color means different values on the two maps.
