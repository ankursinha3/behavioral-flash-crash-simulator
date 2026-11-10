# Market-maker withdrawals during crashes (300 days per cell, 0% loss-averse)

Means per crash episode; 20 market makers. by_rate = distinct MMs entering STRESSED on the rate trigger (alone or together with the level trigger) between crash start and low.

|   shock_r |   mm_type | size       |   crashes |   quoting_start |   quoting_start_median |   quoting_low |   by_rate |
|----------:|----------:|:-----------|----------:|----------------:|-----------------------:|--------------:|----------:|
|         0 |         0 | deep (>1%) |         3 |           15.67 |                     15 |         11    |      0    |
|         0 |         0 | shallow    |       299 |           19.41 |                     20 |         18.74 |      0    |
|         0 |         1 | deep (>1%) |        65 |            7.69 |                      3 |          0.85 |      6.12 |
|         0 |         1 | shallow    |       273 |           15.55 |                     20 |         15.5  |      0.02 |
|         1 |         0 | deep (>1%) |        56 |           18.96 |                     19 |         16.88 |      0    |
|         1 |         0 | shallow    |       533 |           19.29 |                     20 |         18.86 |      0    |
|         1 |         1 | deep (>1%) |       273 |           13.43 |                     19 |          3.99 |      9.05 |
|         1 |         1 | shallow    |       545 |           12.01 |                     18 |         12.37 |      0.12 |

Psychological MMs, shock 0: Spearman correlation of crash depth with rate withdrawals -0.59. Deep minus shallow, MMs withdrawing on the rate trigger: 6.10 [4.87, 7.50].
  deep crashes, thin at start (<=4 quoting): 58% of 65; rate withdrawals 1.3, quoting at low 0.2
  deep crashes, full at start (>=15 quoting): 29% of 65; rate withdrawals 15.5, quoting at low 2.3
Psychological MMs, shock 1: Spearman correlation of crash depth with rate withdrawals -0.78. Deep minus shallow, MMs withdrawing on the rate trigger: 8.93 [8.12, 9.80].
  deep crashes, thin at start (<=4 quoting): 26% of 273; rate withdrawals 1.0, quoting at low 0.3
  deep crashes, full at start (>=15 quoting): 63% of 273; rate withdrawals 13.0, quoting at low 5.8

Psychological MMs: days with a rate cluster (5+ distinct MMs withdrawing on the rate trigger within 60 s) and days with a deep crash:
|   shock_r | cluster   |   days |   days_with_deep_crash |
|----------:|:----------|-------:|-----------------------:|
|         0 | False     |    259 |                      0 |
|         0 | True      |     41 |                     41 |
|         1 | False     |    119 |                      7 |
|         1 | True      |    181 |                    181 |

Largest number of distinct MMs withdrawing on the rate trigger within 60 s, per day:
|   shock_r |   mm_type |   mean |   median |   share of days with 5+ |   max |
|----------:|----------:|-------:|---------:|------------------------:|------:|
|         0 |         0 |   0    |        0 |                   0     |     0 |
|         0 |         1 |   2.07 |        0 |                   0.137 |    19 |
|         1 |         0 |   0    |        0 |                   0     |     0 |
|         1 |         1 |   8.67 |       11 |                   0.603 |    19 |
