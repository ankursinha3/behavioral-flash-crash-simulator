# Statistics: robust (Definition A, k = 3)


## Variant band2

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |            588   |               0.16 |
|         0 |        0   |         1 |    100 |        1.11 |          2    |    0.05 |         nan |              302 |            -0.48 |            544   |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.26 |          1.16 |    0.04 |         292 |              301 |            -0.39 |            577   |               0.18 |
|         0 |        0.5 |         1 |    100 |        1.11 |          2.04 |    0.06 |         295 |              301 |            -0.47 |            532   |               0.46 |
|         1 |        0   |         0 |    100 |        0.49 |          1.3  |    0.1  |         nan |              302 |            -0.43 |            554.5 |               0.19 |
|         1 |        0   |         1 |    100 |        1.8  |          2.93 |    0.6  |         nan |              302 |            -0.59 |            488   |               0.48 |
|         1 |        0.5 |         0 |    100 |        0.53 |          1.43 |    0.14 |         287 |              301 |            -0.43 |            549   |               0.22 |
|         1 |        0.5 |         1 |    100 |        1.79 |          2.91 |    0.52 |         282 |              301 |            -0.56 |            470   |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 2.722 (NB) | [1.18, 6.27] | 0.0186 | 0.186 |
| H1 depth_%, shock 0 | -0.03 (-0.428 vs -0.399) | [-0.076, 0.0015] | 0.074 | 0.666 |
| H1 speed_s, shock 0 | -33.5 (554 vs 588) | [-64, -9] | 0.003 | 0.036 |
| H2 recovery slope mm0, shock 0 | +0.072 | [-0.0599, 0.204] | 0.284 | 1 |
| H2 recovery slope mm1, shock 0 | +0.018 | [-0.146, 0.182] | 0.83 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.561 | [0.0888, 3.54] | 0.538 | 1 |
| H3 recovery interaction, shock 0 | -0.054 | [-0.285, 0.176] | 0.645 | 1 |
| H1 frequency, shock 1 | IRR 1.622 (NB) | [1.33, 1.98] | 2.23e-06 | 3.12e-05 |
| H1 depth_%, shock 1 | -0.105 (-0.587 vs -0.482) | [-0.157, -0.0355] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -56 (488 vs 544) | [-116, -15] | 0.006 | 0.066 |
| H2 recovery slope mm0, shock 1 | -0.116 | [-0.345, 0.113] | 0.322 | 1 |
| H2 recovery slope mm1, shock 1 | +0.050 | [-0.0668, 0.166] | 0.404 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.989 | [0.583, 1.68] | 0.967 | 1 |
| H3 recovery interaction, shock 1 | +0.165 | [-0.0956, 0.426] | 0.214 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.99 (-4.5 vs -0.504) | [-4.93, -3.6] | 0.0005 |
| 1 | -4.9 (-6.29 vs -1.39) | [-5.4, -3.98] | 0.0005 |


## Variant baucells

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |              588 |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |              544 |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.13 |          1.03 |    0.01 |         248 |              301 |            -0.39 |              589 |               0.05 |
|         0 |        0.5 |         1 |    100 |        1.1  |          2.03 |    0.01 |         252 |              301 |            -0.48 |              558 |               0.5  |
|         1 |        0   |         0 |    100 |        0.29 |          1.09 |    0.06 |         nan |              302 |            -0.41 |              577 |               0.08 |
|         1 |        0   |         1 |    100 |        1.57 |          2.64 |    0.3  |         nan |              302 |            -0.54 |              506 |               0.5  |
|         1 |        0.5 |         0 |    100 |        0.54 |          1.36 |    0.05 |         242 |              301 |            -0.42 |              563 |               0.27 |
|         1 |        0.5 |         1 |    100 |        1.81 |          2.75 |    0.31 |         239 |              301 |            -0.57 |              503 |               0.52 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.611 (NB) | [0.74, 3.51] | 0.23 | 0.896 |
| H1 depth_%, shock 0 | -0.0085 (-0.407 vs -0.399) | [-0.0325, 0.012] | 0.49 | 0.896 |
| H1 speed_s, shock 0 | -11 (577 vs 588) | [-33, 0] | 0.055 | 0.495 |
| H2 recovery slope mm0, shock 0 | -0.131 | [-0.273, 0.0103] | 0.0692 | 0.495 |
| H2 recovery slope mm1, shock 0 | +0.432 | [0.0856, 0.778] | 0.0145 | 0.159 |
| H3 frequency interaction, shock 0 | IRR 6.647 | [0.933, 47.4] | 0.0586 | 0.495 |
| H3 recovery interaction, shock 0 | +0.563 | [0.192, 0.934] | 0.00295 | 0.0383 |
| H1 frequency, shock 1 | IRR 1.402 (NB) | [1.18, 1.66] | 0.000107 | 0.0015 |
| H1 depth_%, shock 1 | -0.0565 (-0.538 vs -0.481) | [-0.146, 0.009] | 0.121 | 0.605 |
| H1 speed_s, shock 1 | -38 (506 vs 544) | [-65.5, -9.99] | 0.005 | 0.06 |
| H2 recovery slope mm0, shock 1 | -0.043 | [-0.155, 0.0686] | 0.448 | 0.896 |
| H2 recovery slope mm1, shock 1 | +0.219 | [-0.025, 0.462] | 0.0785 | 0.495 |
| H3 frequency interaction, shock 1 | IRR 1.378 | [0.822, 2.31] | 0.224 | 0.896 |
| H3 recovery interaction, shock 1 | +0.262 | [0.00433, 0.52] | 0.0463 | 0.463 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.09 (-3.6 vs -0.504) | [-3.91, -2.5] | 0.0005 |
| 1 | -3.57 (-4.84 vs -1.28) | [-4.33, -3.21] | 0.0005 |


## Variant eta0

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.14 |          0.96 |    0    |         nan |              302 |            -0.4  |              581 |               0.08 |
|         0 |        0   |         1 |    100 |        1.12 |          2.07 |    0.03 |         nan |              302 |            -1.28 |              536 |               0.62 |
|         0 |        0.5 |         0 |    100 |        0.18 |          1.1  |    0    |         296 |              301 |            -0.4  |              573 |               0.14 |
|         0 |        0.5 |         1 |    100 |        1.15 |          2.21 |    0.13 |         296 |              301 |            -0.89 |              550 |               0.54 |
|         1 |        0   |         0 |    100 |        0.3  |          1.15 |    0.12 |         nan |              302 |            -0.41 |              574 |               0.12 |
|         1 |        0   |         1 |    100 |        1.29 |          2.22 |    1.81 |         nan |              302 |            -2.08 |              512 |               0.75 |
|         1 |        0.5 |         0 |    100 |        0.22 |          1.15 |    0.12 |         290 |              301 |            -0.42 |              563 |               0.14 |
|         1 |        0.5 |         1 |    100 |        1.29 |          2.33 |    1.46 |         280 |              301 |            -1.74 |              486 |               0.75 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 2.143 (NB) | [1.21, 3.79] | 0.00876 | 0.108 |
| H1 depth_%, shock 0 | -0.0075 (-0.408 vs -0.401) | [-0.027, 0.0165] | 0.732 | 1 |
| H1 speed_s, shock 0 | -7 (574 vs 581) | [-26.5, 5.51] | 0.222 | 1 |
| H2 recovery slope mm0, shock 0 | +0.110 | [-0.0188, 0.239] | 0.0942 | 1 |
| H2 recovery slope mm1, shock 0 | -0.026 | [-0.162, 0.109] | 0.703 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.325 | [0.0768, 1.38] | 0.128 | 1 |
| H3 recovery interaction, shock 0 | -0.136 | [-0.306, 0.033] | 0.115 | 1 |
| H1 frequency, shock 1 | IRR 1.152 (NB) | [1.04, 1.28] | 0.00833 | 0.108 |
| H1 depth_%, shock 1 | -0.801 (-2.08 vs -1.28) | [-1.52, -0.295] | 0.0005 | 0.007 |
| H1 speed_s, shock 1 | -24 (512 vs 536) | [-64.5, 17] | 0.299 | 1 |
| H2 recovery slope mm0, shock 1 | -0.016 | [-0.0971, 0.0642] | 0.689 | 1 |
| H2 recovery slope mm1, shock 1 | -0.115 | [-0.3, 0.0698] | 0.222 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.949 | [0.732, 1.23] | 0.69 | 1 |
| H3 recovery interaction, shock 1 | -0.099 | [-0.287, 0.0899] | 0.305 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -2.88 (-3.62 vs -0.742) | [-3.2, -1.72] | 0.0005 |
| 1 | -1.54 (-5.56 vs -4.03) | [-3.09, -0.533] | 0.004 |


## Variant k_double

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |            588   |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |            544   |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.18 |          0.93 |    0    |         170 |              301 |            -0.4  |            582   |               0.12 |
|         0 |        0.5 |         1 |    100 |        1.12 |          1.92 |    0    |         174 |              301 |            -0.5  |            538   |               0.52 |
|         1 |        0   |         0 |    100 |        0.29 |          1.09 |    0.06 |         nan |              302 |            -0.41 |            577   |               0.08 |
|         1 |        0   |         1 |    100 |        1.57 |          2.64 |    0.3  |         nan |              302 |            -0.54 |            506   |               0.5  |
|         1 |        0.5 |         0 |    100 |        0.37 |          1.22 |    0.1  |         168 |              301 |            -0.42 |            569.5 |               0.18 |
|         1 |        0.5 |         1 |    100 |        1.7  |          2.81 |    0.33 |         168 |              301 |            -0.57 |            505   |               0.47 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.611 (NB) | [0.74, 3.51] | 0.23 | 1 |
| H1 depth_%, shock 0 | -0.0085 (-0.407 vs -0.399) | [-0.0325, 0.012] | 0.49 | 1 |
| H1 speed_s, shock 0 | -11 (577 vs 588) | [-33, 0] | 0.055 | 0.605 |
| H2 recovery slope mm0, shock 0 | -0.044 | [-0.177, 0.0904] | 0.524 | 1 |
| H2 recovery slope mm1, shock 0 | +0.261 | [-0.0619, 0.583] | 0.113 | 0.906 |
| H3 frequency interaction, shock 0 | IRR 1.628 | [0.432, 6.14] | 0.472 | 1 |
| H3 recovery interaction, shock 0 | +0.304 | [-0.024, 0.632] | 0.0693 | 0.654 |
| H1 frequency, shock 1 | IRR 1.402 (NB) | [1.18, 1.66] | 0.000107 | 0.0015 |
| H1 depth_%, shock 1 | -0.0565 (-0.538 vs -0.481) | [-0.146, 0.009] | 0.121 | 0.906 |
| H1 speed_s, shock 1 | -38 (506 vs 544) | [-65.5, -9.99] | 0.005 | 0.065 |
| H2 recovery slope mm0, shock 1 | -0.001 | [-0.113, 0.112] | 0.992 | 1 |
| H2 recovery slope mm1, shock 1 | +0.265 | [0.00749, 0.523] | 0.0437 | 0.524 |
| H3 frequency interaction, shock 1 | IRR 1.172 | [0.78, 1.76] | 0.444 | 1 |
| H3 recovery interaction, shock 1 | +0.266 | [-0.0169, 0.548] | 0.0654 | 0.654 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.09 (-3.6 vs -0.504) | [-3.91, -2.5] | 0.0005 |
| 1 | -3.57 (-4.84 vs -1.28) | [-4.33, -3.21] | 0.0005 |


## Variant k_half

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |              588 |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |              544 |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.2  |          0.88 |    0    |         362 |              301 |            -0.39 |              573 |               0.16 |
|         0 |        0.5 |         1 |    100 |        1.12 |          1.95 |    0    |         364 |              301 |            -0.47 |              551 |               0.54 |
|         1 |        0   |         0 |    100 |        0.29 |          1.09 |    0.06 |         nan |              302 |            -0.41 |              577 |               0.08 |
|         1 |        0   |         1 |    100 |        1.57 |          2.64 |    0.3  |         nan |              302 |            -0.54 |              506 |               0.5  |
|         1 |        0.5 |         0 |    100 |        0.32 |          1.19 |    0.05 |         359 |              301 |            -0.42 |              568 |               0.2  |
|         1 |        0.5 |         1 |    100 |        1.62 |          2.65 |    0.38 |         356 |              301 |            -0.57 |              488 |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.611 (NB) | [0.74, 3.51] | 0.23 | 1 |
| H1 depth_%, shock 0 | -0.0085 (-0.407 vs -0.399) | [-0.0325, 0.012] | 0.49 | 1 |
| H1 speed_s, shock 0 | -11 (577 vs 588) | [-33, 0] | 0.055 | 0.66 |
| H2 recovery slope mm0, shock 0 | +0.013 | [-0.106, 0.132] | 0.835 | 1 |
| H2 recovery slope mm1, shock 0 | +0.236 | [-0.0695, 0.542] | 0.13 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.986 | [0.188, 5.16] | 0.987 | 1 |
| H3 recovery interaction, shock 0 | +0.224 | [-0.106, 0.553] | 0.183 | 1 |
| H1 frequency, shock 1 | IRR 1.402 (NB) | [1.18, 1.66] | 0.000107 | 0.0015 |
| H1 depth_%, shock 1 | -0.0565 (-0.538 vs -0.481) | [-0.146, 0.009] | 0.121 | 1 |
| H1 speed_s, shock 1 | -38 (506 vs 544) | [-65.5, -9.99] | 0.005 | 0.065 |
| H2 recovery slope mm0, shock 1 | +0.036 | [-0.0883, 0.16] | 0.572 | 1 |
| H2 recovery slope mm1, shock 1 | +0.160 | [-0.142, 0.462] | 0.3 | 1 |
| H3 frequency interaction, shock 1 | IRR 1.065 | [0.728, 1.56] | 0.747 | 1 |
| H3 recovery interaction, shock 1 | +0.124 | [-0.206, 0.454] | 0.462 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.09 (-3.6 vs -0.504) | [-3.91, -2.5] | 0.0005 |
| 1 | -3.57 (-4.84 vs -1.28) | [-4.33, -3.21] | 0.0005 |


## Variant level_only

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |              588 |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |              544 |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.26 |          1.16 |    0    |         292 |              301 |            -0.39 |              579 |               0.18 |
|         0 |        0.5 |         1 |    100 |        1.11 |          2.02 |    0    |         295 |              301 |            -0.47 |              532 |               0.46 |
|         1 |        0   |         0 |    100 |        0.41 |          1.1  |    0.02 |         nan |              302 |            -0.41 |              559 |               0.19 |
|         1 |        0   |         1 |    100 |        1.43 |          2.25 |    0.06 |         nan |              302 |            -0.52 |              502 |               0.57 |
|         1 |        0.5 |         0 |    100 |        0.46 |          1.14 |    0.05 |         290 |              301 |            -0.42 |              553 |               0.28 |
|         1 |        0.5 |         1 |    100 |        1.51 |          2.26 |    0.07 |         289 |              301 |            -0.5  |              459 |               0.55 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 2.278 (NB) | [0.76, 6.83] | 0.142 | 1 |
| H1 depth_%, shock 0 | -0.016 (-0.414 vs -0.399) | [-0.041, 0.008] | 0.299 | 1 |
| H1 speed_s, shock 0 | -29 (559 vs 588) | [-93.5, -4] | 0.017 | 0.238 |
| H2 recovery slope mm0, shock 0 | +0.071 | [-0.0615, 0.203] | 0.294 | 1 |
| H2 recovery slope mm1, shock 0 | +0.035 | [-0.265, 0.335] | 0.818 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.603 | [0.0444, 8.2] | 0.704 | 1 |
| H3 recovery interaction, shock 0 | -0.036 | [-0.374, 0.303] | 0.837 | 1 |
| H1 frequency, shock 1 | IRR 1.277 (NB) | [0.959, 1.7] | 0.0944 | 1 |
| H1 depth_%, shock 1 | -0.043 (-0.524 vs -0.481) | [-0.091, 0.008] | 0.084 | 1 |
| H1 speed_s, shock 1 | -42 (502 vs 544) | [-86, -2.49] | 0.041 | 0.533 |
| H2 recovery slope mm0, shock 1 | -0.077 | [-0.228, 0.0734] | 0.316 | 1 |
| H2 recovery slope mm1, shock 1 | -0.034 | [-0.143, 0.0749] | 0.541 | 1 |
| H3 frequency interaction, shock 1 | IRR 1.135 | [0.573, 2.25] | 0.716 | 1 |
| H3 recovery interaction, shock 1 | +0.043 | [-0.136, 0.222] | 0.637 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -0.359 (-0.863 vs -0.504) | [-0.525, 0.0188] | 0.122 |
| 1 | -1.29 (-2.56 vs -1.28) | [-3.4, 0.0605] | 0.105 |


## Variant rate_only

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |            588   |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |            544   |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.26 |          1.16 |    0    |         292 |              301 |            -0.39 |            579   |               0.18 |
|         0 |        0.5 |         1 |    100 |        1.11 |          2.02 |    0    |         295 |              301 |            -0.47 |            532   |               0.46 |
|         1 |        0   |         0 |    100 |        0.17 |          0.86 |    0.02 |         nan |              302 |            -0.41 |            577.5 |               0.08 |
|         1 |        0   |         1 |    100 |        1.34 |          2.22 |    0.29 |         nan |              302 |            -0.51 |            498.5 |               0.56 |
|         1 |        0.5 |         0 |    100 |        0.2  |          0.93 |    0.04 |         291 |              301 |            -0.41 |            563   |               0.17 |
|         1 |        0.5 |         1 |    100 |        1.27 |          2.21 |    0.33 |         290 |              301 |            -0.56 |            468   |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 0.944 (NB) | [0.512, 1.74] | 0.855 | 1 |
| H1 depth_%, shock 0 | -0.007 (-0.406 vs -0.399) | [-0.0195, 0.0115] | 0.553 | 1 |
| H1 speed_s, shock 0 | -10.5 (578 vs 588) | [-27, -1.5] | 0.032 | 0.384 |
| H2 recovery slope mm0, shock 0 | +0.071 | [-0.0615, 0.203] | 0.294 | 1 |
| H2 recovery slope mm1, shock 0 | +0.168 | [-0.0611, 0.397] | 0.151 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.663 | [0.127, 3.47] | 0.627 | 1 |
| H3 recovery interaction, shock 0 | +0.097 | [-0.164, 0.358] | 0.465 | 1 |
| H1 frequency, shock 1 | IRR 1.196 (NB) | [1.04, 1.37] | 0.00961 | 0.125 |
| H1 depth_%, shock 1 | -0.032 (-0.513 vs -0.481) | [-0.133, 0.004] | 0.08 | 0.88 |
| H1 speed_s, shock 1 | -45.5 (498 vs 544) | [-76, -16] | 0.005 | 0.07 |
| H2 recovery slope mm0, shock 1 | -0.077 | [-0.228, 0.0734] | 0.316 | 1 |
| H2 recovery slope mm1, shock 1 | -0.088 | [-0.305, 0.129] | 0.427 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.915 | [0.618, 1.35] | 0.655 | 1 |
| H3 recovery interaction, shock 1 | -0.011 | [-0.29, 0.268] | 0.938 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.32 (-3.82 vs -0.504) | [-3.95, -2.24] | 0.0005 |
| 1 | -4.14 (-5.41 vs -1.28) | [-4.67, -3.52] | 0.0005 |


## Variant rest2400

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.2  |          0.95 |    0    |         nan |              302 |            -0.41 |            583   |               0.12 |
|         0 |        0   |         1 |    100 |        1.15 |          1.87 |    0    |         nan |              302 |            -0.5  |            543   |               0.53 |
|         0 |        0.5 |         0 |    100 |        0.16 |          1.07 |    0.01 |         288 |              301 |            -0.4  |            575   |               0.12 |
|         0 |        0.5 |         1 |    100 |        1.09 |          2.1  |    0.03 |         290 |              301 |            -0.45 |            541.5 |               0.46 |
|         1 |        0   |         0 |    100 |        0.44 |          1.19 |    0.06 |         nan |              302 |            -0.41 |            576   |               0.17 |
|         1 |        0   |         1 |    100 |        1.93 |          2.88 |    0.2  |         nan |              302 |            -0.58 |            483   |               0.57 |
|         1 |        0.5 |         0 |    100 |        0.58 |          1.4  |    0.08 |         284 |              301 |            -0.42 |            560.5 |               0.23 |
|         1 |        0.5 |         1 |    100 |        2.24 |          3.4  |    0.38 |         278 |              301 |            -0.56 |            474.5 |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 2.200 (NB) | [1.15, 4.22] | 0.0175 | 0.21 |
| H1 depth_%, shock 0 | -0.001 (-0.414 vs -0.413) | [-0.035, 0.0175] | 0.839 | 1 |
| H1 speed_s, shock 0 | -7 (576 vs 583) | [-28, 2] | 0.161 | 1 |
| H2 recovery slope mm0, shock 0 | +0.022 | [-0.109, 0.152] | 0.746 | 1 |
| H2 recovery slope mm1, shock 0 | +0.084 | [-0.106, 0.274] | 0.386 | 1 |
| H3 frequency interaction, shock 0 | IRR 2.715 | [0.444, 16.6] | 0.279 | 1 |
| H3 recovery interaction, shock 0 | +0.063 | [-0.167, 0.292] | 0.594 | 1 |
| H1 frequency, shock 1 | IRR 1.678 (NB) | [1.42, 1.99] | 1.57e-09 | 2.19e-08 |
| H1 depth_%, shock 1 | -0.079 (-0.579 vs -0.5) | [-0.151, -0.00699] | 0.031 | 0.341 |
| H1 speed_s, shock 1 | -60 (483 vs 543) | [-119, -13] | 0.012 | 0.156 |
| H2 recovery slope mm0, shock 1 | -0.029 | [-0.131, 0.0725] | 0.572 | 1 |
| H2 recovery slope mm1, shock 1 | -0.052 | [-0.151, 0.0461] | 0.297 | 1 |
| H3 frequency interaction, shock 1 | IRR 1.499 | [0.953, 2.36] | 0.0801 | 0.801 |
| H3 recovery interaction, shock 1 | -0.023 | [-0.166, 0.119] | 0.751 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.04 (-3.62 vs -0.577) | [-3.52, -2.42] | 0.001 |
| 1 | -3.82 (-4.95 vs -1.13) | [-4.13, -3.42] | 0.0005 |


## Variant rest600

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.08 |          0.9  |    0    |         nan |              302 |            -0.4  |            587.5 |               0.09 |
|         0 |        0   |         1 |    100 |        0.95 |          1.83 |    0    |         nan |              302 |            -0.51 |            543   |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.23 |          0.97 |    0    |         294 |              301 |            -0.4  |            584   |               0.15 |
|         0 |        0.5 |         1 |    100 |        1.06 |          1.8  |    0    |         296 |              301 |            -0.5  |            552   |               0.51 |
|         1 |        0   |         0 |    100 |        0.37 |          1.24 |    0.1  |         nan |              302 |            -0.46 |            566   |               0.16 |
|         1 |        0   |         1 |    100 |        1.58 |          3.01 |    0.53 |         nan |              302 |            -0.74 |            533   |               0.46 |
|         1 |        0.5 |         0 |    100 |        0.31 |          1.12 |    0.08 |         288 |              301 |            -0.41 |            561   |               0.14 |
|         1 |        0.5 |         1 |    100 |        1.4  |          2.5  |    0.31 |         284 |              301 |            -0.69 |            498.5 |               0.51 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 4.625 (NB) | [2.01, 10.6] | 0.000314 | 0.00408 |
| H1 depth_%, shock 0 | -0.0585 (-0.456 vs -0.398) | [-0.092, -0.019] | 0.0005 | 0.006 |
| H1 speed_s, shock 0 | -21.5 (566 vs 588) | [-36.5, -2.5] | 0.023 | 0.23 |
| H2 recovery slope mm0, shock 0 | +0.113 | [-0.0174, 0.244] | 0.0893 | 0.714 |
| H2 recovery slope mm1, shock 0 | +0.010 | [-0.209, 0.228] | 0.931 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.085 | [0.00938, 0.769] | 0.0283 | 0.254 |
| H3 recovery interaction, shock 0 | -0.104 | [-0.36, 0.153] | 0.429 | 1 |
| H1 frequency, shock 1 | IRR 1.663 (NB) | [1.37, 2.02] | 2.1e-07 | 2.94e-06 |
| H1 depth_%, shock 1 | -0.231 (-0.738 vs -0.507) | [-0.436, -0.08] | 0.0005 | 0.006 |
| H1 speed_s, shock 1 | -10 (533 vs 543) | [-39, 14.5] | 0.45 | 1 |
| H2 recovery slope mm0, shock 1 | +0.006 | [-0.0997, 0.111] | 0.914 | 1 |
| H2 recovery slope mm1, shock 1 | +0.083 | [-0.0874, 0.253] | 0.34 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.631 | [0.339, 1.17] | 0.145 | 1 |
| H3 recovery interaction, shock 1 | +0.077 | [-0.127, 0.281] | 0.46 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.38 (-3.9 vs -0.526) | [-4.32, -2.9] | 0.0005 |
| 1 | -4.11 (-5.21 vs -1.11) | [-4.76, -3.66] | 0.0005 |


## Variant spread0

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    100 |        0.18 |          0.98 |    0    |         nan |              302 |            -0.4  |            588   |               0.16 |
|         0 |        0   |         1 |    100 |        1.12 |          2    |    0.01 |         nan |              302 |            -0.48 |            544   |               0.48 |
|         0 |        0.5 |         0 |    100 |        0.26 |          1.16 |    0    |         292 |              301 |            -0.39 |            579   |               0.18 |
|         0 |        0.5 |         1 |    100 |        1.11 |          2.02 |    0    |         295 |              301 |            -0.47 |            532   |               0.46 |
|         1 |        0   |         0 |    100 |        0.18 |          0.88 |    0    |         nan |              302 |            -0.41 |            577.5 |               0.09 |
|         1 |        0   |         1 |    100 |        1.55 |          2.44 |    0.26 |         nan |              302 |            -0.59 |            520   |               0.54 |
|         1 |        0.5 |         0 |    100 |        0.28 |          1.02 |    0.05 |         287 |              301 |            -0.41 |            572.5 |               0.18 |
|         1 |        0.5 |         1 |    100 |        1.34 |          2.4  |    0.33 |         284 |              301 |            -0.52 |            501.5 |               0.51 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.000 (NB) | [0.537, 1.86] | 1 | 1 |
| H1 depth_%, shock 0 | -0.008 (-0.406 vs -0.399) | [-0.028, 0.0105] | 0.583 | 1 |
| H1 speed_s, shock 0 | -10.5 (578 vs 588) | [-29, -1] | 0.045 | 0.495 |
| H2 recovery slope mm0, shock 0 | +0.071 | [-0.0615, 0.203] | 0.294 | 1 |
| H2 recovery slope mm1, shock 0 | +0.208 | [0.0396, 0.376] | 0.0154 | 0.185 |
| H3 frequency interaction, shock 0 | IRR 1.160 | [0.205, 6.57] | 0.867 | 1 |
| H3 recovery interaction, shock 0 | +0.137 | [-0.0587, 0.333] | 0.17 | 1 |
| H1 frequency, shock 1 | IRR 1.384 (NB) | [1.16, 1.65] | 0.000246 | 0.00345 |
| H1 depth_%, shock 1 | -0.104 (-0.585 vs -0.481) | [-0.141, -0.047] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -24 (520 vs 544) | [-61, 8] | 0.138 | 1 |
| H2 recovery slope mm0, shock 1 | -0.077 | [-0.228, 0.0734] | 0.316 | 1 |
| H2 recovery slope mm1, shock 1 | +0.027 | [-0.0781, 0.132] | 0.613 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.761 | [0.496, 1.17] | 0.211 | 1 |
| H3 recovery interaction, shock 1 | +0.104 | [-0.0699, 0.278] | 0.241 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -2.33 (-2.84 vs -0.504) | [-2.85, -0.0441] | 0.011 |
| 1 | -3.73 (-5.01 vs -1.28) | [-4.35, -3.19] | 0.0005 |

