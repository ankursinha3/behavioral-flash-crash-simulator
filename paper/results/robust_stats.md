# Statistics: robust (Definition A, k = 3)


## Variant band2

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.21  |         1.016 |   0.01  |         nan |              302 |            -0.39 |            582   |               0.11 |
|         0 |        0   |         1 |    500 |       1.072 |         1.968 |   0.03  |         nan |              302 |            -0.48 |            546   |               0.46 |
|         0 |        0.5 |         0 |    100 |       0.26  |         1.16  |   0.04  |         292 |              301 |            -0.39 |            577   |               0.18 |
|         0 |        0.5 |         1 |    100 |       1.11  |         2.04  |   0.06  |         295 |              301 |            -0.47 |            532   |               0.46 |
|         1 |        0   |         0 |    500 |       0.394 |         1.2   |   0.126 |         nan |              302 |            -0.42 |            569   |               0.16 |
|         1 |        0   |         1 |    500 |       1.788 |         2.896 |   0.688 |         nan |              302 |            -0.55 |            493.5 |               0.48 |
|         1 |        0.5 |         0 |    100 |       0.53  |         1.43  |   0.14  |         287 |              301 |            -0.43 |            549   |               0.22 |
|         1 |        0.5 |         1 |    100 |       1.79  |         2.91  |   0.52  |         282 |              301 |            -0.56 |            470   |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.876 (NB) | [1.37, 2.58] | 0.000101 | 0.00131 |
| H1 depth_%, shock 0 | -0.0235 (-0.417 vs -0.394) | [-0.043, -0.0115] | 0.001 | 0.012 |
| H1 speed_s, shock 0 | -13 (569 vs 582) | [-24.5, -3] | 0.011 | 0.099 |
| H2 recovery slope mm0, shock 0 | +0.123 | [0.000838, 0.245] | 0.0484 | 0.388 |
| H2 recovery slope mm1, shock 0 | +0.054 | [-0.0811, 0.19] | 0.431 | 1 |
| H3 frequency interaction, shock 0 | IRR 1.180 | [0.326, 4.27] | 0.8 | 1 |
| H3 recovery interaction, shock 0 | -0.069 | [-0.252, 0.114] | 0.463 | 1 |
| H1 frequency, shock 1 | IRR 1.668 (NB) | [1.54, 1.81] | 4.73e-34 | 6.62e-33 |
| H1 depth_%, shock 1 | -0.0675 (-0.551 vs -0.483) | [-0.09, -0.037] | 0.001 | 0.012 |
| H1 speed_s, shock 1 | -52.5 (494 vs 546) | [-71, -36.5] | 0.001 | 0.012 |
| H2 recovery slope mm0, shock 1 | -0.057 | [-0.298, 0.184] | 0.642 | 1 |
| H2 recovery slope mm1, shock 1 | +0.011 | [-0.0898, 0.112] | 0.829 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.935 | [0.598, 1.46] | 0.767 | 1 |
| H3 recovery interaction, shock 1 | +0.068 | [-0.177, 0.313] | 0.585 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -4.22 (-4.76 vs -0.541) | [-4.48, -3.96] | 0.001 |
| 1 | -5.28 (-6.51 vs -1.22) | [-5.65, -5.05] | 0.001 |


## Variant baucells

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.204 |         1.002 |   0.006 |         nan |              302 |            -0.39 |              582 |               0.11 |
|         0 |        0   |         1 |    500 |       1.068 |         1.958 |   0.008 |         nan |              302 |            -0.48 |              546 |               0.46 |
|         0 |        0.5 |         0 |    500 |       0.162 |         0.988 |   0.004 |         247 |              303 |            -0.39 |              586 |               0.07 |
|         0 |        0.5 |         1 |    500 |       1.05  |         1.906 |   0.008 |         250 |              303 |            -0.49 |              535 |               0.51 |
|         1 |        0   |         0 |    500 |       0.3   |         1.088 |   0.08  |         nan |              302 |            -0.41 |              578 |               0.12 |
|         1 |        0   |         1 |    500 |       1.574 |         2.69  |   0.39  |         nan |              302 |            -0.53 |              508 |               0.46 |
|         1 |        0.5 |         0 |    500 |       0.3   |         1.102 |   0.074 |         242 |              303 |            -0.41 |              575 |               0.18 |
|         1 |        0.5 |         1 |    500 |       1.544 |         2.63  |   0.362 |         239 |              303 |            -0.54 |              515 |               0.47 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.471 (NB) | [1.11, 1.94] | 0.00649 | 0.0649 |
| H1 depth_%, shock 0 | -0.016 (-0.41 vs -0.394) | [-0.031, -0.008] | 0.001 | 0.013 |
| H1 speed_s, shock 0 | -4 (578 vs 582) | [-12, 2.5] | 0.285 | 1 |
| H2 recovery slope mm0, shock 0 | -0.025 | [-0.0898, 0.0406] | 0.459 | 1 |
| H2 recovery slope mm1, shock 0 | +0.061 | [-0.0682, 0.191] | 0.353 | 1 |
| H3 frequency interaction, shock 0 | IRR 1.586 | [0.722, 3.48] | 0.251 | 1 |
| H3 recovery interaction, shock 0 | +0.086 | [-0.055, 0.227] | 0.232 | 1 |
| H1 frequency, shock 1 | IRR 1.474 (NB) | [1.37, 1.59] | 2.74e-23 | 3.84e-22 |
| H1 depth_%, shock 1 | -0.051 (-0.534 vs -0.483) | [-0.085, -0.0215] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -38 (508 vs 546) | [-50.5, -21] | 0.001 | 0.013 |
| H2 recovery slope mm0, shock 1 | +0.011 | [-0.0385, 0.0608] | 0.66 | 1 |
| H2 recovery slope mm1, shock 1 | +0.045 | [-0.0793, 0.168] | 0.481 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.996 | [0.822, 1.21] | 0.963 | 1 |
| H3 recovery interaction, shock 1 | +0.033 | [-0.0984, 0.165] | 0.62 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.34 (-3.87 vs -0.531) | [-3.73, -3.02] | 0.001 |
| 1 | -4.1 (-5.28 vs -1.18) | [-4.32, -3.83] | 0.001 |


## Variant dose5

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.324 |         1.388 |   0     |         nan |              302 |            -0.4  |            575.5 |               0.14 |
|         0 |        0   |         1 |    500 |       1.348 |         2.442 |   0.002 |         nan |              302 |            -0.46 |            535   |               0.45 |
|         0 |        0.5 |         0 |    500 |       0.244 |         1.26  |   0     |         250 |              302 |            -0.4  |            580   |               0.11 |
|         0 |        0.5 |         1 |    500 |       1.216 |         2.248 |   0     |         253 |              302 |            -0.47 |            541.5 |               0.46 |
|         1 |        0   |         0 |    500 |       0.572 |         1.644 |   0.072 |         nan |              302 |            -0.4  |            570   |               0.19 |
|         1 |        0   |         1 |    500 |       2.25  |         3.626 |   0.456 |         nan |              302 |            -0.53 |            498   |               0.45 |
|         1 |        0.5 |         0 |    500 |       0.34  |         1.338 |   0.056 |         248 |              302 |            -0.4  |            580   |               0.15 |
|         1 |        0.5 |         1 |    500 |       1.764 |         3.236 |   0.524 |         244 |              302 |            -0.55 |            515   |               0.39 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.765 (NB) | [1.41, 2.21] | 5.93e-07 | 7.71e-06 |
| H1 depth_%, shock 0 | -0.0045 (-0.403 vs -0.398) | [-0.0115, 0.003] | 0.257 | 1 |
| H1 speed_s, shock 0 | -5.5 (570 vs 576) | [-12, 2] | 0.243 | 1 |
| H2 recovery slope mm0, shock 0 | -0.064 | [-0.123, -0.00514] | 0.0331 | 0.265 |
| H2 recovery slope mm1, shock 0 | -0.116 | [-0.212, -0.0203] | 0.0175 | 0.157 |
| H3 frequency interaction, shock 0 | IRR 0.623 | [0.336, 1.15] | 0.132 | 0.925 |
| H3 recovery interaction, shock 0 | -0.052 | [-0.164, 0.0607] | 0.367 | 1 |
| H1 frequency, shock 1 | IRR 1.669 (NB) | [1.56, 1.78] | 2.27e-51 | 3.17e-50 |
| H1 depth_%, shock 1 | -0.071 (-0.529 vs -0.458) | [-0.103, -0.0455] | 0.001 | 0.012 |
| H1 speed_s, shock 1 | -37 (498 vs 535) | [-54, -23.5] | 0.001 | 0.012 |
| H2 recovery slope mm0, shock 1 | -0.004 | [-0.0479, 0.039] | 0.841 | 1 |
| H2 recovery slope mm1, shock 1 | -0.068 | [-0.162, 0.0262] | 0.158 | 0.947 |
| H3 frequency interaction, shock 1 | IRR 0.755 | [0.635, 0.898] | 0.00149 | 0.0149 |
| H3 recovery interaction, shock 1 | -0.063 | [-0.164, 0.0377] | 0.219 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.15 (-3.69 vs -0.549) | [-3.4, -2.99] | 0.001 |
| 1 | -4.5 (-5.84 vs -1.34) | [-4.84, -4.23] | 0.001 |


## Variant eta0

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.21  |         1.076 |   0     |         nan |              302 |            -0.4  |              581 |               0.14 |
|         0 |        0   |         1 |    500 |       1.164 |         2.058 |   0.036 |         nan |              302 |            -1.16 |              527 |               0.67 |
|         0 |        0.5 |         0 |    100 |       0.18  |         1.1   |   0     |         296 |              301 |            -0.4  |              573 |               0.14 |
|         0 |        0.5 |         1 |    100 |       1.15  |         2.21  |   0.13  |         296 |              301 |            -0.89 |              550 |               0.54 |
|         1 |        0   |         0 |    500 |       0.248 |         1.026 |   0.086 |         nan |              302 |            -0.4  |              574 |               0.12 |
|         1 |        0   |         1 |    500 |       1.246 |         2.13  |   1.334 |         nan |              303 |            -1.95 |              529 |               0.8  |
|         1 |        0.5 |         0 |    100 |       0.22  |         1.15  |   0.12  |         290 |              301 |            -0.42 |              563 |               0.14 |
|         1 |        0.5 |         1 |    100 |       1.29  |         2.33  |   1.46  |         280 |              301 |            -1.74 |              486 |               0.75 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.181 (NB) | [0.938, 1.49] | 0.158 | 1 |
| H1 depth_%, shock 0 | -0.001 (-0.397 vs -0.396) | [-0.013, 0.00551] | 0.649 | 1 |
| H1 speed_s, shock 0 | -7 (574 vs 581) | [-12, 0] | 0.079 | 0.948 |
| H2 recovery slope mm0, shock 0 | +0.026 | [-0.0852, 0.137] | 0.646 | 1 |
| H2 recovery slope mm1, shock 0 | +0.020 | [-0.116, 0.155] | 0.778 | 1 |
| H3 frequency interaction, shock 0 | IRR 1.071 | [0.356, 3.22] | 0.903 | 1 |
| H3 recovery interaction, shock 0 | -0.007 | [-0.148, 0.135] | 0.928 | 1 |
| H1 frequency, shock 1 | IRR 1.070 (NB) | [1.01, 1.13] | 0.0134 | 0.174 |
| H1 depth_%, shock 1 | -0.784 (-1.95 vs -1.16) | [-1.09, -0.529] | 0.001 | 0.014 |
| H1 speed_s, shock 1 | +2 (529 vs 527) | [-16, 13.5] | 0.911 | 1 |
| H2 recovery slope mm0, shock 1 | -0.048 | [-0.154, 0.0579] | 0.375 | 1 |
| H2 recovery slope mm1, shock 1 | -0.100 | [-0.293, 0.0934] | 0.312 | 1 |
| H3 frequency interaction, shock 1 | IRR 1.098 | [0.883, 1.37] | 0.399 | 1 |
| H3 recovery interaction, shock 1 | -0.052 | [-0.253, 0.149] | 0.614 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -2.91 (-3.49 vs -0.571) | [-3.07, -2.63] | 0.001 |
| 1 | -2.24 (-6.01 vs -3.76) | [-2.69, -1.63] | 0.001 |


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
| 0 | -3.09 (-3.6 vs -0.504) | [-3.91, -2.5] | 0.001 |
| 1 | -3.57 (-4.84 vs -1.28) | [-4.33, -3.21] | 0.001 |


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
| 0 | -3.09 (-3.6 vs -0.504) | [-3.91, -2.5] | 0.001 |
| 1 | -3.57 (-4.84 vs -1.28) | [-4.33, -3.21] | 0.001 |


## Variant level_only

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.204 |         1.002 |   0.006 |         nan |              302 |            -0.39 |              582 |               0.11 |
|         0 |        0   |         1 |    500 |       1.068 |         1.958 |   0.008 |         nan |              302 |            -0.48 |              546 |               0.46 |
|         0 |        0.5 |         0 |    100 |       0.26  |         1.16  |   0     |         292 |              301 |            -0.39 |              579 |               0.18 |
|         0 |        0.5 |         1 |    100 |       1.11  |         2.02  |   0     |         295 |              301 |            -0.47 |              532 |               0.46 |
|         1 |        0   |         0 |    500 |       0.342 |         1.034 |   0.034 |         nan |              302 |            -0.41 |              570 |               0.17 |
|         1 |        0   |         1 |    500 |       1.344 |         2.158 |   0.08  |         nan |              302 |            -0.53 |              502 |               0.5  |
|         1 |        0.5 |         0 |    100 |       0.46  |         1.14  |   0.05  |         290 |              301 |            -0.42 |              553 |               0.28 |
|         1 |        0.5 |         1 |    100 |       1.51  |         2.26  |   0.07  |         289 |              301 |            -0.5  |              459 |               0.55 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.676 (NB) | [1.08, 2.61] | 0.0226 | 0.249 |
| H1 depth_%, shock 0 | -0.012 (-0.406 vs -0.394) | [-0.024, 0.001] | 0.1 | 0.7 |
| H1 speed_s, shock 0 | -12 (570 vs 582) | [-24, -1] | 0.035 | 0.35 |
| H2 recovery slope mm0, shock 0 | +0.109 | [-0.0083, 0.227] | 0.0685 | 0.572 |
| H2 recovery slope mm1, shock 0 | +0.206 | [-0.0116, 0.424] | 0.0635 | 0.572 |
| H3 frequency interaction, shock 0 | IRR 1.114 | [0.211, 5.88] | 0.899 | 1 |
| H3 recovery interaction, shock 0 | +0.097 | [-0.143, 0.337] | 0.427 | 1 |
| H1 frequency, shock 1 | IRR 1.258 (NB) | [1.13, 1.41] | 4.6e-05 | 0.000644 |
| H1 depth_%, shock 1 | -0.043 (-0.526 vs -0.483) | [-0.063, -0.019] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -44 (502 vs 546) | [-57, -19.5] | 0.001 | 0.013 |
| H2 recovery slope mm0, shock 1 | -0.041 | [-0.197, 0.116] | 0.609 | 1 |
| H2 recovery slope mm1, shock 1 | +0.109 | [-0.0312, 0.249] | 0.128 | 0.7 |
| H3 frequency interaction, shock 1 | IRR 1.169 | [0.696, 1.96] | 0.555 | 1 |
| H3 recovery interaction, shock 1 | +0.150 | [-0.0324, 0.331] | 0.107 | 0.7 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -0.58 (-1.11 vs -0.531) | [-2.99, -0.255] | 0.001 |
| 1 | -1.1 (-2.28 vs -1.18) | [-2.39, -0.265] | 0.001 |


## Variant rate_only

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.204 |         1.002 |   0.006 |         nan |              302 |            -0.39 |              582 |               0.11 |
|         0 |        0   |         1 |    500 |       1.068 |         1.958 |   0.008 |         nan |              302 |            -0.48 |              546 |               0.46 |
|         0 |        0.5 |         0 |    100 |       0.26  |         1.16  |   0     |         292 |              301 |            -0.39 |              579 |               0.18 |
|         0 |        0.5 |         1 |    100 |       1.11  |         2.02  |   0     |         295 |              301 |            -0.47 |              532 |               0.46 |
|         1 |        0   |         0 |    500 |       0.16  |         0.854 |   0.042 |         nan |              302 |            -0.39 |              580 |               0.09 |
|         1 |        0   |         1 |    500 |       1.348 |         2.322 |   0.342 |         nan |              302 |            -0.53 |              514 |               0.5  |
|         1 |        0.5 |         0 |    100 |       0.2   |         0.93  |   0.04  |         291 |              301 |            -0.41 |              563 |               0.17 |
|         1 |        0.5 |         1 |    100 |       1.27  |         2.21  |   0.33  |         290 |              301 |            -0.56 |              468 |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 0.784 (NB) | [0.609, 1.01] | 0.0593 | 0.593 |
| H1 depth_%, shock 0 | +0 (-0.394 vs -0.394) | [-0.01, 0.005] | 0.84 | 1 |
| H1 speed_s, shock 0 | -2 (580 vs 582) | [-7, 4] | 0.684 | 1 |
| H2 recovery slope mm0, shock 0 | +0.109 | [-0.0083, 0.227] | 0.0685 | 0.617 |
| H2 recovery slope mm1, shock 0 | +0.165 | [0.0135, 0.316] | 0.0328 | 0.361 |
| H3 frequency interaction, shock 0 | IRR 0.962 | [0.302, 3.06] | 0.948 | 1 |
| H3 recovery interaction, shock 0 | +0.056 | [-0.112, 0.223] | 0.516 | 1 |
| H1 frequency, shock 1 | IRR 1.262 (NB) | [1.19, 1.34] | 5.31e-14 | 7.44e-13 |
| H1 depth_%, shock 1 | -0.047 (-0.53 vs -0.483) | [-0.081, -0.017] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -32 (514 vs 546) | [-48, -15] | 0.001 | 0.013 |
| H2 recovery slope mm0, shock 1 | -0.041 | [-0.197, 0.116] | 0.609 | 1 |
| H2 recovery slope mm1, shock 1 | -0.052 | [-0.253, 0.149] | 0.614 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.822 | [0.608, 1.11] | 0.201 | 1 |
| H3 recovery interaction, shock 1 | -0.011 | [-0.253, 0.231] | 0.929 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.25 (-3.78 vs -0.531) | [-3.55, -2.78] | 0.001 |
| 1 | -4.17 (-5.36 vs -1.18) | [-4.41, -4.01] | 0.001 |


## Variant rest2400

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.206 |         0.984 |   0     |         nan |              302 |            -0.4  |            583   |               0.12 |
|         0 |        0   |         1 |    500 |       1.116 |         1.936 |   0.006 |         nan |              302 |            -0.5  |            545.5 |               0.5  |
|         0 |        0.5 |         0 |    100 |       0.16  |         1.07  |   0.01  |         288 |              301 |            -0.4  |            575   |               0.12 |
|         0 |        0.5 |         1 |    100 |       1.09  |         2.1   |   0.03  |         290 |              301 |            -0.45 |            541.5 |               0.46 |
|         1 |        0   |         0 |    500 |       0.4   |         1.18  |   0.076 |         nan |              302 |            -0.42 |            570   |               0.17 |
|         1 |        0   |         1 |    500 |       2.186 |         3.246 |   0.342 |         nan |              302 |            -0.56 |            474   |               0.51 |
|         1 |        0.5 |         0 |    100 |       0.58  |         1.4   |   0.08  |         284 |              301 |            -0.42 |            560.5 |               0.23 |
|         1 |        0.5 |         1 |    100 |       2.24  |         3.4   |   0.38  |         278 |              301 |            -0.56 |            474.5 |               0.48 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.942 (NB) | [1.5, 2.51] | 4.47e-07 | 5.81e-06 |
| H1 depth_%, shock 0 | -0.0225 (-0.419 vs -0.397) | [-0.037, -0.01] | 0.001 | 0.012 |
| H1 speed_s, shock 0 | -13 (570 vs 583) | [-20.5, -2.5] | 0.008 | 0.072 |
| H2 recovery slope mm0, shock 0 | +0.004 | [-0.103, 0.111] | 0.943 | 1 |
| H2 recovery slope mm1, shock 0 | +0.112 | [-0.0217, 0.246] | 0.101 | 0.705 |
| H3 frequency interaction, shock 0 | IRR 3.485 | [0.888, 13.7] | 0.0735 | 0.588 |
| H3 recovery interaction, shock 0 | +0.108 | [-0.0583, 0.274] | 0.203 | 1 |
| H1 frequency, shock 1 | IRR 1.959 (NB) | [1.82, 2.1] | 2.71e-77 | 3.8e-76 |
| H1 depth_%, shock 1 | -0.0585 (-0.555 vs -0.496) | [-0.082, -0.033] | 0.001 | 0.012 |
| H1 speed_s, shock 1 | -71.5 (474 vs 546) | [-88.5, -55] | 0.001 | 0.012 |
| H2 recovery slope mm0, shock 1 | +0.002 | [-0.0998, 0.103] | 0.975 | 1 |
| H2 recovery slope mm1, shock 1 | +0.016 | [-0.078, 0.11] | 0.738 | 1 |
| H3 frequency interaction, shock 1 | IRR 1.101 | [0.784, 1.55] | 0.58 | 1 |
| H3 recovery interaction, shock 1 | +0.014 | [-0.0997, 0.129] | 0.804 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.15 (-3.74 vs -0.594) | [-3.34, -2.93] | 0.001 |
| 1 | -3.86 (-5 vs -1.14) | [-4.01, -3.68] | 0.001 |


## Variant rest600

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.158 |         0.946 |   0     |         nan |              302 |            -0.39 |            583   |               0.09 |
|         0 |        0   |         1 |    500 |       1.022 |         1.86  |   0     |         nan |              302 |            -0.48 |            543   |               0.5  |
|         0 |        0.5 |         0 |    100 |       0.23  |         0.97  |   0     |         294 |              301 |            -0.4  |            584   |               0.15 |
|         0 |        0.5 |         1 |    100 |       1.06  |         1.8   |   0     |         296 |              301 |            -0.5  |            552   |               0.51 |
|         1 |        0   |         0 |    500 |       0.368 |         1.208 |   0.094 |         nan |              302 |            -0.42 |            568   |               0.16 |
|         1 |        0   |         1 |    500 |       1.546 |         2.778 |   0.45  |         nan |              302 |            -0.63 |            524   |               0.45 |
|         1 |        0.5 |         0 |    100 |       0.31  |         1.12  |   0.08  |         288 |              301 |            -0.41 |            561   |               0.14 |
|         1 |        0.5 |         1 |    100 |       1.4   |         2.5   |   0.31  |         284 |              301 |            -0.69 |            498.5 |               0.51 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 2.329 (NB) | [1.66, 3.26] | 9e-07 | 1.17e-05 |
| H1 depth_%, shock 0 | -0.031 (-0.425 vs -0.394) | [-0.046, -0.018] | 0.001 | 0.012 |
| H1 speed_s, shock 0 | -15 (568 vs 583) | [-23.5, -5.5] | 0.003 | 0.03 |
| H2 recovery slope mm0, shock 0 | +0.110 | [-0.0151, 0.236] | 0.0847 | 0.678 |
| H2 recovery slope mm1, shock 0 | -0.040 | [-0.201, 0.121] | 0.627 | 1 |
| H3 frequency interaction, shock 0 | IRR 0.335 | [0.0748, 1.5] | 0.153 | 0.922 |
| H3 recovery interaction, shock 0 | -0.150 | [-0.345, 0.0451] | 0.132 | 0.922 |
| H1 frequency, shock 1 | IRR 1.513 (NB) | [1.39, 1.65] | 3.23e-21 | 4.53e-20 |
| H1 depth_%, shock 1 | -0.155 (-0.633 vs -0.478) | [-0.21, -0.104] | 0.001 | 0.012 |
| H1 speed_s, shock 1 | -19 (524 vs 543) | [-33, -6] | 0.008 | 0.072 |
| H2 recovery slope mm0, shock 1 | +0.052 | [-0.0501, 0.155] | 0.317 | 1 |
| H2 recovery slope mm1, shock 1 | +0.024 | [-0.103, 0.15] | 0.715 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.762 | [0.471, 1.23] | 0.27 | 1 |
| H3 recovery interaction, shock 1 | -0.029 | [-0.178, 0.121] | 0.706 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -3.39 (-3.92 vs -0.526) | [-3.6, -3.21] | 0.001 |
| 1 | -4.13 (-5.33 vs -1.2) | [-4.36, -3.87] | 0.001 |


## Variant spread0

|   mm_type |   la_share |   shock_r |   days |   flash/day |   crashes/day |   B/day |   hold_LA_s |   hold_neutral_s |   median_depth_% |   median_speed_s |   median_recovered |
|----------:|-----------:|----------:|-------:|------------:|--------------:|--------:|------------:|-----------------:|-----------------:|-----------------:|-------------------:|
|         0 |        0   |         0 |    500 |       0.204 |         1.002 |   0.006 |         nan |              302 |            -0.39 |            582   |               0.11 |
|         0 |        0   |         1 |    500 |       1.068 |         1.958 |   0.008 |         nan |              302 |            -0.48 |            546   |               0.46 |
|         0 |        0.5 |         0 |    100 |       0.26  |         1.16  |   0     |         292 |              301 |            -0.39 |            579   |               0.18 |
|         0 |        0.5 |         1 |    100 |       1.11  |         2.02  |   0     |         295 |              301 |            -0.47 |            532   |               0.46 |
|         1 |        0   |         0 |    500 |       0.242 |         0.986 |   0.036 |         nan |              302 |            -0.4  |            578   |               0.12 |
|         1 |        0   |         1 |    500 |       1.566 |         2.544 |   0.322 |         nan |              302 |            -0.54 |            499.5 |               0.5  |
|         1 |        0.5 |         0 |    100 |       0.28  |         1.02  |   0.05  |         287 |              301 |            -0.41 |            572.5 |               0.18 |
|         1 |        0.5 |         1 |    100 |       1.34  |         2.4   |   0.33  |         284 |              301 |            -0.52 |            501.5 |               0.51 |


| Test | Estimate | 95% CI | p | Holm p |
|---|---|---|---|---|
| H1 frequency, shock 0 | IRR 1.186 (NB) | [0.891, 1.58] | 0.241 | 1 |
| H1 depth_%, shock 0 | -0.009 (-0.403 vs -0.394) | [-0.0185, 0] | 0.062 | 0.558 |
| H1 speed_s, shock 0 | -4 (578 vs 582) | [-11, 2] | 0.284 | 1 |
| H2 recovery slope mm0, shock 0 | +0.109 | [-0.0083, 0.227] | 0.0685 | 0.558 |
| H2 recovery slope mm1, shock 0 | +0.162 | [0.00113, 0.323] | 0.0484 | 0.484 |
| H3 frequency interaction, shock 0 | IRR 0.824 | [0.251, 2.71] | 0.75 | 1 |
| H3 recovery interaction, shock 0 | +0.053 | [-0.12, 0.226] | 0.549 | 1 |
| H1 frequency, shock 1 | IRR 1.466 (NB) | [1.36, 1.58] | 1.42e-25 | 1.98e-24 |
| H1 depth_%, shock 1 | -0.0605 (-0.544 vs -0.483) | [-0.085, -0.0325] | 0.001 | 0.013 |
| H1 speed_s, shock 1 | -46.5 (500 vs 546) | [-58, -27.5] | 0.001 | 0.013 |
| H2 recovery slope mm0, shock 1 | -0.041 | [-0.197, 0.116] | 0.609 | 1 |
| H2 recovery slope mm1, shock 1 | +0.021 | [-0.0731, 0.114] | 0.667 | 1 |
| H3 frequency interaction, shock 1 | IRR 0.678 | [0.497, 0.925] | 0.0142 | 0.156 |
| H3 recovery interaction, shock 1 | +0.061 | [-0.0915, 0.214] | 0.431 | 1 |

Exploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.

| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |
|---|---|---|---|
| 0 | -2.99 (-3.52 vs -0.531) | [-3.34, -2.75] | 0.001 |
| 1 | -3.95 (-5.13 vs -1.18) | [-4.25, -3.75] | 0.001 |

