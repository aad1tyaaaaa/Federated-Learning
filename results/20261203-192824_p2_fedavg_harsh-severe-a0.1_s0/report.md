# Run 20261203-192824_p2_fedavg_harsh-severe-a0.1_s0

- label: **calibrated**; scenario: network=harsh, system=severe, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: rounds_done; versions: 12; wall clock: 1446.8 s
- git: 7d28e1ad0e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 122.8 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.224 | 94.63/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.209 | 46.5/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.225 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.227 | 8.79/8.74 |

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 122.9 | 0.4034 | 1.8214 |
| 2 | 245.7 | 0.4280 | 2.0682 |
| 3 | 368.5 | 0.4282 | 1.6307 |
| 4 | 460.5 | 0.4770 | 1.4866 |
| 5 | 583.4 | 0.5004 | 1.2728 |
| 6 | 706.2 | 0.4920 | 1.3281 |
| 7 | 829.1 | 0.4872 | 1.2403 |
| 8 | 952.0 | 0.5174 | 1.2021 |
| 9 | 1074.8 | 0.5412 | 1.0752 |
| 10 | 1197.7 | 0.5364 | 1.0464 |
| 11 | 1320.5 | 0.5488 | 1.1225 |
| 12 | 1443.4 | 0.5540 | 1.0369 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 12 | 6.49 | 0.00 | 3.06 | 5.26 | 16.17 | 105.40 |
| c1 | 11 | 32.01 | 0.00 | 13.43 | 10.41 | 49.54 | 73.79 |
| c2 | 11 | 18.57 | 0.00 | 29.00 | 19.25 | 69.68 | 53.40 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 61 | 72.85 |
| c1 | 2.0 | 4.38 | 269 | 140.84 |
| c2 | 4.0 | 9.47 | 580 | 293.94 |

Round time: {'median': 122.807, 'min': 91.981, 'max': 122.818}; aggregation: {'median': 0.0334, 'total': 0.53}
Predicted healthy round (emu/runlength.py): 40.949 s

## Timeline: planned vs applied

234 events (sha 73e0f8ca1210bff7); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3151, 'max': 0.4207}; late []; failed []; readback mismatches []; skipped (run ended) 113

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.39 | 0.39 | True | good |
| 2 | c2 | link | 0.0 | 0.35 | 0.35 | True | good |
| 3 | c3 | link | 0.0 | 0.41 | 0.41 | True | good |
| 4 | c0 | link | 10.0 | 10.33 | 0.33 | True | bad |
| 5 | c0 | link | 20.0 | 20.30 | 0.30 | True | good |
| 6 | c0 | link | 50.0 | 50.32 | 0.32 | True | bad |
| 7 | c1 | link | 70.0 | 70.31 | 0.31 | True | bad |
| 8 | c3 | link | 70.0 | 70.31 | 0.31 | True | bad |
| 9 | c1 | link | 80.0 | 80.32 | 0.32 | True | good |
| 10 | c2 | link | 80.0 | 80.32 | 0.32 | True | bad |
| 11 | c1 | link | 90.0 | 90.32 | 0.32 | True | bad |
| 12 | c0 | link | 110.0 | 110.30 | 0.30 | True | good |
| 13 | c0 | link | 130.0 | 130.13 | 0.13 | True | bad |
| 14 | c2 | link | 130.0 | 130.13 | 0.13 | True | good |
| 15 | c3 | link | 140.0 | 140.32 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.31 | 0.31 | True | good |
| 17 | c1 | pause | 150.0 | 150.42 | 0.42 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.31 | 0.31 | True | bad |
| 21 | c1 | link | 240.0 | 240.30 | 0.30 | True | good |
| 22 | c0 | link | 250.0 | 250.34 | 0.34 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.33 | 0.33 | True | good |
| 25 | c1 | link | 260.0 | 260.30 | 0.30 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.31 | 0.31 | True |  |
| 27 | c2 | link | 290.0 | 290.33 | 0.33 | True | bad |
| 28 | c1 | link | 300.0 | 300.33 | 0.33 | True | bad |
| 29 | c2 | link | 300.0 | 300.34 | 0.34 | True | good |
| 30 | c1 | link | 310.0 | 310.35 | 0.35 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.33 | 0.33 | True |  |
| 32 | c3 | link | 330.0 | 330.33 | 0.33 | True | bad |
| 33 | c1 | link | 350.0 | 350.31 | 0.31 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.32 | 0.32 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.35 | 0.35 | True | good |
| 38 | c3 | unpause | 450.0 | 450.42 | 0.42 | True |  |
| 39 | c1 | link | 460.0 | 460.32 | 0.32 | True | bad |
| 40 | c2 | link | 460.0 | 460.31 | 0.31 | True | good |
| 41 | c1 | link | 500.0 | 500.31 | 0.31 | True | good |
| 42 | c0 | link | 520.0 | 520.31 | 0.31 | True | bad |
| 43 | c1 | link | 540.0 | 540.31 | 0.31 | True | bad |
| 44 | c2 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 45 | c2 | link | 550.0 | 550.31 | 0.31 | True | good |
| 46 | c1 | link | 560.0 | 560.31 | 0.31 | True | good |
| 47 | c2 | link | 570.0 | 570.31 | 0.31 | True | bad |
| 48 | c1 | link | 580.0 | 580.32 | 0.32 | True | bad |
| 49 | c2 | link | 580.0 | 580.32 | 0.32 | True | good |
| 50 | c3 | link | 590.0 | 590.33 | 0.33 | True | bad |
| 51 | c0 | link | 620.0 | 620.15 | 0.15 | True | good |
| 52 | c1 | link | 620.0 | 620.15 | 0.15 | True | good |
| 53 | c2 | link | 620.0 | 620.14 | 0.14 | True | bad |
| 54 | c0 | link | 630.0 | 630.32 | 0.32 | True | bad |
| 55 | c0 | link | 640.0 | 640.33 | 0.33 | True | good |
| 56 | c1 | link | 640.0 | 640.33 | 0.33 | True | bad |
| 57 | c2 | link | 640.0 | 640.32 | 0.32 | True | good |
| 58 | c1 | link | 660.0 | 660.32 | 0.32 | True | good |
| 59 | c0 | link | 680.0 | 680.32 | 0.32 | True | bad |
| 60 | c3 | link | 680.0 | 680.31 | 0.31 | True | good |
| 61 | c0 | link | 700.0 | 700.31 | 0.31 | True | good |
| 62 | c3 | link | 700.0 | 700.31 | 0.31 | True | bad |
| 63 | c2 | link | 730.0 | 730.32 | 0.32 | True | bad |
| 64 | c0 | link | 740.0 | 740.31 | 0.31 | True | bad |
| 65 | c2 | link | 740.0 | 740.31 | 0.31 | True | good |
| 66 | c0 | link | 760.0 | 760.31 | 0.31 | True | good |
| 67 | c2 | link | 780.0 | 780.33 | 0.33 | True | bad |
| 68 | c3 | link | 780.0 | 780.32 | 0.32 | True | good |
| 69 | c2 | link | 790.0 | 790.31 | 0.31 | True | good |
| 70 | c1 | link | 820.0 | 820.31 | 0.31 | True | bad |
| 71 | c3 | link | 840.0 | 840.32 | 0.32 | True | bad |
| 72 | c2 | link | 850.0 | 850.32 | 0.32 | True | bad |
| 73 | c3 | link | 860.0 | 860.31 | 0.31 | True | good |
| 74 | c3 | link | 870.0 | 870.32 | 0.32 | True | bad |
| 75 | c3 | link | 900.0 | 900.31 | 0.31 | True | good |
| 76 | c3 | link | 910.0 | 910.30 | 0.30 | True | bad |
| 77 | c0 | link | 930.0 | 930.33 | 0.33 | True | bad |
| 78 | c3 | link | 930.0 | 930.32 | 0.32 | True | good |
| 79 | c2 | link | 940.0 | 940.32 | 0.32 | True | good |
| 80 | c1 | link | 980.0 | 980.33 | 0.33 | True | good |
| 81 | c0 | link | 990.0 | 990.32 | 0.32 | True | good |
| 82 | c0 | link | 1040.0 | 1040.33 | 0.33 | True | bad |
| 83 | c1 | link | 1040.0 | 1040.32 | 0.32 | True | bad |
| 84 | c2 | link | 1070.0 | 1070.31 | 0.31 | True | bad |
| 85 | c0 | link | 1080.0 | 1080.31 | 0.31 | True | good |
| 86 | c1 | link | 1090.0 | 1090.32 | 0.32 | True | good |
| 87 | c2 | link | 1100.0 | 1100.32 | 0.32 | True | good |
| 88 | c0 | link | 1120.0 | 1120.32 | 0.32 | True | bad |
| 89 | c0 | link | 1130.0 | 1130.33 | 0.33 | True | good |
| 90 | c0 | link | 1140.0 | 1140.30 | 0.30 | True | bad |
| 91 | c0 | link | 1150.0 | 1150.32 | 0.32 | True | good |
| 92 | c2 | link | 1160.0 | 1160.32 | 0.32 | True | bad |
| 93 | c3 | link | 1170.0 | 1170.31 | 0.31 | True | bad |
| 94 | c0 | link | 1190.0 | 1190.31 | 0.31 | True | bad |
| 95 | c2 | link | 1190.0 | 1190.32 | 0.32 | True | good |
| 96 | c0 | link | 1200.0 | 1200.14 | 0.14 | True | good |
| 97 | c3 | link | 1200.0 | 1200.15 | 0.15 | True | good |
| 98 | c2 | link | 1220.0 | 1220.31 | 0.31 | True | bad |
| 99 | c3 | link | 1220.0 | 1220.30 | 0.30 | True | bad |
| 100 | c2 | link | 1230.0 | 1230.33 | 0.33 | True | good |
| 101 | c3 | link | 1230.0 | 1230.32 | 0.32 | True | good |
| 102 | c1 | link | 1250.0 | 1250.31 | 0.31 | True | bad |
| 103 | c1 | link | 1260.0 | 1260.31 | 0.31 | True | good |
| 104 | c0 | link | 1270.0 | 1270.34 | 0.34 | True | bad |
| 105 | c2 | link | 1270.0 | 1270.32 | 0.32 | True | bad |
| 106 | c0 | link | 1280.0 | 1280.33 | 0.33 | True | good |
| 107 | c2 | link | 1280.0 | 1280.34 | 0.34 | True | good |
| 108 | c1 | link | 1290.0 | 1290.31 | 0.31 | True | bad |
| 109 | c0 | link | 1300.0 | 1300.30 | 0.30 | True | bad |
| 110 | c3 | link | 1310.0 | 1310.31 | 0.31 | True | bad |
| 111 | c3 | link | 1320.0 | 1320.31 | 0.31 | True | good |
| 112 | c2 | link | 1330.0 | 1330.31 | 0.31 | True | bad |
| 113 | c2 | link | 1340.0 | 1340.31 | 0.31 | True | good |
| 114 | c1 | link | 1350.0 | 1350.31 | 0.31 | True | good |
| 115 | c3 | link | 1370.0 | 1370.31 | 0.31 | True | bad |
| 116 | c1 | link | 1390.0 | 1390.31 | 0.31 | True | bad |
| 117 | c0 | link | 1410.0 | 1410.30 | 0.30 | True | good |
| 118 | c1 | link | 1420.0 | 1420.30 | 0.30 | True | good |
| 119 | c3 | link | 1430.0 | 1430.31 | 0.31 | True | good |
| 120 | c3 | link | 1440.0 | 1440.31 | 0.31 | True | bad |
| 121 | c3 | link | 1450.0 |  |  |  | run ended |
| 122 | c2 | link | 1510.0 |  |  |  | run ended |
| 123 | c3 | link | 1520.0 |  |  |  | run ended |
| 124 | c0 | link | 1540.0 |  |  |  | run ended |
| 125 | c1 | link | 1540.0 |  |  |  | run ended |
| 126 | c1 | link | 1550.0 |  |  |  | run ended |
| 127 | c3 | link | 1580.0 |  |  |  | run ended |
| 128 | c0 | link | 1590.0 |  |  |  | run ended |
| 129 | c1 | link | 1590.0 |  |  |  | run ended |
| 130 | c2 | link | 1590.0 |  |  |  | run ended |
| 131 | c1 | link | 1600.0 |  |  |  | run ended |
| 132 | c3 | link | 1610.0 |  |  |  | run ended |
| 133 | c0 | link | 1620.0 |  |  |  | run ended |
| 134 | c3 | link | 1620.0 |  |  |  | run ended |
| 135 | c3 | link | 1640.0 |  |  |  | run ended |
| 136 | c2 | link | 1650.0 |  |  |  | run ended |
| 137 | c2 | link | 1660.0 |  |  |  | run ended |
| 138 | c0 | link | 1680.0 |  |  |  | run ended |
| 139 | c0 | link | 1720.0 |  |  |  | run ended |
| 140 | c0 | link | 1730.0 |  |  |  | run ended |
| 141 | c3 | link | 1740.0 |  |  |  | run ended |
| 142 | c1 | link | 1750.0 |  |  |  | run ended |
| 143 | c1 | link | 1770.0 |  |  |  | run ended |
| 144 | c0 | link | 1780.0 |  |  |  | run ended |
| 145 | c3 | link | 1780.0 |  |  |  | run ended |
| 146 | c1 | link | 1790.0 |  |  |  | run ended |
| 147 | c2 | link | 1790.0 |  |  |  | run ended |
| 148 | c2 | link | 1800.0 |  |  |  | run ended |
| 149 | c2 | link | 1810.0 |  |  |  | run ended |
| 150 | c0 | link | 1840.0 |  |  |  | run ended |
| 151 | c1 | link | 1840.0 |  |  |  | run ended |
| 152 | c2 | link | 1860.0 |  |  |  | run ended |
| 153 | c0 | link | 1870.0 |  |  |  | run ended |
| 154 | c1 | link | 1890.0 |  |  |  | run ended |
| 155 | c1 | link | 1900.0 |  |  |  | run ended |
| 156 | c2 | link | 1920.0 |  |  |  | run ended |
| 157 | c0 | link | 1940.0 |  |  |  | run ended |
| 158 | c3 | link | 1960.0 |  |  |  | run ended |
| 159 | c0 | link | 1970.0 |  |  |  | run ended |
| 160 | c2 | link | 1970.0 |  |  |  | run ended |
| 161 | c0 | link | 1980.0 |  |  |  | run ended |
| 162 | c3 | link | 1990.0 |  |  |  | run ended |
| 163 | c0 | link | 2000.0 |  |  |  | run ended |
| 164 | c3 | link | 2000.0 |  |  |  | run ended |
| 165 | c0 | link | 2010.0 |  |  |  | run ended |
| 166 | c2 | link | 2090.0 |  |  |  | run ended |
| 167 | c1 | link | 2100.0 |  |  |  | run ended |
| 168 | c2 | link | 2100.0 |  |  |  | run ended |
| 169 | c1 | link | 2110.0 |  |  |  | run ended |
| 170 | c3 | link | 2150.0 |  |  |  | run ended |
| 171 | c0 | link | 2160.0 |  |  |  | run ended |
| 172 | c2 | link | 2170.0 |  |  |  | run ended |
| 173 | c1 | link | 2180.0 |  |  |  | run ended |
| 174 | c3 | link | 2180.0 |  |  |  | run ended |
| 175 | c2 | link | 2200.0 |  |  |  | run ended |
| 176 | c3 | link | 2210.0 |  |  |  | run ended |
| 177 | c1 | link | 2220.0 |  |  |  | run ended |
| 178 | c1 | link | 2260.0 |  |  |  | run ended |
| 179 | c3 | link | 2280.0 |  |  |  | run ended |
| 180 | c0 | link | 2290.0 |  |  |  | run ended |
| 181 | c3 | link | 2290.0 |  |  |  | run ended |
| 182 | c1 | link | 2300.0 |  |  |  | run ended |
| 183 | c0 | link | 2330.0 |  |  |  | run ended |
| 184 | c0 | link | 2360.0 |  |  |  | run ended |
| 185 | c2 | link | 2420.0 |  |  |  | run ended |
| 186 | c3 | link | 2420.0 |  |  |  | run ended |
| 187 | c0 | link | 2430.0 |  |  |  | run ended |
| 188 | c2 | link | 2430.0 |  |  |  | run ended |
| 189 | c0 | link | 2450.0 |  |  |  | run ended |
| 190 | c2 | link | 2460.0 |  |  |  | run ended |
| 191 | c0 | link | 2470.0 |  |  |  | run ended |
| 192 | c3 | link | 2470.0 |  |  |  | run ended |
| 193 | c2 | link | 2480.0 |  |  |  | run ended |
| 194 | c1 | link | 2500.0 |  |  |  | run ended |
| 195 | c2 | link | 2510.0 |  |  |  | run ended |
| 196 | c3 | link | 2520.0 |  |  |  | run ended |
| 197 | c0 | link | 2530.0 |  |  |  | run ended |
| 198 | c2 | link | 2540.0 |  |  |  | run ended |
| 199 | c3 | link | 2540.0 |  |  |  | run ended |
| 200 | c0 | link | 2560.0 |  |  |  | run ended |
| 201 | c1 | link | 2560.0 |  |  |  | run ended |
| 202 | c3 | link | 2560.0 |  |  |  | run ended |
| 203 | c2 | link | 2570.0 |  |  |  | run ended |
| 204 | c2 | link | 2580.0 |  |  |  | run ended |
| 205 | c1 | link | 2620.0 |  |  |  | run ended |
| 206 | c2 | link | 2620.0 |  |  |  | run ended |
| 207 | c1 | link | 2650.0 |  |  |  | run ended |
| 208 | c3 | link | 2650.0 |  |  |  | run ended |
| 209 | c2 | link | 2670.0 |  |  |  | run ended |
| 210 | c3 | link | 2700.0 |  |  |  | run ended |
| 211 | c1 | link | 2740.0 |  |  |  | run ended |
| 212 | c3 | link | 2750.0 |  |  |  | run ended |
| 213 | c0 | link | 2760.0 |  |  |  | run ended |
| 214 | c1 | link | 2760.0 |  |  |  | run ended |
| 215 | c3 | link | 2770.0 |  |  |  | run ended |
| 216 | c0 | link | 2780.0 |  |  |  | run ended |
| 217 | c0 | link | 2790.0 |  |  |  | run ended |
| 218 | c3 | link | 2800.0 |  |  |  | run ended |
| 219 | c0 | link | 2810.0 |  |  |  | run ended |
| 220 | c0 | link | 2830.0 |  |  |  | run ended |
| 221 | c1 | link | 2850.0 |  |  |  | run ended |
| 222 | c0 | link | 2860.0 |  |  |  | run ended |
| 223 | c2 | link | 2860.0 |  |  |  | run ended |
| 224 | c3 | link | 2860.0 |  |  |  | run ended |
| 225 | c2 | link | 2870.0 |  |  |  | run ended |
| 226 | c1 | link | 2880.0 |  |  |  | run ended |
| 227 | c3 | link | 2890.0 |  |  |  | run ended |
| 228 | c0 | link | 2910.0 |  |  |  | run ended |
| 229 | c3 | link | 2910.0 |  |  |  | run ended |
| 230 | c2 | link | 2920.0 |  |  |  | run ended |
| 231 | c1 | link | 2950.0 |  |  |  | run ended |
| 232 | c1 | link | 2980.0 |  |  |  | run ended |
| 233 | c3 | link | 2980.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 48, 'accepted': 34, 'expired': 11, 'commits': 12, 'leaves': 7, 'cancelled': 3, 'rejected_late': 11, 'rejoins': 3}
- traffic: sent 319.5 MB, received 299.5 MB
- peak memory (MB): clients {'c0': 312.4, 'c1': 299.2, 'c2': 343.4, 'c3': 317.4}, server 506.2

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
