| config | runs | stage | base median s | ours median s | speedup |
|---|---|---|---|---|---|
| uc_giga_np1 | 5/5 vs 5/5 | tokenize | 11.82 | 11.80 | 1.00× |
| uc_giga_np1 | 5/5 vs 5/5 | filter | 12.85 | 0.19 | 66.60× |
| uc_giga_np1 | 5/5 vs 5/5 | mask | 20.49 | 8.10 | 2.53× |
| uc_giga_np1 | 5/5 vs 5/5 | pack | 1.48 | 1.50 | 0.98× |
| uc_giga_np1 | 5/5 vs 5/5 | **all stages** | 46.64 | 21.67 | 2.15× |
| uc_giga_np1 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 62.04 | 37.02 | 1.68× |
| uc_giga_np8 | 5/5 vs 5/5 | tokenize | 5.19 | 5.18 | 1.00× |
| uc_giga_np8 | 5/5 vs 5/5 | filter | 2.07 | 0.43 | 4.84× |
| uc_giga_np8 | 5/5 vs 5/5 | mask | 5.89 | 4.39 | 1.34× |
| uc_giga_np8 | 5/5 vs 5/5 | pack | 1.36 | 1.37 | 0.99× |
| uc_giga_np8 | 5/5 vs 5/5 | **all stages** | 14.43 | 11.36 | 1.27× |
| uc_giga_np8 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 29.64 | 26.62 | 1.11× |
| uc_hf_np1 | 5/5 vs 5/5 | tokenize | 53.95 | 53.74 | 1.00× |
| uc_hf_np1 | 5/5 vs 5/5 | filter | 13.18 | 0.19 | 68.66× |
| uc_hf_np1 | 5/5 vs 5/5 | mask | 19.75 | 8.02 | 2.46× |
| uc_hf_np1 | 5/5 vs 5/5 | pack | 1.51 | 1.47 | 1.03× |
| uc_hf_np1 | 5/5 vs 5/5 | **all stages** | 88.36 | 63.42 | 1.39× |
| uc_hf_np1 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 102.64 | 77.71 | 1.32× |
| uc_giga_np1_unpacked | 5/5 vs 5/5 | tokenize | 12.06 | 11.87 | 1.02× |
| uc_giga_np1_unpacked | 5/5 vs 5/5 | filter | 12.70 | 0.19 | 65.79× |
| uc_giga_np1_unpacked | 5/5 vs 5/5 | mask | 20.88 | 7.98 | 2.62× |
| uc_giga_np1_unpacked | 5/5 vs 5/5 | **all stages** | 45.63 | 20.03 | 2.28× |
| uc_giga_np1_unpacked | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 60.29 | 34.95 | 1.73× |
| fw_giga_np1 | 5/5 vs 5/5 | tokenize | 4.58 | 4.65 | 0.99× |
| fw_giga_np1 | 5/5 vs 5/5 | filter | 7.52 | 0.11 | 65.94× |
| fw_giga_np1 | 5/5 vs 5/5 | pack | 0.49 | 0.54 | 0.91× |
| fw_giga_np1 | 5/5 vs 5/5 | **all stages** | 12.58 | 5.30 | 2.37× |
| fw_giga_np1 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 25.90 | 18.64 | 1.39× |
| fw_giga_np8 | 5/5 vs 5/5 | tokenize | 4.39 | 4.39 | 1.00× |
| fw_giga_np8 | 5/5 vs 5/5 | filter | 1.41 | 0.40 | 3.53× |
| fw_giga_np8 | 5/5 vs 5/5 | pack | 0.51 | 0.45 | 1.12× |
| fw_giga_np8 | 5/5 vs 5/5 | **all stages** | 6.29 | 5.26 | 1.20× |
| fw_giga_np8 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 19.85 | 18.85 | 1.05× |
| fw_hf_np1 | 5/5 vs 5/5 | tokenize | 29.46 | 29.69 | 0.99× |
| fw_hf_np1 | 5/5 vs 5/5 | filter | 7.50 | 0.11 | 65.75× |
| fw_hf_np1 | 5/5 vs 5/5 | pack | 0.51 | 0.54 | 0.96× |
| fw_hf_np1 | 5/5 vs 5/5 | **all stages** | 37.50 | 30.35 | 1.24× |
| fw_hf_np1 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 50.29 | 43.32 | 1.16× |
| uc_giga_np14 | 5/5 vs 5/5 | tokenize | 5.61 | 5.58 | 1.01× |
| uc_giga_np14 | 5/5 vs 5/5 | filter | 2.15 | 0.57 | 3.74× |
| uc_giga_np14 | 5/5 vs 5/5 | mask | 5.71 | 4.45 | 1.29× |
| uc_giga_np14 | 5/5 vs 5/5 | pack | 1.47 | 1.49 | 0.99× |
| uc_giga_np14 | 5/5 vs 5/5 | **all stages** | 14.93 | 12.07 | 1.24× |
| uc_giga_np14 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 30.16 | 27.37 | 1.10× |
| fw_giga_np14 | 5/5 vs 5/5 | tokenize | 5.28 | 5.24 | 1.01× |
| fw_giga_np14 | 5/5 vs 5/5 | filter | 1.49 | 0.55 | 2.70× |
| fw_giga_np14 | 5/5 vs 5/5 | pack | 0.58 | 0.59 | 0.98× |
| fw_giga_np14 | 5/5 vs 5/5 | **all stages** | 7.36 | 6.38 | 1.15× |
| fw_giga_np14 | 5/5 vs 5/5 | wall (incl. ~10 s startup) | 20.94 | 19.91 | 1.05× |

| config | outputs byte-identical to base | min/max all-stages s (base) | min/max (ours) |
|---|---|---|---|
| uc_giga_np1 | 5/5 | 46.42 / 47.40 | 21.42 / 22.25 |
| uc_giga_np8 | 5/5 | 14.36 / 14.63 | 11.23 / 11.46 |
| uc_hf_np1 | 5/5 | 87.85 / 88.74 | 63.30 / 64.18 |
| uc_giga_np1_unpacked | 5/5 | 45.57 / 45.74 | 19.89 / 20.31 |
| fw_giga_np1 | 5/5 | 12.57 / 12.76 | 5.26 / 5.33 |
| fw_giga_np8 | 5/5 | 6.19 / 6.36 | 5.19 / 5.41 |
| fw_hf_np1 | 5/5 | 37.27 / 37.62 | 30.14 / 30.58 |
| uc_giga_np14 | 5/5 | 14.87 / 15.00 | 12.06 / 12.27 |
| fw_giga_np14 | 5/5 | 7.25 / 7.41 | 6.32 / 6.45 |
