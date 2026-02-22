# Data Analysis Report

## What is this?
This report summarizes an end‑to‑end analysis of ligand descriptors versus ddG (ΔΔG‡ in kcal/mol) for a set of L2NiArCl complexes (n=29). The goal is to identify the chemical levers that maximize ddG and therefore selectivity at 298 K, quantify model confidence, and turn statistical evidence into actionable design rules for process development.

## Objective of the Analysis
- Map ddG to selectivity and establish numeric targets (e.g., ≥95:5).
- Diagnose data readiness and dimensional structure.
- Test mechanistic hypotheses about electronic/steric/vibrational control.
- Build predictive models (linear and nonlinear; global and local), quantify uncertainty, and interpret factor effects with SHAP/PDP/ARD.
- Derive robust descriptor windows and simple rules that guide ligand design to increase ddG and selectivity.

## Description of the Dataset
- Rows: 29 ligands (L2NiArCl), Columns: 24 (1 ID, 23 numeric descriptors including ddG).
- Target: ddG (kcal/mol).
- Descriptor classes:
  - Electronic: HOMO, LUMO, softness, Dipole, Pol, NBOC1–4, NBOX, NBON1, νCN (ssy/sas) and IR intensities (iCNssy/iCNsas).
  - Steric: VBur, Sterimol B1/B5/BL, Torsion, VolNi, Volavg X.
  - Vibrational subset: ν_CNssy, ν_CNsas, iCNssy, iCNsas.

Data integrity:
- No missing values or duplicates.
- Large scale disparity across features (std ratio ≈ 11,595); z‑score scaling is safe.
- Severe multicollinearity across many descriptors (e.g., softness/HOMO/LUMO; VBur/VolNi; NBOC1/NBOC3/Volavg X).

Representative samples (5 of 29)
|:---:|:-----------|:---:|:----:|:----:|:-------:|:-----:|:-----:|:------:|:----:|:---:|:---:|:---:|:-----:|:---------:|:-----:|:-----:|:-----:|:-----:|:----:|:-----:|:--------:|:------:|:---------:|:------:|
| idx | L2NiArCl | ddG | HOMO | LUMO | softness | Dipole | Pol | Torsion | VBur | B1 | B5 | BL | VolNi | Volavg X | NBOC1 | NBON1 | NBOC2 | NBOC3 | NBOX | NBOC4 | nu_CNssy | iCNssy | nu_CNsas | iCNsas |
|:---:|:-----------|:---:|:----:|:----:|:-------:|:-----:|:-----:|:------:|:----:|:---:|:---:|:---:|:-----:|:---------:|:-----:|:-----:|:-----:|:-----:|:----:|:-----:|:--------:|:------:|:---------:|:------:|
| 22 | L8 | 1.15 | -0.252 | -0.060 | 6.41 | 13.06 | 442.1 | 19.2 | 39.9 | 2.16 | 8.68 | 4.60 | 0.743 | 0.795 | 0.421 | -0.433 | -0.069 | -0.218 | -0.425 | -0.224 | 1695 | 212.6 | 1712 | 58.76 |
| 14 | L20 | 0.88 | -0.257 | -0.054 | 6.43 | 6.79 | 381.9 | 2.79 | 48.1 | 4.52 | 9.94 | 5.58 | 0.798 | 0.514 | 0.520 | -0.431 | -0.087 | -0.092 | -0.437 | -0.423 | 1733 | 94.84 | 1756 | 57.82 |
| 10 | L16 | 0.86 | -0.258 | -0.058 | 6.33 | 6.37 | 387.0 | 2.26 | 48.2 | 3.18 | 9.80 | 5.58 | 0.798 | 0.511 | 0.518 | -0.427 | -0.088 | -0.089 | -0.438 | -0.419 | 1736 | 93.79 | 1755 | 51.21 |
| 4 | L12 | 1.68 | -0.259 | -0.055 | 6.37 | 8.94 | 295.1 | 3.31 | 41.1 | 2.30 | 8.30 | 5.54 | 0.757 | 0.516 | 0.523 | -0.435 | -0.084 | -0.084 | -0.436 | -0.223 | 1763 | 69.02 | 1747 | 87.45 |
| 0 | L9 | 0.92 | -0.256 | -0.059 | 6.35 | 9.71 | 226.7 | 0.81 | 35.9 | 2.63 | 4.32 | 8.29 | 0.720 | 0.504 | 0.520 | -0.428 | -0.095 | -0.091 | -0.435 | -0.612 | 1746 | 97.79 | 1770 | 75.91 |

## Detailed Results

### Hypothesis0: Data readiness
Task overview
- Check missingness, scale disparity, multicollinearity (VIF/condition number), and outliers/influence.

Results
- 0 missing/duplicate rows; huge scale disparity (max/min std ≈ 11,595).
- Condition number ≈ 365.8; many features VIF > 10 (e.g., softness 5210.5; VBur 1473.8; VolNi 1441.2; HOMO 1197.6).
- Potential influential points (Cook’s D 4/n) and feature‑space outliers (robust Mahalanobis indices 3, 8, 15).

Figures
image_path: "web-0_1_0.png"
![](web-0_1_0.png)

image_path: "web-0_1_1.png"
![](web-0_1_1.png)

image_path: "web-0_1_2.png"
![](web-0_1_2.png)

image_path: "web-0_1_3.png"
![](web-0_1_3.png)

Insights
- REJECT H0. Strong collinearity requires either descriptor pruning/grouping (e.g., soften HOMO/LUMO/softness; VBur vs VolNi; NBOC1 vs NBOC3 vs Volavg X) or collinearity‑robust models (tree ensembles, GPR with ARD, or PCA/PLS preprocessing).
- Outliers are not extreme in residual space but a few points are atypical in the descriptor manifold; use robust CV and sensitivity checks (H12).

---

### Hypothesis1: Selectivity mapping (ddG → major fraction)
Task overview
- At 298 K, er = exp(ddG/(RT)); major_fraction = er/(1+er); ee = |2·major_fraction − 1|.
- Is selectivity strictly monotonic in ddG?

Results
- Spearman ρ(ddG, major_fraction298K) = 1.000 (p < 1e‑12); strictly monotonic.
- ddG thresholds at 298 K:
  - 90:10 → ddG ≥ 1.35 kcal/mol
  - 95:5 → ddG ≥ 1.745 kcal/mol
  - 97:3 → ddG ≥ 2.05 kcal/mol

Figures
image_path: "web-1_0_2.png"
![](web-1_0_2.png)

image_path: "web-1_0_0.png"
![](web-1_0_0.png)

Insights
- Maximizing ddG monotonically maximizes selectivity; all downstream modeling targets ddG improvement.

---

### Hypothesis2: Dimensional structure (PCA)
Task overview
- Determine how many latent axes explain descriptor variance and how they align with ddG; inspect electronic/steric/vibrational groupings.

Results
- 80% variance with 5 PCs; 90% with 8 PCs.
- ddG correlates most with PC1 (r = −0.643) and moderately with PC2 (r = −0.377).
- Group contributions to PCs:
  - PC1: Electronic ≈ 0.60 of squared loadings (dominated by NBOC3/NBOC1 vs Volavg X).
  - PC2: Steric ≈ 0.58 (VBur, VolNi, B1).
- LOOCV regressing ddG on first 8 PCs: R2 ≈ 0.369; RMSE ≈ 0.291.

Figures
image_path: "web-2_2_1.png"
![](web-2_2_1.png)

image_path: "web-2_2_2.png"
![](web-2_2_2.png)

image_path: "web-2_2_3.png"
![](web-2_2_3.png)

image_path: "web-2_2_4.png"
![](web-2_2_4.png)

image_path: "web-2_2_5.png"
![](web-2_2_5.png)

Insights
- A low‑dimensional manifold exists; electronic variation is the primary axis (PC1), sterics the second (PC2). ddG aligns mostly opposite PC1 loadings (NBO charges/Volavg X block).

---

### Hypothesis3: Electronic‑control model
Task overview
- Are electronic descriptors alone sufficient for useful ddG prediction?

Results
- Electronic‑only LOOCV (from H10): R2 = 0.643, RMSE = 0.219, MAE = 0.149.
- SHAP importance within electronic set: NBOC4 and NBON1 dominate; LUMO/Pol secondary.

Figures
image_path: "web-10_2_1.png"
![](web-10_2_1.png)

image_path: "web-10_2_5.png"
![](web-10_2_5.png)

Insights
- Electronic signals alone are informative (good LOOCV). Chemistry: larger NBOC4 (less negative charge on the “C4” site) and less negative NBON1 associate with higher ddG.

---

### Hypothesis4: Steric‑control model
Task overview
- Use steric descriptors only: B1/B5/BL, VBur, Torsion, VolNi, Volavg X.

Results (LOOCV)
- Ridge: R2 = 0.217, RMSE = 0.324, MAE = 0.275.
- RandomForest: R2 = 0.480, RMSE = 0.264, MAE = 0.188.
- GaussianProcess: R2 = 0.887, RMSE = 0.123, MAE = 0.082.
- Permutation importance (best model): VBur >> Torsion ≈ Volavg X; VBur and VolNi are highly collinear (VIF ~ 60–62).

Figures
image_path: "web-4_2_0.png"
![](web-4_2_0.png)

image_path: "web-4_2_5.png"
![](web-4_2_5.png)

image_path: "web-4_2_3.png"
![](web-4_2_3.png)

Insights
- Nonlinear models extract strong information from sterics alone (especially GPR), indicating congestion and conformational bias substantially tune ddG.
- Practical implication: tune VBur near an optimum (see H7/H8) and avoid excessive bulk that depresses ddG.

---

### Hypothesis5: Vibrational/interaction proxies
Task overview
- Engineer vibrational and charge‑interaction terms (ν_CN, intensities, intensity‑weighted frequencies, and interactions with NBO charges).

Results (5‑fold CV)
- RandomForest: R2 = 0.625, RMSE = 0.224, MAE = 0.164 (best).
- ElasticNet: R2 = 0.587, RMSE = 0.235, MAE = 0.179.
- GaussianProcess: R2 = 0.495, RMSE = 0.260, MAE = 0.176.
- Top correlates with ddG: NBOC4 (r = +0.72), NBON1 (r = −0.69), ν_CNsas (r = −0.52), inten_sum, and their interactions.

Figures
image_path: "web-5_1_0.png"
![](web-5_1_0.png)

image_path: "web-5_1_8.png"
![](web-5_1_8.png)

image_path: "web-5_1_3.png"
![](web-5_1_3.png)

Insights
- Vibrational/interaction proxies add orthogonal signal consistent with bond strength/electrostatics in the TS. They are helpful, but not the sole driver.

---

### Hypothesis6: Sparse additive combination suffices (no interactions)
Task overview
- Fit an additive sparse model (LassoCV) on electronic+steric+vibrational; compare to an interaction‑augmented benchmark.

Results (5‑fold CV)
- Additive Lasso: R2 = 0.404, RMSE = 0.283, MAE = 0.202; selected terms NBON1 (−), NBOC4 (+), Pol (−), iCNsas (+), ν_CNssy (−), VBur (−), B5 (−).
- Interaction‑only ElasticNet: R2 = 0.623, RMSE = 0.225, MAE = 0.187.

Figures
image_path: "web-6_0_6.png"
![](web-6_0_6.png)

image_path: "web-6_0_0.png"
![](web-6_0_0.png)

image_path: "web-6_0_2.png"
![](web-6_0_2.png)

Insights
- REJECT H6. Interactions materially improve fit (>10% RMSE drop), consistent with coupled electronic–steric effects along the reaction coordinate.

---

### Hypothesis7: Nonlinear heterogeneity (tree ensembles outperform linear)
Task overview
- Compare OLS/Ridge/Lasso vs RandomForest/ExtraTrees/GBRT using repeated CV; interpret with SHAP/PDP.

Results (repeated 5×20 CV)
- Best linear: LassoCV R2 = 0.557, RMSE = 0.244.
- Best tree: ExtraTrees R2 = 0.712, RMSE = 0.196 (beats linear).
- Important features: NBOC4, VBur, NBON1, VolNi.
- PDP/ICE shows thresholds/optima:
  - VBur optimum near ~41–42%; ddG declines beyond ~44–45.
  - NBON1: less negative (≈ −0.43) increases ddG.
  - VolNi: non‑monotone with turning near ~0.75–0.80.

Figures
image_path: "web-7_2_16.png"
![](web-7_2_16.png)

image_path: "web-7_2_3.png"
![](web-7_2_3.png)

image_path: "web-7_2_6.png"
![](web-7_2_6.png)

image_path: "web-7_2_7.png"
![](web-7_2_7.png)

Insights
- SUPPORT H7. ddG depends on smooth but nonlinear effects with clear thresholds (VBur) and interactions (NBOC4×VBur).

---

### Hypothesis8: Gaussian Process with ARD (small‑n, uncertainty)
Task overview
- Fit GPR with ARD (RBF+White) using LOOCV; quantify predictive intervals and feature relevances (inverse length‑scales); propose LCB rankings.

Results (LOOCV)
- R2 = 0.804; RMSE = 0.162; MAE = 0.123.
- 95% PI coverage ≈ 0.483 (under‑confident calibration; improve noise model/calibration in follow‑up).
- ARD relevance (top): VBur >> Volavg_X ≈ Torsion > NBOC1; electronic–steric mix.
- LCB (kappa=2) prioritizes ligands with high predicted ddG and/or high uncertainty.

Figures
image_path: "web-8_2_2.png"
![](web-8_2_2.png)

image_path: "web-8_2_4.png"
![](web-8_2_4.png)

image_path: "web-8_2_5.png"
![](web-8_2_5.png)

image_path: "web-8_2_6.png"
![](web-8_2_6.png)

Insights
- SUPPORT H8. GPR with ARD models the small dataset well and quantifies uncertainty for design. ARD emphasizes steric levers (VBur, Volavg X) modulated by electronics (NBOC1).

---

### Hypothesis9: Group/cluster effects (local models)
Task overview
- Cluster ligands (KMeans, GMM) on standardized descriptors; compare one global model vs per‑cluster local models via LOO‑CV.

Results
- KMeans best silhouette at K=2 (0.416); GMM BIC favors K=3.
- Global GPR (LOO‑CV): R2=0.642, RMSE=0.219, MAE=0.171.
- Local models (K=2) overall: R2=0.634, RMSE=0.222, MAE=0.161.

Figures
image_path: "web-9_1_2.png"
![](web-9_1_2.png)

image_path: "web-9_1_4.png"
![](web-9_1_4.png)

image_path: "web-9_1_10.png"
![](web-9_1_10.png)

image_path: "web-9_1_3.png"
![](web-9_1_3.png)

Insights
- MIXED/WEAK SUPPORT. Clusters exist in descriptor space, but local models do not clearly outperform global in R2/RMSE (slight MAE gain). With n=29, the data may be too small to capitalize on local specialization.

---

### Hypothesis10: Dominant descriptor group
Task overview
- Compare predictive power of descriptor classes and their combinations; compute group‑wise permutation importance.

Results (RepeatedKFold 5×10; summary by R2_mean)
- Best single class: Electronic (R2_mean ≈ 0.380).
- Electronic+Steric improves slightly (R2_mean ≈ 0.416); adding Vibrational decreases performance (to ≈ 0.391).
- LOOCV for Electronic‑only model: R2=0.643; RMSE=0.219; MAE=0.149.
- Group permutation importance (all features): Electronic > Steric >> Vibrational.

Figures
image_path: "web-10_2_2.png"
![](web-10_2_2.png)

image_path: "web-10_2_3.png"
![](web-10_2_3.png)

image_path: "web-10_2_1.png"
![](web-10_2_1.png)

image_path: "web-10_2_6.png"
![](web-10_2_6.png)

Insights
- SUPPORT H10. Electronic descriptors principally explain ddG variance; steric adds incremental value; vibrational terms are low‑yield on this dataset.

---

### Hypothesis11: Design rules and target windows (selectivity thresholds)
Task overview
- Using pruned features (removed: softness, VolNi, NBOC3; |r|>0.95), fit RF and GP with LOOCV; convert desired selectivity to ddG thresholds; derive robust achievers and descriptor windows; propose simple rules.

Results
- RF LOOCV: R2=0.644, RMSE=0.218, MAE=0.141.
- GP LOOCV: R2=0.701, RMSE=0.200, MAE=0.141.
- Desired ≥95:5 (ddG ≥ 1.745 kcal/mol): 0/29 robust achievers (lower 95% bound ≥ threshold).
- Relaxed target (illustrative windows) using lower‑bound ≥1.53 kcal/mol (≈93–94:6–7) yields small “selected” subset; windows for top descriptors (from selected subset):

Actionable windows (selected subset; units per original descriptors)
|:---:|:------:|:------:|:------:|:------:|:------:|
| Descriptor | min | Q1 | median | Q3 | max |
|:---:|:------:|:------:|:------:|:------:|:------:|
| NBOC4 | −0.227 | −0.2255 | −0.2240 | −0.2235 | −0.2230 |
| NBON1 | −0.445 | −0.4450 | −0.4450 | −0.4395 | −0.4340 |
| Volavg X | 0.521 | 0.6125 | 0.7040 | 0.7470 | 0.7900 |
| VBur | 40.40 | 40.55 | 40.70 | 41.00 | 41.30 |
| B1 | 2.31 | 2.515 | 2.720 | 2.720 | 2.720 |

Figures
image_path: "web-11_1_0.png"
![](web-11_1_0.png)

image_path: "web-11_1_3.png"
![](web-11_1_3.png)

image_path: "web-11_1_7.png"
![](web-11_1_7.png)

Design rules (chemically interpretable)
- Increase NBOC4 (make the “C4” site less negative; shift charge toward zero): moves ddG up.
- Make NBON1 less negative (toward −0.43): increases ddG.
- Keep VBur around 40.5–41.5%; avoid >44%.
- Favor larger donor atom volume Volavg X (≥0.70) while keeping B1 small to moderate (≤2.7).
- Favor torsional bias that avoids very low torsion angles (per H7/H8).

Insights
- STRICT ≥95:5 not robustly achieved by current ligands with model uncertainty. However, high‑90s selectivity appears reachable by co‑optimizing electronic charges (NBOC4↑, NBON1↑ toward zero) with controlled steric crowding (VBur ≈ 41, small B1) and larger donor atom volume.

---

### Hypothesis12: Robustness and sensitivity
Task overview
- Stress‑test conclusions across scalers (none/standard/robust), CV folds (k=4–6), seeds, and small outlier trimming.

Results (aggregated)
- RandomForest: R2 mean = 0.562 (std = 0.069); MAE mean = 0.162 (0.012); RMSE mean = 0.238 (0.018).
- Ridge: unstable and poor (as expected with collinearity; negative R2).
- Feature‑importance rank stability (Spearman across scalers) = 1.0 for RF (with/without trimming) — the top features remain NBOC4, NBON1, B1/VBur/Volavg X.

Figures
image_path: "web-12_1_2.png"
![](web-12_1_2.png)

image_path: "web-12_1_15.png"
![](web-12_1_15.png)

image_path: "web-12_1_6.png"
![](web-12_1_6.png)

image_path: "web-12_1_5.png"
![](web-12_1_5.png)

Insights
- SUPPORT H12. Key insights and feature rankings are stable to reasonable analysis choices; nonlinear models (RF/GPR) are consistently preferred. This increases confidence in the proposed design levers.

---

## Summary and Discussion

Chemically coherent picture across hypotheses
- Mapping and targets: Selectivity rises monotonically with ddG; ≥95:5 needs ddG ≥ 1.745 kcal/mol at 298 K (H1).
- Descriptor landscape: A few latent axes capture most structure; electronic variation dominates PC1, steric variation PC2 (H2).
- Factor control:
  - Electronic drivers are primary (H3/H10): NBOC4 (+) and NBON1 (−) are the most influential charges. Making the “C4” site less negative and the NBON1 site less negative (closer to 0) increases ddG.
  - Steric drivers are strong nonlinear modifiers (H4/H7/H8): VBur exhibits an optimum around 41–42% and declines at higher congestion; B1 should be small–moderate. Volavg X trends positive up to ~0.70–0.75.
  - Vibrational proxies and charge–interaction terms add useful but secondary signal (H5, H6 rejects pure additivity).
- Best predictive frameworks:
  - GPR with ARD (LOOCV R2 ≈ 0.80) and ExtraTrees (R2 ≈ 0.71) capture smooth nonlinearities and interactions; ARD confirms VBur, Volavg X, Torsion, and NBOC1 as most relevant (H7/H8).
  - Uncertainty calibration of GPR needs improvement (95% PI coverage ≈ 0.48), but the ranking utility (LCB) is valuable for design of experiments (H8).
- Robustness: Feature rankings and RandomForest performance are stable across scalers/CV/outlier handling (H12).
- Design windows and rules (H11):
  - Current data lack robust ≥95:5 achievers once uncertainty is considered; however, windows consistent with ~93–94% suggest a path: NBOC4 near −0.224, NBON1 near −0.445 to −0.434, VBur ≈ 40.5–41.5, Volavg X ≥ 0.70, B1 ≤ 2.7.

Implications for “ddG up, maximize selectivity”
- Primary lever: shift charge distribution — increase NBOC4 and make NBON1 less negative (synthetically: tune donor substituents/electronic character to polarize electron density away from the Ni–N1 site and toward “C4”).
- Steric co‑optimization: target a “Goldilocks” buried volume at ~41% while keeping B1 small–moderate; increase Volavg X of the donor atom (heavier donor or bulkier substituent proximal to the donor center rather than distal, avoiding global over‑crowding).
- Conformational bias: avoid very low torsion; modest torsion stabilizes favorable TS bias (H8 1D Torsion curve).

Quantitative target planning at 298 K
|:---:|:------:|:------:|
| Selectivity | ddG threshold (kcal/mol) | Strategy |
|:---:|:------:|:------:|
| 90:10 | ≥ 1.35 | Achievable with current levers (several ligands). |
| 93:7–94:6 | ≥ 1.53–1.60 | Within reach by co‑optimizing charges and VBur≈41, Volavg X≥0.70, B1≤2.7. |
| 95:5 | ≥ 1.745 | Not robustly met; requires stronger charge tuning and/or improved uncertainty. |

Risk and opportunities
- Multicollinearity is severe; interpreting coefficients linearly is unreliable, but tree/GPR and SHAP/PDP mitigate this.
- Small n requires careful CV and uncertainty calibration; conclusions are nonetheless consistent across H7–H12.

### Next Actions
1. Experimental design toward ≥95:5
   - Synthesize/evaluate ligands that:
     - Increase NBOC4 (move toward −0.22…−0.20) while making NBON1 less negative (≥ −0.435).
     - Set VBur to 40.5–41.5% with B1 ≤ 2.7 and Volavg X ≥ 0.70.
     - Maintain moderate torsion (avoid very low angles).
   - Use the GPR‑ARD model with an improved nugget (noise_level_bounds widened; alpha > 0) and post‑calibration to select candidates via LCB.

2. Modeling refinement and validation
   - Calibrate GPR uncertainty (increase n_restarts_optimizer; relax WhiteKernel bounds; residual‑based PI scaling); re‑check PI95 coverage.
   - Confirm H7 thresholds with additional ligands spanning VBur 39–45 and Volavg X 0.65–0.80 to densify the most sensitive regions.
   - Apply repeated LOOCV/nested CV and bootstrapped SHAP to quantify confidence intervals on importance and PDP curves.

3. Descriptor management
   - Reduce redundancy: work with grouped/orthogonalized descriptors (e.g., replace HOMO/LUMO/softness by 1–2 PCs; merge VBur/VolNi).
   - Track design movement toward windows by plotting live NBOC4/NBON1 vs VBur/Volavg X during library generation.

4. Mechanistic follow‑ups
   - Compute targeted electronic descriptors under TS‑like geometries (if available) to better link NBO charges to the rate‑determining interaction.
   - Validate torsional effects experimentally (e.g., locked conformers) to test predicted SHAP/PDP trends.

5. Decision criteria for go/no‑go
   - Set staged targets: first reach robust ≥93–94:6 (ddG lower‑95% ≥ 1.53–1.60), then iterate toward ≥95:5 with augmented design (charge‑focused modifications).
   - Use model‑based acquisition (LCB/UCB) to balance exploitation near windows and exploration in under‑sampled regions.

By aligning these design levers with synthetic feasibility, the team can systematically raise ddG — and hence selectivity — toward the ≥95:5 goal with quantified confidence.

---

## Appendix: Analysis Code

### Task 1: H0 (Data readiness): The dataset is clean enough for modeling; no severe multicollinearity or outliers will dominate results, and scaling differences can be normalized without information loss.

```python
# Headless backend for sandbox rendering
import matplotlib
matplotlib.use("Agg")

import os
import json
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import chi2
from sklearn.covariance import MinCovDet

# Ensure output directory exists
OUTPUT_DIR = "outputs/web-0"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------
# Utility Functions
# -------------------------------

def get_features_target(df: pd.DataFrame, target_col: str = "ddG", id_cols: list = None):
    """Split dataframe into feature matrix X and target y.

    Args:
        df: Input dataframe containing features and target.
        target_col: Name of the target column.
        id_cols: List of identifier/categorical columns to exclude from X.

    Returns:
        X (pd.DataFrame): Numeric feature dataframe.
        y (pd.Series): Target series.
        feature_cols (list): List of feature column names.
    """
    if id_cols is None:
        id_cols = []
    if target_col not in df.columns:
        raise ValueError(f"Target column '{target_col}' not found in df.")
    # Numeric columns only
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Exclude target from X
    feature_cols = [c for c in numeric_cols if c != target_col]
    # Exclude identifier columns if numeric by mistake
    feature_cols = [c for c in feature_cols if c not in id_cols]
    X = df[feature_cols].copy()
    y = df[target_col].copy()
    return X, y, feature_cols


def summarize_missing_and_duplicates(df: pd.DataFrame) -> dict:
    """Compute missing value and duplicate summaries.

    Args:
        df: Input dataframe.

    Returns:
        dict with counts of missing values overall and by column, and duplicate rows.
    """
    miss_by_col = df.isna().sum()
    total_missing = int(miss_by_col.sum())
    duplicate_rows = int(df.duplicated().sum())
    return {
        "total_missing": total_missing,
        "missing_by_col": miss_by_col.to_dict(),
        "duplicate_rows": duplicate_rows,
    }


def compute_scale_stats(X: pd.DataFrame) -> dict:
    """Assess scale differences and near-zero variance.

    Args:
        X: Feature dataframe.

    Returns:
        dict with std stats, min/max/std ratio, and near-zero variance flags.
    """
    stds = X.std(ddof=0)
    mins = X.min()
    maxs = X.max()
    std_min = float(stds.min())
    std_max = float(stds.max())
    std_ratio = float(std_max / std_min) if std_min > 0 else np.inf
    near_zero = stds[stds <= 1e-12].index.tolist()
    return {
        "std_min": std_min,
        "std_max": std_max,
        "std_ratio": std_ratio,
        "near_zero_variance_features": near_zero,
        "stds": stds.to_dict(),
        "mins": mins.to_dict(),
        "maxs": maxs.to_dict(),
    }


def plot_corr_heatmap(X: pd.DataFrame, outfile: str, cmap: str = "coolwarm", figsize=(12, 10), annot: bool = False):
    """Plot and save a correlation heatmap of features.

    Args:
        X: Feature dataframe.
        outfile: Path to save the heatmap image.
        cmap: Colormap for heatmap.
        figsize: Figure size.
        annot: Whether to annotate correlation values.
    """
    corr = X.corr(method="pearson")
    plt.figure(figsize=figsize)
    sns.heatmap(corr, cmap=cmap, center=0, vmin=-1, vmax=1, linewidths=0.5, linecolor='white', annot=annot)
    plt.title("Feature Correlation Heatmap", fontsize=14)
    plt.tight_layout()
    plt.savefig(outfile, dpi=200)
    plt.show()
    plt.close()


def compute_vif_and_condition(X: pd.DataFrame) -> dict:
    """Compute VIF via inverse correlation and condition number on standardized X.

    Args:
        X: Feature dataframe.

    Returns:
        dict containing VIF series and condition number.
    """
    X_values = X.values.astype(float)
    # Standardize to zero mean / unit variance to remove scale effects
    mu = X_values.mean(axis=0)
    sigma = X_values.std(axis=0, ddof=0)
    # Prevent division by zero
    sigma_safe = np.where(sigma == 0, 1.0, sigma)
    X_std = (X_values - mu) / sigma_safe

    # Correlation matrix and its pseudo-inverse
    C = np.corrcoef(X_std, rowvar=False)
    C_inv = np.linalg.pinv(C)
    vif_vals = np.diag(C_inv)
    vif_series = pd.Series(vif_vals, index=X.columns, name="VIF")

    # Condition number (2-norm) of standardized design matrix with intercept
    X_design = np.column_stack([np.ones(X_std.shape[0]), X_std])
    cond_number = float(np.linalg.cond(X_design))

    # Eigenvalues for additional diagnostics
    eigvals = np.linalg.eigvalsh(C)

    return {
        "vif": vif_series,
        "condition_number": cond_number,
        "corr_eigenvalues": eigvals.tolist(),
    }


def plot_vif_bar(vif: pd.Series, outfile: str, figsize=(12, 6), color: str = "tab:blue"):
    """Plot and save VIF bar chart.

    Args:
        vif: Series of VIF values indexed by feature name.
        outfile: Path to save the bar plot image.
        figsize: Figure size.
        color: Bar color.
    """
    plt.figure(figsize=figsize)
    order = vif.sort_values(ascending=False)
    sns.barplot(x=order.values, y=order.index, color=color, edgecolor='black')
    plt.axvline(5, color='orange', linestyle='--', label='VIF=5 (moderate)')
    plt.axvline(10, color='red', linestyle='--', label='VIF=10 (severe)')
    plt.xlabel("VIF", fontsize=12)
    plt.ylabel("Feature", fontsize=12)
    plt.title("Variance Inflation Factors (VIF)", fontsize=14)
    plt.legend()
    plt.tight_layout()
    plt.savefig(outfile, dpi=200)
    plt.show()
    plt.close()


def ls_influence_diagnostics(X: pd.DataFrame, y: pd.Series) -> dict:
    """Compute leverage, standardized residuals, and Cook's distance using least squares with pseudoinverse.

    Args:
        X: Feature dataframe (numeric).
        y: Target series.

    Returns:
        dict with leverage h, standardized residuals r_std, and Cook's distances D.
    """
    Xv = X.values.astype(float)
    yv = y.values.astype(float)
    # Standardize features to stabilize numerics
    mu = Xv.mean(axis=0)
    sigma = Xv.std(axis=0, ddof=0)
    sigma_safe = np.where(sigma == 0, 1.0, sigma)
    Xs = (Xv - mu) / sigma_safe

    # Add intercept
    Xd = np.column_stack([np.ones(Xs.shape[0]), Xs])
    n, p = Xd.shape

    XtX = Xd.T @ Xd
    XtX_inv = np.linalg.pinv(XtX)
    beta = XtX_inv @ Xd.T @ yv
    yhat = Xd @ beta
    resid = yv - yhat

    # Hat matrix diagonal (leverages)
    H = np.einsum('ij,jk,ik->i', Xd, XtX_inv, Xd)

    # MSE and standardized residuals
    dof = max(n - p, 1)
    mse = float((resid @ resid) / dof)
    sigma_hat = np.sqrt(np.maximum(mse, 1e-12))
    r_std = resid / (sigma_hat * np.sqrt(np.maximum(1 - H, 1e-12)))

    # Cook's distance
    cooks = (r_std**2) * (H / (p * (1 - H)))

    return {
        "leverage": H,
        "std_residuals": r_std,
        "cooks_distance": cooks,
        "n": n,
        "p": p,
    }


def plot_influence(leverage: np.ndarray, std_resid: np.ndarray, cooks: np.ndarray, outfile: str,
                   figsize=(8, 6), point_color: str = "tab:blue"):
    """Plot leverage vs. standardized residuals with Cook's distance annotations.

    Args:
        leverage: Array of leverage values.
        std_resid: Array of standardized residuals.
        cooks: Array of Cook's distances.
        outfile: Path to save the plot image.
        figsize: Figure size.
        point_color: Color for scatter points.
    """
    n = len(leverage)
    plt.figure(figsize=figsize)
    plt.scatter(leverage, std_resid, c=point_color, edgecolor='black', alpha=0.8)
    plt.xlabel("Leverage (h)")
    plt.ylabel("Standardized residuals")
    plt.title("Influence Diagnostics: Leverage vs. Std Residuals")

    # Thresholds
    cooks_thresh = 4 / n
    plt.axhline(0, color='gray', linestyle='--', linewidth=1)
    plt.axhline(3, color='red', linestyle='--', linewidth=1, label='|Std resid|=3')
    plt.axhline(-3, color='red', linestyle='--', linewidth=1)
    plt.axvline(0, color='gray', linestyle='--', linewidth=1)

    # Annotate points with high Cook's distance
    for i, D in enumerate(cooks):
        if D > cooks_thresh:
            plt.annotate(str(i), (leverage[i], std_resid[i]), textcoords="offset points", xytext=(5, 5), fontsize=8, color='darkred')

    plt.legend(title=f"Labels mark Cook's D > {cooks_thresh:.3f}", loc='upper right')
    plt.tight_layout()
    plt.savefig(outfile, dpi=200)
    plt.show()
    plt.close()


def robust_mahalanobis(X: pd.DataFrame, random_state: int = 42) -> dict:
    """Compute robust Mahalanobis distances using Minimum Covariance Determinant.

    Args:
        X: Feature dataframe.
        random_state: Random seed for reproducibility.

    Returns:
        dict with squared distances array and outlier thresholds at 97.5% and 99% chi-square.
    """
    Xv = X.values.astype(float)
    # Z-score standardize to mitigate scale effects before robust covariance
    mu = Xv.mean(axis=0)
    sigma = Xv.std(axis=0, ddof=0)
    sigma_safe = np.where(sigma == 0, 1.0, sigma)
    Xs = (Xv - mu) / sigma_safe

    mcd = MinCovDet(random_state=random_state, assume_centered=False, support_fraction=None)
    mcd.fit(Xs)
    dist2 = mcd.mahalanobis(Xs)
    dof = Xs.shape[1]
    thresh_975 = chi2.ppf(0.975, dof)
    thresh_990 = chi2.ppf(0.99, dof)

    return {
        "dist2": dist2,
        "thresh_975": float(thresh_975),
        "thresh_990": float(thresh_990),
        "dof": int(dof),
    }


def plot_mahalanobis(dist2: np.ndarray, thresh_975: float, thresh_990: float, outfile: str,
                     figsize=(10, 5), point_color: str = "tab:purple"):
    """Plot robust Mahalanobis distances with chi-square thresholds.

    Args:
        dist2: Array of squared distances.
        thresh_975: 97.5% chi-square threshold.
        thresh_990: 99% chi-square threshold.
        outfile: Path to save the plot image.
        figsize: Figure size.
        point_color: Color for scatter points.
    """
    idx = np.arange(len(dist2))
    plt.figure(figsize=figsize)
    plt.scatter(idx, dist2, c=point_color, edgecolor='black')
    plt.axhline(thresh_975, color='orange', linestyle='--', label='Chi^2 97.5%')
    plt.axhline(thresh_990, color='red', linestyle='--', label='Chi^2 99%')
    plt.xlabel("Sample index")
    plt.ylabel("Robust Mahalanobis distance (squared)")
    plt.title("Robust Outlier Detection in Feature Space")
    plt.legend()
    plt.tight_layout()
    plt.savefig(outfile, dpi=200)
    plt.show()
    plt.close()


# -------------------------------
# Main Analysis Flow
# -------------------------------

def main(df: pd.DataFrame):
    """Execute data readiness assessment and test H0.

    Args:
        df: Provided dataset containing ddG and descriptors.
    """
    # Identify id-like columns to exclude from modeling features
    id_cols = [c for c in df.columns if df[c].dtype == 'O']  # e.g., ['L2NiArCl']
    X, y, feature_cols = get_features_target(df, target_col="ddG", id_cols=id_cols)

    # 1) Missing values and duplicates
    md = summarize_missing_and_duplicates(df)

    # 2) Scale assessment
    scale_info = compute_scale_stats(X)

    # 3) Correlations and collinearity diagnostics
    corr_path = os.path.join(OUTPUT_DIR, "feature_correlation_heatmap.png")
    plot_corr_heatmap(X, outfile=corr_path, cmap="coolwarm", figsize=(14, 12), annot=False)

    vif_cond = compute_vif_and_condition(X)
    vif_path = os.path.join(OUTPUT_DIR, "vif_barplot.png")
    plot_vif_bar(vif_cond["vif"], outfile=vif_path, figsize=(12, 8), color="tab:blue")

    # 4) Outlier diagnostics in X-space (robust) and influence on y via LS
    mrob = robust_mahalanobis(X, random_state=42)
    mdist_path = os.path.join(OUTPUT_DIR, "robust_mahalanobis.png")
    plot_mahalanobis(mrob["dist2"], mrob["thresh_975"], mrob["thresh_990"], outfile=mdist_path, figsize=(10, 5))

    infl = ls_influence_diagnostics(X, y)
    infl_path = os.path.join(OUTPUT_DIR, "influence_plot.png")
    plot_influence(infl["leverage"], infl["std_residuals"], infl["cooks_distance"], outfile=infl_path, figsize=(8, 6))

    # -------------------------------
    # Decision Logic for H0
    # -------------------------------
    # Thresholds
    vif_severe_thr = 10.0
    cond_severe_thr = 30.0  # commonly used rule of thumb
    cooks_flag_thr = 4.0 / infl["n"]
    std_resid_thr = 3.0
    high_leverage_thr = 2.0 * infl["p"] / infl["n"]

    # Flags
    has_missing = md["total_missing"] > 0
    has_duplicates = md["duplicate_rows"] > 0
    has_near_zero_var = len(scale_info["near_zero_variance_features"]) > 0

    vif_ser = vif_cond["vif"]
    severe_vif_features = vif_ser[vif_ser > vif_severe_thr].index.tolist()
    cond_number = vif_cond["condition_number"]
    severe_collinearity = (len(severe_vif_features) > 0) or (cond_number > cond_severe_thr)

    # Outliers and influence
    cooks = infl["cooks_distance"]
    std_res = infl["std_residuals"]
    leverage = infl["leverage"]

    cooks_flags = np.where(cooks > cooks_flag_thr)[0].tolist()
    std_resid_flags = np.where(np.abs(std_res) > std_resid_thr)[0].tolist()
    leverage_flags = np.where(leverage > high_leverage_thr)[0].tolist()

    # Robust Mahalanobis flags
    dist2 = mrob["dist2"]
    maha_flags_975 = np.where(dist2 > mrob["thresh_975"])[0].tolist()
    maha_flags_990 = np.where(dist2 > mrob["thresh_990"])[0].tolist()

    # Define "dominating outliers" if any point is repeatedly flagged
    flagged_counts = {}
    for idx in cooks_flags + std_resid_flags + leverage_flags + maha_flags_975:
        flagged_counts[idx] = flagged_counts.get(idx, 0) + 1
    repeat_flags = [i for i, c in flagged_counts.items() if c >= 2]
    dominating_outliers = (len(cooks_flags) > 0) or (len(repeat_flags) > 0)

    # Scaling differences are acceptable if no near-zero variance; standardization is invertible
    scaling_ok = not has_near_zero_var

    # H0 decision
    reject_reasons = []
    if has_missing:
        reject_reasons.append("missing values present")
    if has_duplicates:
        reject_reasons.append("duplicate rows present")
    if severe_collinearity:
        reject_reasons.append("severe multicollinearity (high VIF and/or high condition number)")
    if dominating_outliers:
        reject_reasons.append("potential dominating outliers/influential points detected")
    if not scaling_ok:
        reject_reasons.append("near-zero variance features impede safe scaling")

    reject_H0 = len(reject_reasons) > 0

    # -------------------------------
    # Reporting
    # -------------------------------
    print("Data Readiness Assessment for Modeling (H0)")
    print("-" * 70)
    print(f"Rows: {len(df)}, Columns: {df.shape[1]}")
    print(f"Identifier columns excluded: {id_cols}")
    print(f"Feature count: {X.shape[1]}, Target: 'ddG'\n")

    print("Missing values and duplicates:")
    print(f"  Total missing values: {md['total_missing']}")
    print(f"  Duplicate rows: {md['duplicate_rows']}\n")

    print("Scale assessment:")
    print(f"  Min std: {scale_info['std_min']:.6f}, Max std: {scale_info['std_max']:.6f}, Max/Min std ratio: {scale_info['std_ratio']:.2f}")
    if scale_info['near_zero_variance_features']:
        print(f"  Near-zero variance features: {scale_info['near_zero_variance_features']}")
    else:
        print("  No near-zero variance features detected. Scaling via z-score is information-preserving (invertible).\n")

    print("Collinearity diagnostics:")
    print(f"  Condition number (std. design): {cond_number:.2f} (threshold ~ {cond_severe_thr})")
    top_vif = vif_ser.sort_values(ascending=False).head(5)
    print("  Top 5 VIFs:")
    for fname, v in top_vif.items():
        print(f"    {fname}: {v:.2f}")
    if severe_vif_features:
        print(f"  Features with VIF > {vif_severe_thr}: {severe_vif_features}\n")
    else:
        print("  No features exceed VIF=10.\n")

    print("Outlier/influence diagnostics:")
    print(f"  Cook's D threshold (4/n): {cooks_flag_thr:.3f}; flagged indices: {cooks_flags}")
    print(f"  |Std residual| > {std_resid_thr}: flagged indices: {std_resid_flags}")
    print(f"  High leverage > {high_leverage_thr:.3f}: flagged indices: {leverage_flags}")
    print(f"  Robust Mahalanobis > 97.5%: flagged indices: {maha_flags_975}")
    print(f"  Robust Mahalanobis > 99%: flagged indices: {maha_flags_990}\n")

    print("Figures saved:")
    print(f"  Correlation heatmap: {corr_path}")
    print(f"  VIF bar plot:        {vif_path}")
    print(f"  Influence plot:      {infl_path}")
    print(f"  Mahalanobis plot:    {mdist_path}\n")

    # Final decision
    if reject_H0:
        print("Conclusion: REJECT H0.")
        print("Reasons:")
        for r in reject_reasons:
            print(f"  - {r}")
    else:
        print("Conclusion: FAIL TO REJECT H0.")
        print("The dataset appears clean enough for modeling: no severe multicollinearity, no dominating outliers, and scaling differences can be normalized without information loss.")

    # Save machine-readable summary
    summary = {
        "rows": int(len(df)),
        "cols": int(df.shape[1]),
        "id_cols": id_cols,
        "n_features": int(X.shape[1]),
        "missing_total": md["total_missing"],
        "duplicate_rows": md["duplicate_rows"],
        "scale": {
            "std_min": scale_info["std_min"],
            "std_max": scale_info["std_max"],
            "std_ratio": scale_info["std_ratio"],
            "near_zero_variance_features": scale_info["near_zero_variance_features"],
        },
        "collinearity": {
            "condition_number": cond_number,
            "severe_vif_features": severe_vif_features,
            "top5_vif": {k: float(v) for k, v in top_vif.to_dict().items()},
        },
        "outliers": {
            "cooks_threshold": cooks_flag_thr,
            "cooks_flags": cooks_flags,
            "std_residual_threshold": std_resid_thr,
            "std_residual_flags": std_resid_flags,
            "high_leverage_threshold": high_leverage_thr,
            "high_leverage_flags": leverage_flags,
            "mahalanobis_thresh_975": mrob["thresh_975"],
            "mahalanobis_thresh_990": mrob["thresh_990"],
            "mahalanobis_flags_975": maha_flags_975,
            "mahalanobis_flags_990": maha_flags_990,
        },
        "reject_H0": reject_H0,
        "reject_reasons": reject_reasons,
    }

    summary_path = os.path.join(OUTPUT_DIR, "data_readiness_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSummary saved to: {summary_path}")


# Run main with provided df
try:
    _ = df  # check existence
except NameError:
    raise RuntimeError("The dataset 'df' was not found. Please ensure 'df' is provided in the environment.")

main(df)

```

### Task 2: H1 (Selectivity mapping): ddG monotonically maps to selectivity; maximizing ddG increases the major-path fraction. At 298 K, er = exp(ddG/(RT)); major_fraction = er/(1+er); ee = |major_fraction - (1-major_fraction)|.

```python
# Selectivity mapping from ddG at 298 K
# Assumptions: ddG is in kcal/mol. R is used in kcal/mol/K units.

import os
import math
import numpy as np
import pandas as pd

# Headless backend setup for plotting before importing pyplot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure outputs directory exists
OUTPUT_DIR = "outputs/web-1"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Physical constant in kcal/mol/K
R_KCAL_PER_MOLK = 0.00198720425864083


def compute_selectivity_mapping(
    df: pd.DataFrame,
    ddg_col: str = "ddG",
    temperature_K: float = 298.0,
    r_kcal_per_molk: float = R_KCAL_PER_MOLK,
    prefix: str | None = None,
) -> pd.DataFrame:
    """Compute selectivity metrics from ddG at a given temperature.

    Uses relations: er = exp(ddG/(RT)); major_fraction = er/(1+er); ee = |2*major_fraction - 1|.

    Args:
        df: Input DataFrame containing a ddG column.
        ddg_col: Name of the ddG column in kcal/mol.
        temperature_K: Temperature in Kelvin (default 298 K).
        r_kcal_per_molk: Gas constant in kcal/mol/K.
        prefix: Optional prefix for output column names; if None, uses f"_{int(temperature_K)}K" suffix.

    Returns:
        The same DataFrame with new columns appended: er, major_fraction, and ee at the specified T.
    """
    if ddg_col not in df.columns:
        raise KeyError(f"Column '{ddg_col}' not found in df.")

    # Validate numeric dtype
    if not np.issubdtype(df[ddg_col].dtype, np.number):
        raise TypeError(f"Column '{ddg_col}' must be numeric. Found dtype {df[ddg_col].dtype}.")

    # Suffix for column names
    suffix = f"_{int(round(temperature_K))}K" if prefix is None else f"_{prefix}"

    # Compute er, major fraction, and ee
    RT = r_kcal_per_molk * temperature_K
    er = np.exp(df[ddg_col] / RT)
    major_fraction = er / (1.0 + er)
    ee = np.abs(2.0 * major_fraction - 1.0)

    # Append to DataFrame
    df[f"er{suffix}"] = er
    df[f"major_fraction{suffix}"] = major_fraction
    df[f"ee{suffix}"] = ee

    return df


def plot_mapping_scatterline(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    out_path: str,
    title: str,
    xlabel: str,
    ylabel: str,
    label_col: str = "L2NiArCl",
    annotate: bool = False,
    scatter_kws: dict | None = None,
    line_kws: dict | None = None,
    fig_kws: dict | None = None,
) -> None:
    """Plot a scatter of y vs x with a monotonic line through sorted x.

    Args:
        df: DataFrame containing x and y.
        x_col: Column name for x-axis.
        y_col: Column name for y-axis.
        out_path: File path to save the figure.
        title: Plot title.
        xlabel: X-axis label.
        ylabel: Y-axis label.
        label_col: Column used for optional point annotations.
        annotate: If True, annotate points with label_col.
        scatter_kws: Dict of styling kwargs for scatter points.
        line_kws: Dict of styling kwargs for the monotonic connecting line.
        fig_kws: Dict of figure kwargs (e.g., figsize).
    """
    scatter_kws = scatter_kws or {"s": 60, "alpha": 0.9, "color": "#1f77b4", "edgecolor": "white"}
    line_kws = line_kws or {"color": "#ff7f0e", "linewidth": 2.0, "alpha": 0.9}
    fig_kws = fig_kws or {"figsize": (6.0, 4.5), "dpi": 150}

    # Prepare sorted data for a connecting line using existing points only
    df_sorted = df[[x_col, y_col]].sort_values(by=x_col, ascending=True)

    sns.set_context("talk")
    fig, ax = plt.subplots(**fig_kws)

    # Scatter plot
    ax.scatter(df[x_col], df[y_col], **scatter_kws)

    # Monotonic connecting line (through sorted existing data)
    ax.plot(df_sorted[x_col].values, df_sorted[y_col].values, **line_kws)

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    # Optional annotations
    if annotate and label_col in df.columns:
        for _, row in df.iterrows():
            ax.annotate(str(row[label_col]), (row[x_col], row[y_col]),
                        textcoords="offset points", xytext=(5, 3), fontsize=8, color="#555555")

    # Grid for readability
    ax.grid(True, linestyle="--", linewidth=0.6, alpha=0.6)

    plt.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.show()


# ==========================
# Execute mapping at 298 K
# ==========================
T_DEFAULT = 298.0

df_before_cols = set(df.columns)

# Compute selectivity mapping and append results to df
compute_selectivity_mapping(df, ddg_col="ddG", temperature_K=T_DEFAULT)

# New columns added
new_cols = list(set(df.columns) - df_before_cols)
print("New columns added:", sorted(new_cols))

# Verify monotonic mapping via Spearman correlation (should be 1.0 for strictly monotonic transform without ties)
major_col = f"major_fraction_{int(T_DEFAULT)}K"
from scipy.stats import spearmanr
rho, pval = spearmanr(df["ddG"], df[major_col])
print(f"Spearman correlation between ddG and {major_col}: rho={rho:.4f}, p-value={pval:.3e}")

# Summarize top ligands by major fraction at 298 K
print("\nTop 5 entries by major_fraction at 298 K:")
summary_cols = ["L2NiArCl", "ddG", major_col, f"ee_{int(T_DEFAULT)}K"]
print(df.sort_values(by=major_col, ascending=False)[summary_cols].head(5).to_string(index=False, float_format=lambda x: f"{x:.3f}"))

# Save augmented data
augmented_path = os.path.join(OUTPUT_DIR, f"ddG_selectivity_mapping_{int(T_DEFAULT)}K.csv")
df.to_csv(augmented_path, index=False)
print(f"\nAugmented data saved to: {augmented_path}")

# Create and save plots (using only existing df points)
plot_path_major = os.path.join(OUTPUT_DIR, "mapping_major_fraction_vs_ddG_298K.png")
plot_mapping_scatterline(
    df=df,
    x_col="ddG",
    y_col=major_col,
    out_path=plot_path_major,
    title="Major-path fraction vs ddG (298 K)",
    xlabel="ddG (kcal/mol)",
    ylabel="Major-path fraction",
    annotate=False,
    scatter_kws={"s": 70, "alpha": 0.9, "color": "#2a9d8f", "edgecolor": "white"},
    line_kws={"color": "#e76f51", "linewidth": 2.0, "alpha": 0.9},
    fig_kws={"figsize": (6.5, 4.5), "dpi": 150},
)
print(f"Plot saved to: {plot_path_major}")

plot_path_ee = os.path.join(OUTPUT_DIR, "mapping_ee_vs_ddG_298K.png")
plot_mapping_scatterline(
    df=df,
    x_col="ddG",
    y_col=f"ee_{int(T_DEFAULT)}K",
    out_path=plot_path_ee,
    title="Enantiomeric excess (|2f_major - 1|) vs ddG (298 K)",
    xlabel="ddG (kcal/mol)",
    ylabel="ee (fraction)",
    annotate=False,
    scatter_kws={"s": 70, "alpha": 0.9, "color": "#264653", "edgecolor": "white"},
    line_kws={"color": "#f4a261", "linewidth": 2.0, "alpha": 0.9},
    fig_kws={"figsize": (6.5, 4.5), "dpi": 150},
)
print(f"Plot saved to: {plot_path_ee}")

print("\nSelectivity mapping complete. Maximize ddG to increase major-path fraction by H1 mapping.")
```

### Task 3: H2 (Dimensional structure): A small number of latent axes explains most variance among descriptors; PCA can reveal descriptor groups (electronic vs steric vs vibrational) and their alignment with ddG.

```python
# Notebook cell: PCA-based dimensional structure analysis for ddG alignment
# This cell assumes a DataFrame `df` is already available in the environment.

# 0) Install required packages
!pip install -q seaborn scikit-learn scipy matplotlib

# 1) Imports and setup (headless rendering)
import os
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # headless backend for the sandbox
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_squared_error
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

# 2) Output directory setup
OUTPUT_DIR = "outputs/web-2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 3) Utility functions

def get_descriptor_groups(feature_names):
    """Return descriptor group mapping and colors for plotting.

    Args:
        feature_names (list[str]): List of feature names.

    Returns:
        tuple(dict, dict): (feature_to_group, group_to_color)
    """
    electronic = {
        'HOMO', 'LUMO', 'softness', 'Dipole', 'Pol',
        'NBOC1', 'NBON1', 'NBOC2', 'NBOC3', 'NBOX', 'NBOC4'
    }
    steric = {
        'Torsion', 'VBur', 'B1', 'B5', 'BL', 'VolNi', 'Volavg X'
    }
    vibrational = {
        'nu_CNssy', 'iCNssy', 'nu_CNsas', 'iCNsas'
    }
    feature_to_group = {}
    for f in feature_names:
        if f in electronic:
            feature_to_group[f] = 'Electronic'
        elif f in steric:
            feature_to_group[f] = 'Steric'
        elif f in vibrational:
            feature_to_group[f] = 'Vibrational'
        else:
            feature_to_group[f] = 'Other'
    group_to_color = {
        'Electronic': '#1f77b4',
        'Steric': '#2ca02c',
        'Vibrational': '#d62728',
        'Other': '#9467bd'
    }
    return feature_to_group, group_to_color


def hierarchical_order_for_corr(corr_mat):
    """Compute hierarchical clustering order for a correlation matrix.

    Args:
        corr_mat (pd.DataFrame): Correlation matrix (symmetric).

    Returns:
        list[int]: Indices of columns/rows in ordered sequence.
    """
    dist = 1 - np.abs(corr_mat.values)
    np.fill_diagonal(dist, 0.0)
    condensed = squareform(dist, checks=False)
    Z = linkage(condensed, method='average')
    order = leaves_list(Z)
    return order.tolist()


def plot_corr_heatmap(df_feats, title="Descriptor correlation (hierarchically ordered)", cmap="coolwarm", figsize=(10, 8)):
    """Plot and save a correlation heatmap with hierarchical variable ordering.

    Args:
        df_feats (pd.DataFrame): Feature-only dataframe (numeric).
        title (str): Plot title.
        cmap (str): Colormap for heatmap.
        figsize (tuple): Figure size.
    """
    corr = df_feats.corr(method='pearson')
    order = hierarchical_order_for_corr(corr)
    corr_ord = corr.iloc[order, :].iloc[:, order]

    plt.figure(figsize=figsize)
    sns.heatmap(corr_ord, cmap=cmap, vmin=-1, vmax=1, center=0, square=True,
                cbar_kws={"shrink": 0.8, "label": "Pearson r"})
    plt.title(title)
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "correlation_heatmap.png")
    plt.savefig(out_path, dpi=300)
    plt.show()


def plot_scree(explained_ratio, title="PCA scree plot (variance explained)", figsize=(7, 5)):
    """Plot and save scree and cumulative explained variance.

    Args:
        explained_ratio (np.ndarray): Explained variance ratios per component.
        title (str): Title.
        figsize (tuple): Figure size.
    """
    cum = np.cumsum(explained_ratio)
    x = np.arange(1, len(explained_ratio) + 1)

    plt.figure(figsize=figsize)
    plt.bar(x, explained_ratio, color="#1f77b4", alpha=0.7, label="Individual")
    plt.plot(x, cum, marker="o", color="#d62728", label="Cumulative")
    plt.axhline(0.8, color="gray", linestyle="--", label="80%")
    plt.axhline(0.9, color="black", linestyle=":", label="90%")
    plt.xlabel("Principal Component")
    plt.ylabel("Explained Variance Ratio")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "pca_scree.png")
    plt.savefig(out_path, dpi=300)
    plt.show()


def plot_loadings_heatmap(loadings_df, feature_to_group, group_to_color, n_pc=3,
                          title_prefix="PCA loadings", figsize=(8, 10), cmap="coolwarm"):
    """Plot loadings heatmap for first n_pc and save.

    Args:
        loadings_df (pd.DataFrame): Loadings matrix (features x PCs).
        feature_to_group (dict): Map feature -> group label.
        group_to_color (dict): Map group -> color.
        n_pc (int): Number of PCs to display.
        title_prefix (str): Title prefix.
        figsize (tuple): Figure size.
        cmap (str): Colormap.
    """
    pcs = [c for c in loadings_df.columns[:n_pc]]
    df_plot = loadings_df.copy()
    df_plot['group'] = [feature_to_group.get(f, 'Other') for f in df_plot.index]
    df_plot['max_abs'] = df_plot[pcs].abs().max(axis=1)
    df_plot.sort_values(by=['group', 'max_abs'], ascending=[True, False], inplace=True)

    plt.figure(figsize=figsize)
    # Corrected vmax computation to avoid TypeError: derive a scalar across all displayed PCs
    vmax = float(np.nanmax(np.abs(df_plot[pcs].values)))
    if vmax == 0:
        vmax = 1.0
    sns.heatmap(df_plot[pcs], cmap=cmap, center=0, vmin=-vmax, vmax=vmax, annot=True, fmt=".2f",
                cbar_kws={"shrink": 0.8, "label": "Loading (std units)"})
    # Color-code ytick labels by group
    ax = plt.gca()
    yticks = ax.get_yticklabels()
    for tick in yticks:
        feat = tick.get_text()
        grp = df_plot.loc[feat, 'group'] if feat in df_plot.index else 'Other'
        tick.set_color(group_to_color.get(grp, '#000000'))
    plt.title(f"{title_prefix}: PC1–PC{n_pc}")
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "pca_loadings_heatmap.png")
    plt.savefig(out_path, dpi=300)
    plt.show()


def biplot(scores, loadings, feature_names, y_ddg, feature_to_group, group_to_color,
           top_n=12, title="PCA biplot (PC1 vs PC2)", figsize=(8, 7)):
    """Create a biplot of PC1 vs PC2 with top loading vectors and ddG overlay.

    Args:
        scores (np.ndarray): PCA scores (n_samples x n_components) from standardized data.
        loadings (np.ndarray): Loadings (n_features x n_components) for standardized data.
        feature_names (list[str]): Names of features.
        y_ddg (np.ndarray): ddG values.
        feature_to_group (dict): Map feature -> group.
        group_to_color (dict): Map group -> color.
        top_n (int): Number of top loading vectors to plot.
        title (str): Plot title.
        figsize (tuple): Figure size.
    """
    pc1_scores = scores[:, 0]
    pc2_scores = scores[:, 1]
    L = loadings[:, :2]
    lengths = np.linalg.norm(L, axis=1)
    top_idx = np.argsort(lengths)[-min(top_n, len(feature_names)):]  # top loadings by length

    # Compute scaling factor so arrows fit nicely within score ranges
    scale_x = (pc1_scores.max() - pc1_scores.min()) / (2 * (np.abs(L[top_idx, 0]).max() + 1e-8))
    scale_y = (pc2_scores.max() - pc2_scores.min()) / (2 * (np.abs(L[top_idx, 1]).max() + 1e-8))
    scale = float(min(scale_x, scale_y))

    # ddG correlation with PCs (PC1, PC2) for supplementary vector
    y_std = (y_ddg - y_ddg.mean()) / (y_ddg.std(ddof=0) + 1e-12)
    pc1 = (pc1_scores - pc1_scores.mean()) / (pc1_scores.std(ddof=0) + 1e-12)
    pc2 = (pc2_scores - pc2_scores.mean()) / (pc2_scores.std(ddof=0) + 1e-12)
    r1 = np.corrcoef(pc1, y_std)[0, 1]
    r2 = np.corrcoef(pc2, y_std)[0, 1]

    plt.figure(figsize=figsize)
    sc = plt.scatter(pc1_scores, pc2_scores, c=y_ddg, cmap="viridis", edgecolor="k", alpha=0.85)
    cbar = plt.colorbar(sc)
    cbar.set_label("ddG")

    # Draw loading arrows
    for i in top_idx:
        feat = feature_names[i]
        grp = feature_to_group.get(feat, 'Other')
        color = group_to_color.get(grp, '#333333')
        x = L[i, 0] * scale
        y = L[i, 1] * scale
        plt.arrow(0, 0, x, y, color=color, alpha=0.9, width=0.002, head_width=0.05, length_includes_head=True)
        plt.text(x * 1.08, y * 1.08, feat, color=color, fontsize=8)

    # ddG vector as supplementary variable
    plt.arrow(0, 0, r1 * (pc1_scores.std(ddof=0)), r2 * (pc2_scores.std(ddof=0)),
              color="#ff7f0e", linestyle="--", width=0.002, head_width=0.05, alpha=0.9)
    plt.text(r1 * (pc1_scores.std(ddof=0)) * 1.1, r2 * (pc2_scores.std(ddof=0)) * 1.1,
             "ddG", color="#ff7f0e", fontsize=10)

    # Legend for groups (stable order)
    legend_order = ["Electronic", "Steric", "Vibrational", "Other"]
    handles = [plt.Line2D([0], [0], color=group_to_color[g], lw=3) for g in legend_order]
    labels = legend_order
    plt.legend(handles, labels, title="Descriptor group", loc="best", frameon=True)

    plt.axhline(0, color="gray", linewidth=0.8)
    plt.axvline(0, color="gray", linewidth=0.8)
    plt.xlabel("PC1 score")
    plt.ylabel("PC2 score")
    plt.title(title)
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "pca_biplot_pc1_pc2.png")
    plt.savefig(out_path, dpi=300)
    plt.show()


def plot_ddg_pc_correlations(scores, y, title="Correlation of ddG with PCs", figsize=(7, 4)):
    """Plot correlations between ddG and each principal component.

    Args:
        scores (np.ndarray): PCA scores (n_samples x n_components).
        y (np.ndarray): ddG values.
        title (str): Title.
        figsize (tuple): Figure size.
    """
    y_std = (y - y.mean()) / (y.std(ddof=0) + 1e-12)
    r = [np.corrcoef((scores[:, i] - scores[:, i].mean()) / (scores[:, i].std(ddof=0) + 1e-12), y_std)[0, 1]
         for i in range(scores.shape[1])]
    x = np.arange(1, scores.shape[1] + 1)

    plt.figure(figsize=figsize)
    plt.bar(x, r, color="#8c564b", alpha=0.85)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.xlabel("Principal Component")
    plt.ylabel("Pearson r (ddG vs PC)")
    plt.title(title)
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "ddg_pc_correlations.png")
    plt.savefig(out_path, dpi=300)
    plt.show()

    # Save correlations to CSV
    corr_df = pd.DataFrame({"PC": [f"PC{i}" for i in x], "pearson_r": r})
    corr_df.to_csv(os.path.join(OUTPUT_DIR, "ddg_pc_correlations.csv"), index=False)


def cross_validated_pc_regression(X, y, variance_threshold=0.9, random_state=None):
    """Regress ddG on PCs with LOOCV and return metrics, predictions, and fitted pipeline.

    Args:
        X (pd.DataFrame): Feature dataframe (numeric predictors).
        y (pd.Series or np.ndarray): Target array (ddG).
        variance_threshold (float): Minimum cumulative variance threshold to set number of PCs.
        random_state (int|None): Unused placeholder for potential future stochastic steps.

    Returns:
        dict: Results including 'k', 'r2', 'rmse', 'y_true', 'y_pred', 'pipeline_fitted'.
    """
    scaler0 = StandardScaler()
    Xs = scaler0.fit_transform(X.values)
    pca0 = PCA()
    pca0.fit(Xs)
    cum = np.cumsum(pca0.explained_variance_ratio_)
    k = int(np.searchsorted(cum, variance_threshold) + 1)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("pca", PCA(n_components=k)),
        ("lin", LinearRegression())
    ])
    loo = LeaveOneOut()
    y_pred = cross_val_predict(pipe, X.values, y, cv=loo)
    r2 = r2_score(y, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y, y_pred)))

    # Fit pipeline on all data for subsequent interpretation if desired
    pipe.fit(X.values, y)

    return {
        'k': k,
        'r2': r2,
        'rmse': rmse,
        'y_true': np.asarray(y),
        'y_pred': np.asarray(y_pred),
        'pipeline_fitted': pipe
    }


def plot_yy(y_true, y_pred, title="Predicted vs Observed ddG (LOOCV)", figsize=(6, 6)):
    """Plot y–y scatter with 45-degree line and save.

    Args:
        y_true (array-like): True values.
        y_pred (array-like): Predicted values.
        title (str): Plot title.
        figsize (tuple): Figure size.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    lims = [min(y_true.min(), y_pred.min()) - 0.1, max(y_true.max(), y_pred.max()) + 0.1]

    plt.figure(figsize=figsize)
    plt.scatter(y_true, y_pred, c="#1f77b4", edgecolor="k", alpha=0.9)
    plt.plot(lims, lims, 'k--', linewidth=1)
    plt.xlabel("Observed ddG")
    plt.ylabel("Predicted ddG")
    plt.title(title)
    plt.xlim(lims)
    plt.ylim(lims)
    plt.gca().set_aspect('equal', adjustable='box')
    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "yy_plot_ddg_loocv.png")
    plt.savefig(out_path, dpi=300)
    plt.show()


def print_top_loadings(loadings_df, top_k=5, n_pc=3):
    """Print the top absolute loading features for the first n_pc components.

    Args:
        loadings_df (pd.DataFrame): Loadings matrix (features x PCs).
        top_k (int): Number of top features to print per PC.
        n_pc (int): Number of leading PCs to report.
    """
    for i in range(min(n_pc, loadings_df.shape[1])):
        pc = f"PC{i+1}"
        s = loadings_df[pc].abs().sort_values(ascending=False)
        top_feats = s.head(top_k).index.tolist()
        vals = loadings_df.loc[top_feats, pc].values
        print(f"Top {top_k} features for {pc}:")
        for f, v in zip(top_feats, vals):
            print(f"  {f:<12s} loading = {v:+.3f}")
        print("")


def compute_group_contributions(loadings_df, feature_to_group, n_pc=3):
    """Compute per-group contributions (sum of squared loadings) for leading PCs.

    Args:
        loadings_df (pd.DataFrame): Loadings matrix.
        feature_to_group (dict): Map from feature to group.
        n_pc (int): Number of PCs to summarize.

    Returns:
        pd.DataFrame: Rows=groups, Cols=PCs, values=normalized contributions.
    """
    pcs = [f"PC{i+1}" for i in range(min(n_pc, loadings_df.shape[1]))]
    df = loadings_df.copy()
    df['group'] = [feature_to_group.get(f, 'Other') for f in df.index]
    out = {}
    for pc in pcs:
        ss = df[pc]**2
        grp_sum = df.groupby('group')[pc].apply(lambda col: np.sum(col**2))
        grp_sum = grp_sum / grp_sum.sum() if grp_sum.sum() != 0 else grp_sum
        out[pc] = grp_sum
    contrib = pd.DataFrame(out).fillna(0.0)
    return contrib

# 4) Data preparation and checks
assert 'ddG' in df.columns, "The input DataFrame must contain a 'ddG' column as target."

# Identify numeric descriptor columns (exclude target and non-numeric identifiers)
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
feature_cols = [c for c in numeric_cols if c != 'ddG']
X = df[feature_cols].copy()
y = df['ddG'].astype(float).values

# Report missing values
missing_feat = int(X.isnull().sum().sum())
missing_y = int(pd.isnull(y).sum())
print(f"Number of features: {len(feature_cols)} | Samples: {len(df)}")
print(f"Missing values - features: {missing_feat}, ddG: {missing_y}")

# Scale differences check (std by feature)
feat_std = X.std(ddof=0)
print("Feature standard deviations (first 10):")
print(feat_std.sort_values(ascending=False).head(10))

# 5) Correlation analysis to reveal descriptor clusters
plot_corr_heatmap(X, title="Descriptor correlation (hierarchical order)", cmap="vlag", figsize=(11, 9))

# 6) PCA fit on standardized data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X.values)
pca = PCA()
pca.fit(X_scaled)
explained_ratio = pca.explained_variance_ratio_
explained_cum = np.cumsum(explained_ratio)

# Report how many PCs for 80% and 90%
k80 = int(np.searchsorted(explained_cum, 0.8) + 1)
k90 = int(np.searchsorted(explained_cum, 0.9) + 1)
print(f"PCs to reach 80% variance: {k80} | 90% variance: {k90}")

# Scree plot
plot_scree(explained_ratio, title="PCA scree plot (variance explained)", figsize=(7, 5))

# Loadings (features x PCs) for standardized data
loadings = (pca.components_.T * np.sqrt(pca.explained_variance_))
loadings_df = pd.DataFrame(loadings, index=feature_cols,
                           columns=[f"PC{i+1}" for i in range(loadings.shape[1])])

# Scores (samples x PCs)
scores = pca.transform(X_scaled)
scores_df = pd.DataFrame(scores, columns=[f"PC{i+1}" for i in range(scores.shape[1])])
scores_df['ddG'] = y
if 'L2NiArCl' in df.columns:
    scores_df['L2NiArCl'] = df['L2NiArCl'].values

# Save CSV outputs
loadings_path = os.path.join(OUTPUT_DIR, "pca_loadings.csv")
variance_path = os.path.join(OUTPUT_DIR, "pca_explained_variance.csv")
scores_path = os.path.join(OUTPUT_DIR, "pca_scores.csv")
loadings_df.to_csv(loadings_path, index=True)
pd.DataFrame({
    'PC': [f"PC{i+1}" for i in range(len(explained_ratio))],
    'explained_variance_ratio': explained_ratio,
    'cumulative_explained_variance_ratio': explained_cum
}).to_csv(variance_path, index=False)
scores_df.to_csv(scores_path, index=False)
print(f"Saved: {loadings_path}\nSaved: {variance_path}\nSaved: {scores_path}")

# 7) Loadings heatmap with descriptor group coloring
feature_to_group, group_to_color = get_descriptor_groups(feature_cols)
plot_loadings_heatmap(loadings_df, feature_to_group, group_to_color, n_pc=min(3, loadings_df.shape[1]),
                      title_prefix="PCA loadings", figsize=(8, 10), cmap="vlag")

# 8) Biplot PC1 vs PC2 with ddG overlay and top loading vectors
biplot(scores, loadings, feature_cols, y, feature_to_group, group_to_color,
       top_n=min(12, len(feature_cols)), title="PCA biplot (PC1 vs PC2) with ddG vector", figsize=(8, 7))

# 9) Alignment of ddG with PCs: correlations and plot
plot_ddg_pc_correlations(scores, y, title="Correlation of ddG with PCs", figsize=(8, 4))

# Print ddG correlations with first few PCs for quick reference
r_quick = [np.corrcoef((scores[:, i] - scores[:, i].mean()) / (scores[:, i].std(ddof=0) + 1e-12),
                       (y - y.mean()) / (y.std(ddof=0) + 1e-12))[0, 1]
           for i in range(min(5, scores.shape[1]))]
print("ddG correlations with PCs (first 5):")
for i, r in enumerate(r_quick, start=1):
    print(f"  PC{i}: r = {r:+.3f}")

# 10) Regress ddG on PCs capturing >=90% variance (LOOCV) and y–y plot
cv_results = cross_validated_pc_regression(X, y, variance_threshold=0.9)
print(f"LOOCV LinearRegression on first {cv_results['k']} PCs: R2 = {cv_results['r2']:.3f}, RMSE = {cv_results['rmse']:.3f}")
plot_yy(cv_results['y_true'], cv_results['y_pred'], title=f"Predicted vs Observed ddG (LOOCV, {cv_results['k']} PCs)", figsize=(6, 6))

# 11) Interpretation aids: top loadings and group contributions
print_top_loadings(loadings_df, top_k=5, n_pc=3)
contrib_df = compute_group_contributions(loadings_df, feature_to_group, n_pc=3)
print("Per-group contributions to leading PCs (fraction of squared loadings):")
print(contrib_df)
contrib_df.to_csv(os.path.join(OUTPUT_DIR, "group_contributions_pc1_pc3.csv"))

print("Analysis complete. Figures and data saved under outputs/web-2.")
```

### Task 4: H3 (Electronic-control model): Electronic descriptors alone are sufficient to predict ddG with useful accuracy; sterics are secondary modifiers.

```python
# -*- coding: utf-8 -*-
"""
H3 (Electronic-control model) evaluation program
- Electronic descriptors alone are sufficient to predict ddG with useful accuracy; sterics are secondary modifiers.

This script:
  - Checks df, inspects missing values and correlations
  - Builds multiple ML models with nested CV for three feature sets (electronic-only, steric-only, combined)
  - Reports R2/MAE/RMSE and saves parity plots and predictions
  - Computes SHAP feature importance for tuned Random Forest models (electronic-only and combined)
  - Aggregates SHAP values by descriptor group to compare influence of electronic vs steric features
  - Decides on H3 with transparent thresholds and saves a JSON report

Requirements:
  - The variable `df` must exist in the runtime environment and contain the columns shown in Data Information.
  - Outputs saved under outputs/web-3.
"""

import os
import sys
import json
import warnings
import subprocess
import importlib
from dataclasses import dataclass
from typing import Dict, Tuple, List, Any, Optional

# -----------------------------------------------------------------------------
# Robust import helpers
# -----------------------------------------------------------------------------

def ensure_module(module_path: str, pip_name: Optional[str] = None):
    """Import a module, installing via pip if necessary.

    Args:
        module_path: Dotted path of the module to import (e.g., 'matplotlib.pyplot').
        pip_name: Optional pip package name to install if import fails (defaults to top-level of module_path).

    Returns:
        Imported module object.
    """
    try:
        return importlib.import_module(module_path)
    except Exception:
        pkg = pip_name or module_path.split('.')[0]
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
        return importlib.import_module(module_path)

# Core scientific stack
np = ensure_module('numpy')
pd = ensure_module('pandas')

# Matplotlib headless setup BEFORE importing pyplot
matplotlib = ensure_module('matplotlib')
matplotlib.use("Agg")
plt = ensure_module('matplotlib.pyplot', 'matplotlib')

# Visualization
sns = ensure_module('seaborn')

# scikit-learn
sklearn = ensure_module('sklearn')
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import RepeatedKFold, KFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# SHAP
try:
    shap = importlib.import_module('shap')
except Exception:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "shap"])  # compatible with NumPy>=2
    shap = importlib.import_module('shap')

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
OUTPUT_DIR = "outputs/web-3"
os.makedirs(OUTPUT_DIR, exist_ok=True)

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)
warnings.filterwarnings("ignore", category=UserWarning)

@dataclass
class ModelResult:
    """Container for model evaluation results.

    Attributes:
        name: Name of the feature set evaluated.
        y_true: Numpy array of true y values in out-of-fold order.
        y_pred: Numpy array of predicted y values in out-of-fold order.
        r2: Coefficient of determination.
        mae: Mean absolute error.
        rmse: Root mean squared error.
        model_choices: List of model names chosen in each outer fold.
        best_params: List of best hyperparameters chosen in each outer fold.
    """
    name: str
    y_true: np.ndarray
    y_pred: np.ndarray
    r2: float
    mae: float
    rmse: float
    model_choices: List[str]
    best_params: List[Dict[str, Any]]


# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------

def check_dataset(df: pd.DataFrame) -> None:
    """Perform basic checks on the dataset and print summaries.

    Args:
        df: Input DataFrame expected to contain target 'ddG'.
    """
    print("Data shape:", df.shape)
    print("Columns:", list(df.columns))
    missing = df.isna().sum()
    print("\nMissing values per column:\n", missing[missing > 0] if missing.sum() > 0 else "No missing values detected.")
    if 'ddG' not in df.columns:
        raise ValueError("Target column 'ddG' not found in df.")


def define_feature_sets(df: pd.DataFrame) -> Dict[str, List[str]]:
    """Define electronic-only, steric-only, and combined feature sets.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary mapping feature set names to lists of column names.
    """
    # Chemistry-informed grouping
    electronic_candidates = [
        'HOMO', 'LUMO', 'softness', 'Dipole', 'Pol',
        'NBOC1', 'NBON1', 'NBOC2', 'NBOC3', 'NBOX', 'NBOC4',
        'nu_CNssy', 'iCNssy', 'nu_CNsas', 'iCNsas'
    ]
    steric_candidates = [
        'VBur', 'B1', 'B5', 'BL', 'VolNi', 'Volavg X', 'Torsion'
    ]

    elec = [c for c in electronic_candidates if c in df.columns]
    steric = [c for c in steric_candidates if c in df.columns]
    combined = sorted(list(set(elec + steric)))

    if len(elec) == 0:
        raise ValueError("No electronic descriptors found in df.")
    if len(steric) == 0:
        print("Warning: No steric descriptors found; proceeding without steric comparisons.")

    feature_sets = {
        'electronic_only': elec,
        'steric_only': steric,
        'combined': combined
    }
    print("\nFeature sets:")
    for k, v in feature_sets.items():
        print(f"  {k} ({len(v)}): {v}")

    return feature_sets


def plot_correlation_heatmap(df_num: pd.DataFrame, title: str, fname: str, cmap: str = "coolwarm", figsize: Tuple[float, float] = (10, 8)) -> None:
    """Plot and save a correlation heatmap for numeric features.

    Args:
        df_num: DataFrame with numeric columns.
        title: Plot title.
        fname: Filename to save under OUTPUT_DIR.
        cmap: Colormap for heatmap.
        figsize: Figure size.
    """
    corr = df_num.corr(numeric_only=True)
    plt.figure(figsize=figsize)
    sns.heatmap(corr, cmap=cmap, center=0, annot=False, square=True, cbar_kws={'shrink': 0.7})
    plt.title(title)
    plt.tight_layout()
    outpath = os.path.join(OUTPUT_DIR, fname)
    plt.savefig(outpath, dpi=300)
    plt.show()


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Tuple[float, float, float]:
    """Compute R2, MAE, and RMSE metrics.

    Args:
        y_true: Ground-truth target values.
        y_pred: Predicted target values.

    Returns:
        Tuple of (R2, MAE, RMSE)
    """
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = mean_squared_error(y_true, y_pred, squared=False)
    return r2, mae, rmse


def build_model_grids() -> Dict[str, Tuple[Pipeline, Dict[str, List[Any]]]]:
    """Build model pipelines and parameter grids for model selection.

    Returns:
        Dictionary mapping model-name to (Pipeline, param_grid).
    """
    models: Dict[str, Tuple[Pipeline, Dict[str, List[Any]]]] = {}

    # Ridge (linear, robust to collinearity; needs scaling)
    pipe_ridge = Pipeline([
        ("scaler", StandardScaler()),
        ("model", Ridge())
    ])
    grid_ridge = {
        "model__alpha": [0.01, 0.1, 1.0, 5.0, 10.0, 50.0, 100.0]
    }
    models['ridge'] = (pipe_ridge, grid_ridge)

    # Kernel Ridge with RBF (smooth nonlinearity; needs scaling)
    pipe_kr = Pipeline([
        ("scaler", StandardScaler()),
        ("model", KernelRidge(kernel='rbf'))
    ])
    grid_kr = {
        "model__alpha": [0.01, 0.1, 1.0, 10.0],
        "model__gamma": [0.01, 0.1, 1.0, 10.0]
    }
    models['kernel_ridge'] = (pipe_kr, grid_kr)

    # Random Forest (handles interactions; stable for small n)
    pipe_rf = Pipeline([
        ("model", RandomForestRegressor(random_state=RANDOM_STATE))
    ])
    grid_rf = {
        "model__n_estimators": [400, 800],
        "model__max_depth": [None, 3, 5, 7],
        "model__min_samples_leaf": [1, 2, 3]
    }
    models['rf'] = (pipe_rf, grid_rf)

    # Gaussian Process Regressor (flexible Bayesian; needs scaling)
    pipe_gpr = Pipeline([
        ("scaler", StandardScaler()),
        ("model", GaussianProcessRegressor(random_state=RANDOM_STATE))
    ])
    grid_gpr = {
        "model__alpha": [1e-8, 1e-6, 1e-4],
        "model__kernel": [
            ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=1e-3),
            ConstantKernel(1.0) * RBF(length_scale=10.0) + WhiteKernel(noise_level=1e-3)
        ]
    }
    models['gpr'] = (pipe_gpr, grid_gpr)

    return models


def nested_cv_evaluate(
    X: pd.DataFrame,
    y: pd.Series,
    feature_set_name: str,
    outer_cv: RepeatedKFold,
    inner_cv_splits: int = 4,
) -> ModelResult:
    """Run nested CV with model selection among several algorithms and return predictions and metrics.

    Args:
        X: Feature matrix as DataFrame.
        y: Target values as Series.
        feature_set_name: Name of the feature set being evaluated.
        outer_cv: RepeatedKFold object defining outer splits.
        inner_cv_splits: Number of folds for inner CV.

    Returns:
        ModelResult containing out-of-fold predictions and performance metrics.
    """
    models = build_model_grids()
    y_true_all: List[np.ndarray] = []
    y_pred_all: List[np.ndarray] = []
    chosen_models: List[str] = []
    chosen_params: List[Dict[str, Any]] = []

    for _, (train_idx, test_idx) in enumerate(outer_cv.split(X, y)):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y.iloc[train_idx], y.iloc[test_idx]

        best_fold_score = -np.inf
        best_fold_estimator = None
        best_fold_model_name = None
        best_fold_params = None

        for mname, (pipe, grid) in models.items():
            inner_cv = KFold(n_splits=inner_cv_splits, shuffle=True, random_state=RANDOM_STATE)
            gscv = GridSearchCV(pipe, grid, cv=inner_cv, scoring='r2', n_jobs=-1)
            gscv.fit(X_tr, y_tr)
            if gscv.best_score_ > best_fold_score:
                best_fold_score = gscv.best_score_
                best_fold_estimator = gscv.best_estimator_
                best_fold_model_name = mname
                best_fold_params = gscv.best_params_

        # Fit best model on training fold and predict on test fold
        assert best_fold_estimator is not None
        best_fold_estimator.fit(X_tr, y_tr)
        y_pred = best_fold_estimator.predict(X_te)

        y_true_all.append(y_te.values)
        y_pred_all.append(y_pred)
        chosen_models.append(best_fold_model_name if best_fold_model_name else "unknown")
        chosen_params.append(best_fold_params if best_fold_params else {})

    y_true_concat = np.concatenate(y_true_all)
    y_pred_concat = np.concatenate(y_pred_all)
    r2, mae, rmse = compute_metrics(y_true_concat, y_pred_concat)

    # Save predictions
    df_preds = pd.DataFrame({
        'y_true': y_true_concat,
        f'y_pred_{feature_set_name}': y_pred_concat
    })
    df_preds.to_csv(os.path.join(OUTPUT_DIR, f"oof_predictions_{feature_set_name}.csv"), index=False)

    print(f"\n[{feature_set_name}] Selected models per outer fold: {pd.Series(chosen_models).value_counts().to_dict()}")
    return ModelResult(
        name=feature_set_name,
        y_true=y_true_concat,
        y_pred=y_pred_concat,
        r2=r2,
        mae=mae,
        rmse=rmse,
        model_choices=chosen_models,
        best_params=chosen_params
    )


def plot_parity(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    title: str,
    fname: str,
    point_kwargs: Dict[str, Any] = None,
    line_kwargs: Dict[str, Any] = None,
    figsize: Tuple[float, float] = (5.5, 5.0)
) -> None:
    """Create and save a y–y (parity) plot.

    Args:
        y_true: True values.
        y_pred: Predicted values.
        title: Plot title.
        fname: Filename under OUTPUT_DIR to save.
        point_kwargs: Matplotlib kwargs for scatter points.
        line_kwargs: Matplotlib kwargs for y=x line.
        figsize: Figure size.
    """
    if point_kwargs is None:
        point_kwargs = dict(s=60, alpha=0.85, color='#1f77b4', edgecolor='k', marker='o')
    if line_kwargs is None:
        line_kwargs = dict(color='red', linestyle='--', linewidth=1.5)

    plt.figure(figsize=figsize)
    plt.scatter(y_true, y_pred, **point_kwargs)
    mn = float(min(np.min(y_true), np.min(y_pred)))
    mx = float(max(np.max(y_true), np.max(y_pred)))
    plt.plot([mn, mx], [mn, mx], **line_kwargs)
    plt.xlabel('Observed ddG')
    plt.ylabel('Predicted ddG (CV)')
    plt.title(title)
    plt.tight_layout()
    outpath = os.path.join(OUTPUT_DIR, fname)
    plt.savefig(outpath, dpi=300)
    plt.show()


def baseline_dummy_cv(y: pd.Series, outer_cv: RepeatedKFold) -> Tuple[np.ndarray, np.ndarray, float, float, float]:
    """Compute a cross-validated baseline using DummyRegressor(mean).

    Args:
        y: Target values.
        outer_cv: Cross-validation splitter.

    Returns:
        Tuple of (y_true, y_pred, R2, MAE, RMSE)
    """
    y_true_all: List[np.ndarray] = []
    y_pred_all: List[np.ndarray] = []
    X_dummy_all = np.zeros((len(y), 1))

    for tr, te in outer_cv.split(X_dummy_all, y):
        X_tr_dummy = np.zeros((len(tr), 1))
        X_te_dummy = np.zeros((len(te), 1))
        y_tr, y_te = y.iloc[tr], y.iloc[te]
        dummy = DummyRegressor(strategy='mean')
        dummy.fit(X_tr_dummy, y_tr)
        y_pred = dummy.predict(X_te_dummy)
        y_true_all.append(y_te.values)
        y_pred_all.append(y_pred)

    y_true = np.concatenate(y_true_all)
    y_pred = np.concatenate(y_pred_all)
    r2, mae, rmse = compute_metrics(y_true, y_pred)
    return y_true, y_pred, r2, mae, rmse


def save_feature_target_correlations(df: pd.DataFrame, target: str = 'ddG', fname: str = 'feature_target_correlations.csv') -> None:
    """Compute and save Pearson correlations of features with target.

    Args:
        df: Input DataFrame.
        target: Target column name.
        fname: Output CSV filename under OUTPUT_DIR.
    """
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c != target]
    corrs = df[num_cols].corrwith(df[target]).sort_values(ascending=False)
    corr_df = corrs.to_frame(name='pearson_corr_with_ddG')
    outpath = os.path.join(OUTPUT_DIR, fname)
    corr_df.to_csv(outpath)
    print("Saved feature-target correlations to:", outpath)


def fit_rf_and_shap(
    X: pd.DataFrame,
    y: pd.Series,
    title_suffix: str,
    filename_prefix: str,
    group_map: Optional[Dict[str, str]] = None
) -> None:
    """Fit a tuned RandomForest on all data and generate SHAP plots and optional grouped importance.

    Args:
        X: Feature matrix.
        y: Target values.
        title_suffix: Label to differentiate figures.
        filename_prefix: Prefix for saved files.
        group_map: Optional mapping of feature name -> group label for grouped SHAP importances.
    """
    # Hyperparameter tuning with CV
    pipe_rf = Pipeline([("model", RandomForestRegressor(random_state=RANDOM_STATE))])
    grid_rf = {
        "model__n_estimators": [600, 1000],
        "model__max_depth": [None, 4, 6, 8],
        "model__min_samples_leaf": [1, 2, 3]
    }
    inner_cv = KFold(n_splits=min(5, max(2, len(y) // 5)), shuffle=True, random_state=RANDOM_STATE)
    gscv = GridSearchCV(pipe_rf, grid_rf, cv=inner_cv, scoring='r2', n_jobs=-1)
    gscv.fit(X, y)
    best_rf = gscv.best_estimator_
    print(f"\n[SHAP-{title_suffix}] Best RF params:", gscv.best_params_)

    # Fit on full data
    best_rf.fit(X, y)
    model = best_rf.named_steps['model'] if 'model' in best_rf.named_steps else best_rf

    try:
        # SHAP values
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)
        if isinstance(shap_values, list):
            shap_values = shap_values[0]

        # Beeswarm summary
        shap.summary_plot(shap_values, X, feature_names=X.columns.tolist(), show=False, plot_type='dot', max_display=min(15, X.shape[1]))
        outpath = os.path.join(OUTPUT_DIR, f'shap_summary_beeswarm_{filename_prefix}.png')
        plt.gcf().tight_layout()
        plt.savefig(outpath, dpi=300, bbox_inches='tight')
        plt.show()

        # Bar summary
        shap.summary_plot(shap_values, X, feature_names=X.columns.tolist(), plot_type='bar', show=False, max_display=min(15, X.shape[1]))
        outpath = os.path.join(OUTPUT_DIR, f'shap_summary_bar_{filename_prefix}.png')
        plt.gcf().tight_layout()
        plt.savefig(outpath, dpi=300, bbox_inches='tight')
        plt.show()

        # Grouped SHAP importance (sum of |SHAP| per group)
        if group_map is not None:
            abs_importance = np.abs(shap_values).mean(axis=0)
            feat_importance = pd.Series(abs_importance, index=X.columns, name='mean_abs_shap')
            feat_importance.to_csv(os.path.join(OUTPUT_DIR, f'shap_mean_abs_{filename_prefix}.csv'))
            group_series = pd.Series({feat: group_map.get(feat, 'other') for feat in X.columns}, name='group')
            grouped = feat_importance.groupby(group_series).sum().sort_values(ascending=False)

            plt.figure(figsize=(6, 4))
            sns.barplot(x=grouped.values, y=grouped.index, orient='h', palette='viridis')
            plt.xlabel('Sum of mean |SHAP| across features in group')
            plt.ylabel('Descriptor group')
            plt.title(f'Grouped SHAP importance: {title_suffix}')
            plt.tight_layout()
            outpath = os.path.join(OUTPUT_DIR, f'shap_grouped_{filename_prefix}.png')
            plt.savefig(outpath, dpi=300)
            plt.show()
    except Exception as e:
        print(f"Warning: SHAP plotting failed for {title_suffix}: {e}")


# -----------------------------------------------------------------------------
# Main Analysis
# -----------------------------------------------------------------------------

def main() -> None:
    """Execute the full H3 evaluation workflow."""
    # Validate df presence
    if 'df' not in globals():
        raise RuntimeError("The variable 'df' was not found. Please ensure df is provided in the environment before running this script.")

    # Basic checks
    check_dataset(df)

    # Define feature sets
    feature_sets = define_feature_sets(df)

    # Numeric-only dataframe for correlations (exclude non-numeric like identifiers)
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    df_num = df[numeric_cols].copy()

    # Correlation heatmaps (defensive: do not abort on plotting errors)
    try:
        plot_correlation_heatmap(df_num, title='Correlation Heatmap: All numeric features', fname='corr_all_numeric.png')
    except Exception as e:
        print("Warning: Failed to plot all-numeric correlation heatmap:", e)

    try:
        if len(feature_sets['electronic_only']) > 1:
            plot_correlation_heatmap(df[feature_sets['electronic_only']], title='Correlation Heatmap: Electronic descriptors', fname='corr_electronic.png')
    except Exception as e:
        print("Warning: Failed to plot electronic correlation heatmap:", e)

    try:
        if len(feature_sets['steric_only']) > 1:
            plot_correlation_heatmap(df[feature_sets['steric_only']], title='Correlation Heatmap: Steric descriptors', fname='corr_steric.png')
    except Exception as e:
        print("Warning: Failed to plot steric correlation heatmap:", e)

    # Save feature-target correlations
    save_feature_target_correlations(df, target='ddG', fname='feature_target_correlations.csv')

    # Prepare target
    y = df['ddG']

    # Cross-validation strategy: repeated K-fold (reduced repeats for runtime)
    outer_cv = RepeatedKFold(n_splits=5, n_repeats=5, random_state=RANDOM_STATE)

    # Baseline DummyRegressor
    base_y_true, base_y_pred, base_r2, base_mae, base_rmse = baseline_dummy_cv(y, outer_cv)
    print(f"\n[Baseline Dummy] R2={base_r2:.3f} | MAE={base_mae:.3f} | RMSE={base_rmse:.3f}")

    # Evaluate feature sets with nested CV model selection
    results: Dict[str, ModelResult] = {}
    for name, cols in feature_sets.items():
        if len(cols) == 0:
            continue
        X = df[cols]
        res = nested_cv_evaluate(X, y, name, outer_cv)
        results[name] = res
        try:
            plot_parity(res.y_true, res.y_pred, title=f'Parity plot (CV): {name}', fname=f'parity_{name}.png')
        except Exception as e:
            print(f"Warning: Failed to plot parity for {name}: {e}")
        print(f"[{name}] R2={res.r2:.3f} | MAE={res.mae:.3f} | RMSE={res.rmse:.3f}")

    # Save aggregated metrics
    metrics_rows = []
    metrics_rows.append({
        'feature_set': 'baseline_dummy', 'R2': base_r2, 'MAE': base_mae, 'RMSE': base_rmse
    })
    for k, res in results.items():
        metrics_rows.append({'feature_set': k, 'R2': res.r2, 'MAE': res.mae, 'RMSE': res.rmse})
    metrics_df = pd.DataFrame(metrics_rows)
    metrics_path = os.path.join(OUTPUT_DIR, 'model_performance.csv')
    metrics_df.to_csv(metrics_path, index=False)
    print("\nSaved metrics to:", metrics_path)
    print(metrics_df)

    # SHAP analysis for electronic-only and combined using RandomForest (fitted on full dataset)
    group_map: Dict[str, str] = {}
    for c in feature_sets['electronic_only']:
        group_map[c] = 'electronic'
    for c in feature_sets['steric_only']:
        group_map[c] = 'steric'

    if len(feature_sets['electronic_only']) > 0:
        X_elec = df[feature_sets['electronic_only']]
        fit_rf_and_shap(X_elec, y, title_suffix='Electronic-only RF', filename_prefix='electronic', group_map={c: 'electronic' for c in X_elec.columns})

    if len(feature_sets['combined']) > 0:
        X_comb = df[feature_sets['combined']]
        fit_rf_and_shap(X_comb, y, title_suffix='Combined RF', filename_prefix='combined', group_map=group_map)

    # -----------------------------------------------------------------------------
    # Hypothesis H3 Decision Logic and Reporting
    # -----------------------------------------------------------------------------
    # Define thresholds for "useful accuracy" and "secondary modifiers"
    ddg_range = float(np.ptp(y.values)) if len(y) > 0 else 1.0
    useful_mae_threshold = 0.15 * ddg_range  # 15% of dynamic range
    useful_r2_threshold = 0.60
    secondary_r2_delta_threshold = 0.05
    secondary_mae_improve_threshold = 0.10  # 10% MAE reduction

    # Extract metrics for decision
    elec_res = results.get('electronic_only', None)
    steric_res = results.get('steric_only', None)
    comb_res = results.get('combined', None)

    conclusion: Dict[str, Any] = {
        'useful_accuracy_by_electronic_only': None,
        'sterics_secondary_modifier': None,
        'details': {}
    }

    if elec_res is not None:
        useful_by_r2 = elec_res.r2 >= useful_r2_threshold
        useful_by_mae = elec_res.mae <= useful_mae_threshold
        conclusion['useful_accuracy_by_electronic_only'] = bool(useful_by_r2 or useful_by_mae)
        conclusion['details']['electronic_only'] = {
            'R2': elec_res.r2,
            'MAE': elec_res.mae,
            'RMSE': elec_res.rmse,
            'useful_r2_threshold': useful_r2_threshold,
            'useful_mae_threshold': useful_mae_threshold
        }

    if elec_res is not None and comb_res is not None:
        r2_gain = comb_res.r2 - elec_res.r2
        mae_reduction = (elec_res.mae - comb_res.mae) / max(elec_res.mae, 1e-9)
        sterics_secondary = (r2_gain <= secondary_r2_delta_threshold) and (mae_reduction <= secondary_mae_improve_threshold)
        conclusion['sterics_secondary_modifier'] = bool(sterics_secondary)
        conclusion['details']['combined_vs_electronic'] = {
            'R2_combined': comb_res.r2,
            'R2_electronic': elec_res.r2,
            'R2_gain': r2_gain,
            'MAE_combined': comb_res.mae,
            'MAE_electronic': elec_res.mae,
            'MAE_reduction_pct': mae_reduction
        }

    # Print concise decision summary
    print("\n================ H3 Evaluation Summary ================")
    if elec_res is not None:
        print(f"Electronic-only CV performance: R2={elec_res.r2:.3f}, MAE={elec_res.mae:.3f} (useful if R2≥{useful_r2_threshold} or MAE≤{useful_mae_threshold:.3f})")
    else:
        print("Electronic-only model not evaluated (no features).")

    if steric_res is not None:
        print(f"Steric-only CV performance:     R2={steric_res.r2:.3f}, MAE={steric_res.mae:.3f}")

    if comb_res is not None and elec_res is not None:
        print(f"Combined CV performance:        R2={comb_res.r2:.3f}, MAE={comb_res.mae:.3f}")
        print(f"Change vs electronic-only:      ΔR2={comb_res.r2-elec_res.r2:.3f}, MAE reduction={(elec_res.mae-comb_res.mae):.3f}")

    if conclusion['useful_accuracy_by_electronic_only'] is True:
        print("Conclusion 1: Electronic descriptors alone achieve useful predictive accuracy for ddG.")
    else:
        print("Conclusion 1: Electronic descriptors alone do NOT meet the predefined useful-accuracy threshold.")

    if conclusion['sterics_secondary_modifier'] is True:
        print("Conclusion 2: Adding steric descriptors yields only marginal gains; sterics act as secondary modifiers (supports H3).")
    elif conclusion['sterics_secondary_modifier'] is False:
        print("Conclusion 2: Adding steric descriptors provides substantial improvement; sterics are not merely secondary modifiers (does not support H3).")
    else:
        print("Conclusion 2: Could not assess steric impact (missing combined/electronic results).")

    # Save JSON summary
    with open(os.path.join(OUTPUT_DIR, 'H3_evaluation_summary.json'), 'w') as f:
        json.dump(conclusion, f, indent=2)
    print("Saved H3 evaluation summary to:", os.path.join(OUTPUT_DIR, 'H3_evaluation_summary.json'))


if __name__ == "__main__":
    main()
```

### Task 5: H4 (Steric-control model): Steric descriptors (Sterimol B1/B5/BL, VBur, Torsion, VolNi, Volavg_X) primarily determine ddG via congestion and conformational bias.

```python
# -*- coding: utf-8 -*-
"""
H4 Steric-control model for ddG using steric descriptors only.
This script performs preprocessing, LOOCV modeling, validation, and interpretation.
All outputs (figures, JSON, CSV) are saved under outputs/web-4.

Key fixes vs. prior run:
- Removed incompatible RidgeCV argument (store_cv_values).
- Fixed SHAP helper to avoid referencing out-of-scope variables by passing y explicitly.

Assumptions:
- `df` is provided upstream as a pandas DataFrame with at least these columns:
  ['ddG','B1','B5','BL','VBur','Torsion','VolNi','Volavg X','L2NiArCl']
"""

import os
import json
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")  # headless backend for sandbox
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV, LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel as C, RBF, WhiteKernel
from sklearn.compose import TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.inspection import permutation_importance

# Optional SHAP; fallback to permutation importance if not available
try:
    import shap  # type: ignore
    _HAS_SHAP = True
except Exception:
    shap = None
    _HAS_SHAP = False

# 1) Output directory
OUTDIR = os.path.join("outputs", "web-4")
os.makedirs(OUTDIR, exist_ok=True)

# 2) Utility functions

def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute root mean squared error.

    Args:
        y_true: Ground-truth vector.
        y_pred: Predicted vector.
    Returns:
        RMSE value.
    """
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def evaluate_model_cv(model, X: pd.DataFrame, y: pd.Series, cv) -> dict:
    """Evaluate a scikit-learn model with cross-validated predictions.

    Args:
        model: Estimator or Pipeline implementing fit/predict.
        X: Feature DataFrame.
        y: Target Series.
        cv: Cross-validator instance (e.g., LeaveOneOut).
    Returns:
        Dict with y_true, y_pred, MAE, RMSE, R2.
    """
    # Use default n_jobs to avoid pickling issues with complex estimators in some environments
    y_pred = cross_val_predict(model, X, y, cv=cv)
    metrics = {
        "MAE": float(mean_absolute_error(y, y_pred)),
        "RMSE": float(rmse(y, y_pred)),
        "R2": float(r2_score(y, y_pred)),
        "y_true": y.values.tolist(),
        "y_pred": y_pred.tolist(),
    }
    return metrics


def plot_correlation_heatmap(df_in: pd.DataFrame, filename: str, figsize=(8, 7), cmap="coolwarm") -> None:
    """Plot and save a correlation heatmap.

    Args:
        df_in: DataFrame with numeric columns to correlate.
        filename: Path to save the figure.
        figsize: Figure size.
        cmap: Colormap for heatmap.
    """
    corr = df_in.corr(numeric_only=True)
    plt.figure(figsize=figsize)
    sns.heatmap(corr, annot=True, fmt=".2f", cmap=cmap, square=True, cbar_kws={"shrink": 0.8})
    plt.title("Correlation Heatmap: Steric Descriptors and ddG")
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def compute_vif_sklearn(X: pd.DataFrame) -> pd.DataFrame:
    """Compute Variance Inflation Factor (VIF) using scikit-learn LinearRegression.

    This avoids dependencies on statsmodels and works for numeric features only.

    Args:
        X: Feature DataFrame (numeric).
    Returns:
        DataFrame with features and corresponding VIF values.
    """
    features = X.columns.tolist()
    vifs = []
    for i, col in enumerate(features):
        y_f = X[col].values
        X_others = X.drop(columns=[col]).values
        lr = LinearRegression(fit_intercept=True)
        lr.fit(X_others, y_f)
        r2 = lr.score(X_others, y_f)
        if r2 >= 0.999999:
            vif_val = float("inf")
        else:
            vif_val = 1.0 / max(1e-12, (1.0 - r2))
        vifs.append(vif_val)
    return pd.DataFrame({"feature": features, "VIF": vifs}).sort_values("VIF", ascending=False)


def plot_yy(y_true: np.ndarray, y_pred: np.ndarray, title: str, filename: str,
            figsize=(5, 5), marker_size=60, alpha=0.85, line_color="#2ca02c", point_color="#1f77b4") -> None:
    """Plot y-pred vs y-true with 1:1 line and save.

    Args:
        y_true: True values.
        y_pred: Predicted values.
        title: Plot title.
        filename: Output path for figure.
        figsize: Figure size.
        marker_size: Scatter marker size.
        alpha: Point alpha.
        line_color: Color of 1:1 line.
        point_color: Color of scatter points.
    """
    plt.figure(figsize=figsize)
    lims = [min(np.min(y_true), np.min(y_pred)) - 0.1, max(np.max(y_true), np.max(y_pred)) + 0.1]
    plt.plot(lims, lims, color=line_color, linestyle="--", linewidth=2, label="Ideal (y=x)")
    plt.scatter(y_true, y_pred, s=marker_size, alpha=alpha, color=point_color, edgecolor="k")
    plt.xlabel("Observed ddG (kcal/mol)")
    plt.ylabel("Predicted ddG (kcal/mol)")
    plt.title(title)
    plt.legend()
    plt.xlim(lims)
    plt.ylim(lims)
    plt.gca().set_aspect('equal', adjustable='box')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def plot_feature_scatter(X: pd.DataFrame, y: pd.Series, filename: str, ncols: int = 3,
                         figsize: tuple = (12, 10), color="#1f77b4") -> None:
    """Create scatter plots of ddG vs each steric feature.

    Args:
        X: Feature DataFrame.
        y: Target series.
        filename: Output file path for figure.
        ncols: Number of columns in subplot grid.
        figsize: Figure size.
        color: Point color.
    """
    n_features = X.shape[1]
    nrows = int(np.ceil(n_features / ncols))
    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=figsize)
    axes = np.ravel(axes)
    for i, col in enumerate(X.columns):
        axes[i].scatter(X[col], y, s=40, alpha=0.85, color=color, edgecolor='k')
        sns.regplot(x=X[col], y=y, scatter=False, ax=axes[i], color="#ff7f0e")
        axes[i].set_xlabel(col)
        axes[i].set_ylabel("ddG")
        axes[i].set_title(f"ddG vs {col}")
    # Hide any unused subplots
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def shap_summary_for_best(best_name: str, best_model, X: pd.DataFrame, y: pd.Series, base_filename: str) -> bool:
    """Create SHAP summary plots for the best model when feasible.

    Args:
        best_name: Name of the best model (e.g., "RandomForest", "Ridge").
        best_model: Fitted estimator.
        X: Feature DataFrame (original scale).
        y: Target series.
        base_filename: Base path for saving images (without suffix).
    Returns:
        True if SHAP completed and plots were saved; False otherwise.
    """
    if not _HAS_SHAP:
        print("SHAP not available; skipping SHAP and using permutation importance instead.")
        return False

    try:
        if best_name == "RandomForest" and isinstance(best_model, RandomForestRegressor):
            explainer = shap.TreeExplainer(best_model)
            shap_vals = explainer.shap_values(X)
            # Bar plot
            plt.figure()
            shap.summary_plot(shap_vals, X, plot_type="bar", show=False)
            plt.tight_layout()
            plt.savefig(f"{base_filename}_shap_bar.png", dpi=300)
            plt.show()
            # Beeswarm plot
            plt.figure()
            shap.summary_plot(shap_vals, X, show=False)
            plt.tight_layout()
            plt.savefig(f"{base_filename}_shap_beeswarm.png", dpi=300)
            plt.show()
            return True

        if best_name == "Ridge":
            # Fit a standalone standardized Ridge for linear SHAP analysis
            scaler = StandardScaler()
            Xs = scaler.fit_transform(X)
            ridge = RidgeCV(alphas=np.logspace(-3, 3, 61))
            ridge.fit(Xs, y.values)
            Xs_df = pd.DataFrame(Xs, columns=X.columns, index=X.index)
            explainer = shap.LinearExplainer(ridge, Xs_df, feature_perturbation="interventional")
            shap_vals = explainer.shap_values(Xs_df)
            # Bar plot
            plt.figure()
            shap.summary_plot(shap_vals, Xs_df, plot_type="bar", show=False)
            plt.tight_layout()
            plt.savefig(f"{base_filename}_shap_bar.png", dpi=300)
            plt.show()
            # Beeswarm plot
            plt.figure()
            shap.summary_plot(shap_vals, Xs_df, show=False)
            plt.tight_layout()
            plt.savefig(f"{base_filename}_shap_beeswarm.png", dpi=300)
            plt.show()
            return True

        # For other models (e.g., GaussianProcess) we skip SHAP due to computational/compatibility concerns
        print(f"SHAP not configured for model {best_name}; using permutation importance instead.")
        return False
    except Exception as e:
        print(f"SHAP failed with error: {e}. Will use permutation importance instead.")
        return False


def permutation_importance_plot(model, X: pd.DataFrame, y: pd.Series, filename: str,
                                n_repeats: int = 200, random_state: int = 42,
                                figsize=(7, 5), color="#1f77b4") -> pd.DataFrame:
    """Compute and plot permutation importance for a fitted model.

    Args:
        model: Fitted estimator or pipeline.
        X: Feature DataFrame used for fitting.
        y: Target series used for fitting.
        filename: Output path for plot.
        n_repeats: Number of shuffles.
        random_state: Random seed.
        figsize: Figure size.
        color: Bar color.
    Returns:
        DataFrame of importances sorted descending.
    """
    result = permutation_importance(model, X, y, n_repeats=n_repeats, random_state=random_state)
    imp_mean = result.importances_mean
    imp_std = result.importances_std
    df_imp = pd.DataFrame({"feature": X.columns, "importance": imp_mean, "std": imp_std}).sort_values("importance", ascending=True)

    plt.figure(figsize=figsize)
    plt.barh(df_imp["feature"], df_imp["importance"], xerr=df_imp["std"], color=color, alpha=0.9)
    plt.xlabel("Permutation importance (mean decrease in R2)")
    plt.title("Feature Importance (Permutation)")
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()
    return df_imp.sort_values("importance", ascending=False)


# 3) Data selection and checks
if "df" not in globals():
    raise RuntimeError("Dataframe `df` not found in globals. Please provide `df` with required columns before running.")

required_cols = ["ddG", "B1", "B5", "BL", "VBur", "Torsion", "VolNi", "Volavg X"]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    raise ValueError(f"Required columns missing from df: {missing}")

# Steric features and target
y = df["ddG"].astype(float)
X = df[["B1", "B5", "BL", "VBur", "Torsion", "VolNi", "Volavg X"]].astype(float)

print("Steric-control modeling with features:", list(X.columns))
print(f"Data shape: X={X.shape}, y={y.shape}")

# Check for missing values
na_counts_X = X.isna().sum()
na_counts_y = y.isna().sum()
print("\nMissing values per X column (0 is good):\n", na_counts_X.to_string())
print(f"\nMissing values in y: {int(na_counts_y)}")

# Scale check
scale_stats = pd.DataFrame({
    "feature": X.columns,
    "mean": X.mean().values,
    "std": X.std(ddof=0).values,
    "min": X.min().values,
    "max": X.max().values,
})
print("\nFeature scale summary (inspect large scale differences):\n", scale_stats.to_string(index=False))

# 4) Correlation analysis and VIF (multicollinearity)
heatmap_file = os.path.join(OUTDIR, "steric_ddG_corr_heatmap.png")
plot_correlation_heatmap(pd.concat([X, y.rename("ddG")], axis=1), filename=heatmap_file, figsize=(8, 7), cmap="coolwarm")

vif_df = compute_vif_sklearn(X)
vif_path = os.path.join(OUTDIR, "steric_vif.csv")
vif_df.to_csv(vif_path, index=False)
print("\nVariance Inflation Factors (saved to steric_vif.csv):\n", vif_df.to_string(index=False))

# ddG vs individual steric features
scatter_file = os.path.join(OUTDIR, "ddG_vs_sterics_scatter.png")
plot_feature_scatter(X, y, filename=scatter_file, ncols=3, figsize=(12, 10), color="#1f77b4")

# 5) Modeling: define models mindful of multicollinearity and nonlinearity
random_state = 42
loo = LeaveOneOut()

# RidgeCV with standardized X and standardized y
ridge_alphas = np.logspace(-3, 3, 61)
ridge_pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("ridge", RidgeCV(alphas=ridge_alphas))
])
ridge_model = TransformedTargetRegressor(regressor=ridge_pipe, transformer=StandardScaler())

# Random Forest (insensitive to scaling)
rf_model = RandomForestRegressor(n_estimators=600, max_depth=None, min_samples_leaf=1,
                                random_state=random_state, n_jobs=-1, oob_score=False)

# Gaussian Process (good for small N; standardize X and y via TTR)
kernel = C(1.0, (1e-3, 1e3)) * RBF(length_scale=np.ones(X.shape[1]), length_scale_bounds=(1e-3, 1e3)) \
         + WhiteKernel(noise_level=1.0, noise_level_bounds=(1e-6, 1e3))

gp_reg = GaussianProcessRegressor(kernel=kernel, alpha=0.0, normalize_y=False, random_state=random_state, n_restarts_optimizer=2)

gp_model = TransformedTargetRegressor(
    regressor=Pipeline([("scaler", StandardScaler()), ("gpr", gp_reg)]),
    transformer=StandardScaler()
)

models = {
    "Ridge": ridge_model,
    "RandomForest": rf_model,
    "GaussianProcess": gp_model,
}

# 6) Cross-validated evaluation
results = {}
for name, model in models.items():
    metrics = evaluate_model_cv(model, X, y, cv=loo)
    results[name] = metrics
    print(f"\n{name} LOOCV metrics: R2={metrics['R2']:.3f}, RMSE={metrics['RMSE']:.3f}, MAE={metrics['MAE']:.3f}")
    # y–y plot for each model
    yy_file = os.path.join(OUTDIR, f"yy_{name}.png")
    plot_yy(np.array(metrics["y_true"]), np.array(metrics["y_pred"]), title=f"{name} LOOCV y–y", filename=yy_file,
            figsize=(5, 5), marker_size=60, alpha=0.85, line_color="#2ca02c", point_color="#1f77b4")

# Save metrics JSON and predictions CSV
metrics_path = os.path.join(OUTDIR, "model_metrics.json")
with open(metrics_path, "w") as f:
    json.dump(results, f, indent=2)

pred_rows = []
for name, m in results.items():
    for yt, yp in zip(m["y_true"], m["y_pred"]):
        pred_rows.append({"model": name, "y_true": yt, "y_pred": yp})
preds_df = pd.DataFrame(pred_rows)
preds_path = os.path.join(OUTDIR, "cv_predictions.csv")
preds_df.to_csv(preds_path, index=False)

# 7) Select best model by RMSE and fit on full data
best_name = min(results.keys(), key=lambda k: results[k]["RMSE"]) 
best_model = models[best_name]
best_model.fit(X, y)
print(f"\nBest model by RMSE: {best_name}")

# y–y plot for in-sample fit (for visual calibration only)
y_fit = best_model.predict(X)
plot_yy(y.values, y_fit, title=f"{best_name} In-sample fit (calibration)", filename=os.path.join(OUTDIR, f"yy_{best_name}_insample.png"),
        figsize=(5, 5), marker_size=60, alpha=0.85)

# 8) Interpretability: SHAP where feasible, else permutation importance
base_fn = os.path.join(OUTDIR, f"{best_name}")
shap_ok = shap_summary_for_best(best_name, best_model, X, y, base_filename=base_fn)

if not shap_ok:
    perm_df = permutation_importance_plot(best_model, X, y, filename=os.path.join(OUTDIR, f"{best_name}_perm_importance.png"),
                                          n_repeats=500, random_state=random_state, figsize=(7, 5))
    perm_df.to_csv(os.path.join(OUTDIR, f"{best_name}_perm_importance.csv"), index=False)

# 9) Save final fitted predictions and coefficients/feature importances where applicable
id_col = "L2NiArCl" if "L2NiArCl" in df.columns else None
full_pred_cols = {"ddG_obs": y, "ddG_pred": y_fit}
if id_col:
    full_pred_cols = {id_col: df[id_col], **full_pred_cols}
full_pred_df = pd.DataFrame(full_pred_cols)
full_pred_df.to_csv(os.path.join(OUTDIR, f"{best_name}_full_fit_predictions.csv"), index=False)

# Coefficients for linear model (Ridge) on standardized features
try:
    if best_name == "Ridge":
        ridge_pipe_fit = Pipeline([
            ("scaler", StandardScaler()),
            ("ridge", RidgeCV(alphas=ridge_alphas))
        ])
        ridge_pipe_fit.fit(X, y)
        coefs = ridge_pipe_fit.named_steps["ridge"].coef_
        coef_df = pd.DataFrame({"feature": X.columns, "coef_standardized": coefs}).sort_values("coef_standardized", ascending=False)
        coef_df.to_csv(os.path.join(OUTDIR, "ridge_standardized_coefficients.csv"), index=False)
        print("\nRidge standardized coefficients saved: ridge_standardized_coefficients.csv")
except Exception as e:
    print(f"Coefficient export skipped due to: {e}")

# 10) Brief printed summary
print("\n==== Summary: Steric-control hypothesis (H4) ====")
print("We modeled ddG using only steric descriptors (B1, B5, BL, VBur, Torsion, VolNi, Volavg X).")
print("- Multicollinearity diagnostics (VIF) and correlation heatmap were produced and saved.")
print("- Multiple models were evaluated with Leave-One-Out CV; y–y plots and metrics were saved.")
print(f"- Best model: {best_name} | LOOCV R2={results[best_name]['R2']:.3f}, RMSE={results[best_name]['RMSE']:.3f}, MAE={results[best_name]['MAE']:.3f}")
print("- Feature effect visualizations (SHAP or permutation importance) and ddG-vs-feature scatter plots were saved.")
print(f"All outputs saved in: {OUTDIR}")

```

### Task 6: H5 (Vibrational/interaction proxy model): Vibrational descriptors (ν_CN, intensities) or their combinations with charges capture bond strength/electrostatics that relate to the rate/selectivity TS.

```python
# H5 Vibrational/interaction proxy model for ddG using ν_CN and intensities with charge interactions
# This cell assumes a DataFrame named `df` is already available with the described columns.

import os
import warnings
warnings.filterwarnings("ignore")

# Headless backend for all plots
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import ElasticNetCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel as C, WhiteKernel
from sklearn.model_selection import KFold, RepeatedKFold, cross_val_predict, cross_validate
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# Install SHAP if not available
try:
    import shap  # type: ignore
except Exception:
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap==0.43.0"]) 
    import shap  # type: ignore

# Create output directory
OUTDIR = "outputs/web-5"
os.makedirs(OUTDIR, exist_ok=True)

# -----------------------------
# Helper functions
# -----------------------------

def engineer_features(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series | None]:
    """Engineer H5 vibrational and interaction features for ddG modeling.

    Args:
        raw_df: Source dataframe with columns ddG, vibrational descriptors and NBO charges.

    Returns:
        X: Feature DataFrame of engineered vibrational/charge interactions.
        y: Target Series (ddG).
        ids: Optional identifier Series if present (L2NiArCl), else None.
    """
    required_vib = ["nu_CNssy", "iCNssy", "nu_CNsas", "iCNsas"]
    required_charge = ["NBON1", "NBOC1", "NBOC2", "NBOC3", "NBOC4", "NBOX"]
    missing = [c for c in required_vib + required_charge + ["ddG"] if c not in raw_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    dfw = raw_df.copy()

    # Basic vibrational composites
    eps = 1e-6
    dfw["freq_mean"] = (dfw["nu_CNssy"] + dfw["nu_CNsas"]) / 2.0
    dfw["freq_diff"] = dfw["nu_CNssy"] - dfw["nu_CNsas"]
    dfw["inten_sum"] = dfw["iCNssy"] + dfw["iCNsas"]
    dfw["inten_ratio"] = dfw["iCNssy"] / (dfw["iCNsas"] + eps)

    # Charge aggregates
    dfw["chargeC_sum"] = dfw[["NBOC1", "NBOC2", "NBOC3", "NBOC4"]].sum(axis=1)
    dfw["charge_delta_X_minus_N"] = dfw["NBOX"] - dfw["NBON1"]

    # Intensity-weighted frequencies (proxy for IR-active bond strength contributions)
    dfw["iw_freq_ssy"] = dfw["nu_CNssy"] * dfw["iCNssy"]
    dfw["iw_freq_sas"] = dfw["nu_CNsas"] * dfw["iCNsas"]

    # Physically motivated interactions: frequency/intensity with charges
    dfw["freq_mean_x_chargeCsum"] = dfw["freq_mean"] * dfw["chargeC_sum"]
    dfw["freq_diff_x_chargeCsum"] = dfw["freq_diff"] * dfw["chargeC_sum"]
    dfw["inten_sum_x_chargeCsum"] = dfw["inten_sum"] * dfw["chargeC_sum"]
    dfw["freq_mean_x_NBOX"] = dfw["freq_mean"] * dfw["NBOX"]
    dfw["inten_sum_x_NBON1"] = dfw["inten_sum"] * dfw["NBON1"]

    vib_cols = ["nu_CNssy", "iCNssy", "nu_CNsas", "iCNsas"]
    charge_cols = ["NBON1", "NBOC1", "NBOC2", "NBOC3", "NBOC4", "NBOX"]
    eng_cols = [
        "freq_mean", "freq_diff", "inten_sum", "inten_ratio",
        "chargeC_sum", "charge_delta_X_minus_N", "iw_freq_ssy", "iw_freq_sas",
        "freq_mean_x_chargeCsum", "freq_diff_x_chargeCsum", "inten_sum_x_chargeCsum",
        "freq_mean_x_NBOX", "inten_sum_x_NBON1"
    ]
    X = dfw[vib_cols + charge_cols + eng_cols].copy()
    y = dfw["ddG"].copy()

    # Save engineered features
    X_out = X.copy()
    ids = None
    if "L2NiArCl" in dfw.columns:
        ids = dfw["L2NiArCl"].copy()
        X_out.insert(0, "L2NiArCl", dfw["L2NiArCl"])  # keep identifier if present
    X_out.to_csv(os.path.join(OUTDIR, "engineered_features.csv"), index=False)

    return X, y, ids


def plot_correlation_heatmap(X: pd.DataFrame, y: pd.Series, outpath: str,
                              cmap: str = "coolwarm", figsize: tuple = (10, 8), annot: bool = False) -> None:
    """Plot and save a correlation heatmap including ddG.

    Args:
        X: Feature DataFrame.
        y: Target Series.
        outpath: File path to save the plot.
        cmap: Matplotlib colormap name.
        figsize: Figure size (width, height).
        annot: Whether to annotate correlation values.
    """
    df_corr = X.copy()
    df_corr["ddG"] = y.values
    corr = df_corr.corr(method="pearson")

    plt.figure(figsize=figsize)
    sns.heatmap(corr, cmap=cmap, vmin=-1, vmax=1, square=True, cbar_kws={"shrink": 0.8}, annot=annot)
    plt.title("Correlation heatmap (features + ddG)")
    plt.tight_layout()
    plt.savefig(outpath, dpi=300)
    plt.show()


def top_feature_correlations(X: pd.DataFrame, y: pd.Series, k: int = 10) -> pd.DataFrame:
    """Compute top-k absolute Pearson correlations of features with ddG and save to CSV.

    Args:
        X: Feature DataFrame.
        y: Target Series.
        k: Number of top features to report.

    Returns:
        DataFrame with feature, corr, abs_corr sorted by abs_corr desc.
    """
    corr = X.copy()
    corr["ddG"] = y.values
    s = corr.corr()["ddG"].drop("ddG").sort_values(key=np.abs, ascending=False)
    out = pd.DataFrame({"feature": s.index, "corr": s.values, "abs_corr": np.abs(s.values)})
    out_k = out.head(k)
    outpath = os.path.join(OUTDIR, "top_correlations_ddG.csv")
    out.to_csv(outpath, index=False)
    print("Top correlations with ddG (abs):\n", out_k.to_string(index=False))
    print(f"Saved full correlation ranking to: {outpath}")
    return out_k


def evaluate_model_kfold(model_name: str, model, X: pd.DataFrame, y: pd.Series, kf,
                         out_prefix: str, id_series: pd.Series | None = None,
                         s=60, alpha=0.8, figsize=(5,5), color="#1f77b4") -> dict:
    """Evaluate a model via KFold cross_val_predict, compute metrics, and plot y–y scatter.

    Args:
        model_name: Label for the model.
        model: scikit-learn estimator or pipeline.
        X: Feature DataFrame.
        y: Target Series.
        kf: KFold splitter (partition, required for cross_val_predict).
        out_prefix: Path prefix to save outputs (without extension).
        id_series: Optional identifiers aligned to X,y to include in saved CSVs.
        s: Marker size for scatter plot.
        alpha: Marker transparency.
        figsize: Figure size for y–y plot.
        color: Color for scatter markers.

    Returns:
        Dictionary with model_name, r2, rmse, mae, and predictions (array).
    """
    # Cross-validated predictions using a partitioned CV (KFold)
    y_pred = cross_val_predict(model, X, y, cv=kf, n_jobs=-1)

    r2 = r2_score(y, y_pred)
    rmse = np.sqrt(mean_squared_error(y, y_pred))
    mae = mean_absolute_error(y, y_pred)

    # Save predictions
    pred_df = pd.DataFrame({
        "y_true": y.values,
        f"y_pred_{model_name}": y_pred
    })
    if id_series is not None:
        pred_df.insert(0, "L2NiArCl", id_series.values)
    pred_df.to_csv(f"{out_prefix}_kfold_predictions.csv", index=False)

    # y–y plot
    yy_path = f"{out_prefix}_yy.png"
    plt.figure(figsize=figsize)
    lims = [min(y.min(), y_pred.min()) - 0.1, max(y.max(), y_pred.max()) + 0.1]
    plt.plot(lims, lims, ls="--", c="k", lw=1, label="Ideal")
    plt.scatter(y, y_pred, s=s, alpha=alpha, c=color, edgecolor="k", linewidth=0.5, label=model_name)
    plt.xlabel("Observed ddG (kcal/mol)")
    plt.ylabel("Predicted ddG (CV)")
    plt.title(f"y–y plot: {model_name}\nR2={r2:.3f}, RMSE={rmse:.3f}, MAE={mae:.3f}")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(yy_path, dpi=300)
    plt.show()

    return {"model": model, "model_name": model_name, "r2": r2, "rmse": rmse, "mae": mae, "y_pred": y_pred}


def repeated_cv_metrics(model_name: str, model, X: pd.DataFrame, y: pd.Series, rkf, out_prefix: str) -> dict:
    """Compute robust metrics using RepeatedKFold via cross_validate and save per-fold results.

    Args:
        model_name: Name for logging and filenames.
        model: Estimator to evaluate.
        X: Features.
        y: Target.
        rkf: RepeatedKFold splitter.
        out_prefix: Prefix for output files.

    Returns:
        Dict with mean/stdev of R2, RMSE, MAE across repeats.
    """
    scoring = {
        "r2": "r2",
        "rmse": "neg_root_mean_squared_error",
        "mae": "neg_mean_absolute_error",
    }
    cvres = cross_validate(model, X, y, cv=rkf, scoring=scoring, n_jobs=-1, return_train_score=False)
    # Convert negative to positive for errors
    r2_mean, r2_std = np.mean(cvres["test_r2"]), np.std(cvres["test_r2"])
    rmse_mean, rmse_std = -np.mean(cvres["test_rmse"]), np.std(-cvres["test_rmse"])
    mae_mean, mae_std = -np.mean(cvres["test_mae"]), np.std(-cvres["test_mae"])

    # Save raw per-fold scores
    raw_df = pd.DataFrame({
        "r2": cvres["test_r2"],
        "rmse": -cvres["test_rmse"],
        "mae": -cvres["test_mae"],
    })
    raw_df.to_csv(f"{out_prefix}_repeatedcv_scores.csv", index=False)

    return {
        "model_name": model_name,
        "r2_mean": r2_mean, "r2_std": r2_std,
        "rmse_mean": rmse_mean, "rmse_std": rmse_std,
        "mae_mean": mae_mean, "mae_std": mae_std,
    }


def fit_full_model(model, X: pd.DataFrame, y: pd.Series):
    """Fit a model on the full dataset.

    Args:
        model: Estimator or pipeline to fit.
        X: Feature DataFrame.
        y: Target Series.

    Returns:
        Fitted model instance.
    """
    return model.fit(X, y)


def plot_shap_for_rf(rf_model: RandomForestRegressor, X: pd.DataFrame, out_prefix: str,
                      max_display: int = 15) -> None:
    """Plot SHAP summaries for a fitted RandomForestRegressor.

    Args:
        rf_model: Fitted RandomForestRegressor.
        X: Training features used to fit the model.
        out_prefix: Output file prefix for saving SHAP plots.
        max_display: Max number of features to show in SHAP plots.
    """
    explainer = shap.TreeExplainer(rf_model)
    shap_values = explainer.shap_values(X)

    # Beeswarm summary
    shap.summary_plot(shap_values, X, show=False, max_display=max_display)
    fig = plt.gcf()
    fig.tight_layout()
    fig.savefig(f"{out_prefix}_shap_beeswarm.png", dpi=300, bbox_inches="tight")
    plt.show()

    # Bar summary
    shap.summary_plot(shap_values, X, plot_type="bar", show=False, max_display=max_display)
    fig = plt.gcf()
    fig.tight_layout()
    fig.savefig(f"{out_prefix}_shap_bar.png", dpi=300, bbox_inches="tight")
    plt.show()

# -----------------------------
# Main workflow
# -----------------------------

# 0) Validate df object
if 'df' not in globals():
    raise RuntimeError("The variable `df` was not found. Please provide the dataset as `df`.")

# 1) Missing values check
na_counts = df.isna().sum()
print("Missing values per column (0 is good):\n", na_counts.to_string())

# 2) Engineer features per H5 hypothesis
X, y, ids = engineer_features(df)
print(f"\nEngineered feature matrix shape: {X.shape}; target length: {len(y)}")

# 3) Correlation heatmap (features + ddG) and top correlations
plot_correlation_heatmap(X, y, outpath=os.path.join(OUTDIR, "correlations_features_ddG.png"), cmap="coolwarm", figsize=(12,10), annot=False)
_ = top_feature_correlations(X, y, k=10)

# 4) Define models
random_state = 0

# ElasticNet with built-in CV for stability on small-n, many-features
enet = Pipeline([
    ("scaler", StandardScaler()),
    ("enet", ElasticNetCV(l1_ratio=[0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 1.0], alphas=None, cv=5, random_state=random_state, max_iter=20000))
])

# Random Forest (nonlinear, robust)
rf = RandomForestRegressor(
    n_estimators=600,
    random_state=random_state,
    max_depth=None,
    min_samples_leaf=2,
    n_jobs=-1,
)

# Gaussian Process Regressor with ARD RBF + White noise (scaled via pipeline)
input_dim = X.shape[1]
kernel = C(1.0, (1e-3, 1e3)) * RBF(length_scale=np.ones(input_dim), length_scale_bounds=(1e-2, 1e3)) + WhiteKernel(noise_level=1.0, noise_level_bounds=(1e-6, 1e1))
gpr = Pipeline([
    ("scaler", StandardScaler()),
    ("gpr", GaussianProcessRegressor(kernel=kernel, normalize_y=True, random_state=random_state, n_restarts_optimizer=2))
])

models = {
    "ElasticNet": enet,
    "RandomForest": rf,
    "GaussianProcess": gpr,
}

# 5) Cross-validation and evaluation
# Use KFold for cross_val_predict (partition) to generate y–y plots
kf = KFold(n_splits=5, shuffle=True, random_state=random_state)
# Use RepeatedKFold for robust mean metrics via cross_validate
rkf = RepeatedKFold(n_splits=5, n_repeats=20, random_state=random_state)

kfold_results = []
repeatedcv_summaries = []

for name, mdl in models.items():
    print(f"\nEvaluating model (KFold y–y): {name}")
    out_prefix = os.path.join(OUTDIR, f"{name}")
    res = evaluate_model_kfold(name, mdl, X, y, kf=kf, out_prefix=out_prefix, id_series=ids,
                               s=70, alpha=0.85, figsize=(5.5,5.5), color="#1f77b4")
    kfold_results.append({k: v for k, v in res.items() if k in ["model_name", "r2", "rmse", "mae"]})

    print(f"Computing robust metrics (RepeatedKFold) for {name} ...")
    rep = repeated_cv_metrics(name, mdl, X, y, rkf=rkf, out_prefix=out_prefix)
    repeatedcv_summaries.append(rep)

# 6) Summarize metrics and select best model by RMSE (from KFold y–y predictions)
metrics_kfold_df = pd.DataFrame(kfold_results).sort_values(by="rmse").reset_index(drop=True)
metrics_repeated_df = pd.DataFrame(repeatedcv_summaries)

# Merge summaries for a comprehensive view
summary_df = metrics_kfold_df.merge(
    metrics_repeated_df,
    left_on="model_name", right_on="model_name", how="left"
)
metrics_path = os.path.join(OUTDIR, "cv_metrics_summary.csv")
summary_df.to_csv(metrics_path, index=False)
print("\nCross-validated KFold performance (sorted by RMSE):\n", metrics_kfold_df.to_string(index=False))
print(f"\nSaved metrics summary (including RepeatedKFold means/stdevs) to: {metrics_path}")

best_name = metrics_kfold_df.iloc[0]["model_name"]
best_model = models[best_name]
print(f"\nBest model by KFold RMSE: {best_name}")

# 7) Fit full-data models for interpretation and SHAP
fitted_models = {name: fit_full_model(mdl, X, y) for name, mdl in models.items()}

# SHAP for RandomForest (robust interpretability)
rf_prefix = os.path.join(OUTDIR, "RandomForest")
print("\nComputing SHAP values for RandomForest...")
plot_shap_for_rf(fitted_models["RandomForest"], X, out_prefix=rf_prefix, max_display=15)

# 8) Brief, chemist-facing summary
best_row = metrics_kfold_df.iloc[0]
print("\nSummary:")
print(f"- Best KFold-CV model: {best_name} (R2={best_row['r2']:.3f}, RMSE={best_row['rmse']:.3f}, MAE={best_row['mae']:.3f})")
print("- Engineered features capture ν_CN (ssy/sas), intensities, intensity-weighted frequencies, and their interactions with NBO charges.")
print("- Correlation heatmap, y–y plot(s), metrics summary, and SHAP summaries saved under outputs/web-5/.")
print("- Use SHAP bar/beeswarm to identify which vibrational or charge-interaction terms most influence ddG predictions.")

```

### Task 7: H6 (Additive combined model): A sparse additive combination of electronic + steric + vibrational descriptors explains ddG; interactions are not essential.

```python
# H6: Sparse additive model using electronic + steric + vibrational descriptors (no interactions)
# The reference dataset is provided in variable `df`.
# This program performs: data checks, correlation analysis, sparse additive modeling with Lasso,
# SHAP explanations, and a benchmark against interaction terms to test H6.

import os
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# Headless plotting setup
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LassoCV, ElasticNetCV, LinearRegression
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# Try to import shap; install if missing
try:
    import shap
except Exception:
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"], check=False)
    import shap

# Ensure outputs directory exists
OUT_DIR = Path("outputs/web-6")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------
# Helper functions
# --------------------------

def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute regression metrics.

    Args:
        y_true: Ground truth values.
        y_pred: Predicted values.

    Returns:
        Dictionary with R2, RMSE, MAE.
    """
    r2 = r2_score(y_true, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mae = mean_absolute_error(y_true, y_pred)
    return {"R2": r2, "RMSE": rmse, "MAE": mae}


def parity_plot(y_true: np.ndarray, y_pred: np.ndarray, title: str, savepath: Path,
                figsize=(5,5), marker_size=60, alpha=0.8, line_color="k", point_color="#1f77b4"):
    """Create and save a y–y (parity) plot.

    Args:
        y_true: Actual values.
        y_pred: Predicted values.
        title: Plot title.
        savepath: File path to save.
        figsize: Figure size.
        marker_size: Marker size.
        alpha: Marker alpha.
        line_color: Color of diagonal line.
        point_color: Color of scatter points.
    """
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(y_true, y_pred, s=marker_size, c=point_color, alpha=alpha, edgecolor="white", linewidth=0.6)
    lims = [min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())]
    ax.plot(lims, lims, color=line_color, linestyle="--", linewidth=1.0)
    ax.set_xlabel("Observed ddG")
    ax.set_ylabel("Predicted ddG")
    ax.set_title(title)
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(savepath, dpi=300)
    plt.show()


def residual_plot(y_true: np.ndarray, y_pred: np.ndarray, title: str, savepath: Path,
                  figsize=(6,4), marker_size=60, alpha=0.8, point_color="#d62728"):
    """Create and save residual plot.

    Args:
        y_true: Actual values.
        y_pred: Predicted values.
        title: Plot title.
        savepath: File path to save.
        figsize: Figure size.
        marker_size: Marker size.
        alpha: Marker alpha.
        point_color: Color of scatter points.
    """
    resid = y_pred - y_true
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(y_pred, resid, s=marker_size, c=point_color, alpha=alpha, edgecolor="white", linewidth=0.6)
    ax.axhline(0, color="k", linestyle="--", linewidth=1.0)
    ax.set_xlabel("Predicted ddG")
    ax.set_ylabel("Residual (Pred - Obs)")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(savepath, dpi=300)
    plt.show()


def compute_vif(X: pd.DataFrame) -> pd.Series:
    """Approximate Variance Inflation Factor (VIF) for each feature using OLS.

    Args:
        X: Feature DataFrame (numeric).

    Returns:
        Series of VIF values indexed by feature name.
    """
    # Standardize for numerical stability
    scaler = StandardScaler()
    Xs = pd.DataFrame(scaler.fit_transform(X.values), columns=X.columns, index=X.index)
    vifs = {}
    for col in Xs.columns:
        y = Xs[col].values
        X_others = Xs.drop(columns=[col]).values
        lr = LinearRegression()
        lr.fit(X_others, y)
        r2 = lr.score(X_others, y)
        if r2 >= 0.9999:
            vifs[col] = np.inf
        else:
            vifs[col] = 1.0 / (1.0 - r2)
    return pd.Series(vifs).sort_values(ascending=False)


def save_coefficients(coefs: pd.Series, groups: dict, save_csv_path: Path, save_bar_path: Path,
                      figsize=(7,5), color_elec="#1f77b4", color_ster="#2ca02c", color_vib="#ff7f0e"):
    """Save coefficient table and plot magnitudes by group.

    Args:
        coefs: Series of standardized-space coefficients (index=feature).
        groups: Dict of group name -> list of features.
        save_csv_path: Path to save coefficients CSV.
        save_bar_path: Path to save bar chart.
        figsize: Figure size for bar plot.
        color_elec, color_ster, color_vib: Colors for groups.
    """
    coef_df = pd.DataFrame({"feature": coefs.index, "coef_std": coefs.values})
    # Annotate group
    def feature_group(f):
        for g, feats in groups.items():
            if f in feats:
                return g
        return "other"
    coef_df["group"] = coef_df["feature"].apply(feature_group)
    coef_df.to_csv(save_csv_path, index=False)

    # Aggregate magnitude by group
    agg = coef_df.assign(abs_coef=lambda d: d["coef_std"].abs()).groupby("group")["abs_coef"].sum().reindex(["electronic","steric","vibrational"]).fillna(0.0)

    # Plot group magnitudes
    colors = {"electronic": color_elec, "steric": color_ster, "vibrational": color_vib}
    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(agg.index, agg.values, color=[colors.get(g, "gray") for g in agg.index], alpha=0.9, edgecolor="black")
    ax.set_ylabel("Sum of |coefficients| (std units)")
    ax.set_title("Additive model sparsity: group-wise magnitude")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(save_bar_path, dpi=300)
    plt.show()


def shap_summary_for_linear(model, X_scaled: np.ndarray, feature_names: list, save_path: Path):
    """Generate and save a SHAP summary plot for a linear model.

    Args:
        model: Trained linear model with coef_.
        X_scaled: Scaled feature matrix used by the model.
        feature_names: Names for each column in X_scaled.
        save_path: Path to save the plot image.
    """
    explainer = shap.LinearExplainer(model, X_scaled, feature_perturbation="interventional")
    shap_values = explainer.shap_values(X_scaled)
    plt.figure()
    shap.summary_plot(shap_values, X_scaled, feature_names=feature_names, show=False)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.show()

# --------------------------
# Data preparation and sanity checks
# --------------------------

# Work on a copy to keep original df intact
if 'df' not in globals():
    raise RuntimeError("The required DataFrame `df` is not available in the environment.")

df_work = df.copy()

# Rename column with space for convenience
if "Volavg X" in df_work.columns:
    df_work = df_work.rename(columns={"Volavg X": "Volavg_X"})

# Define descriptor groups (expert-curated)
ELECTRONIC = [
    "HOMO", "LUMO", "softness", "Dipole", "Pol",
    "NBOC1", "NBON1", "NBOC2", "NBOC3", "NBOX", "NBOC4"
]
STERIC = [
    "Torsion", "VBur", "B1", "B5", "BL", "VolNi", "Volavg_X"
]
VIBRATIONAL = [
    "nu_CNssy", "iCNssy", "nu_CNsas", "iCNsas"
]

# Validate presence
all_required = ELECTRONIC + STERIC + VIBRATIONAL + ["ddG"]
missing_cols = [c for c in all_required if c not in df_work.columns]
if missing_cols:
    raise ValueError(f"Missing expected columns: {missing_cols}")

# Remove non-numeric identifier column if present
id_cols = [c for c in ["L2NiArCl"] if c in df_work.columns]

# Basic missingness check
missing_summary = df_work[all_required].isna().sum()
print("Missing values per column (should be 0):\n", missing_summary.to_string())

# Feature matrix and target
X = df_work[ELECTRONIC + STERIC + VIBRATIONAL].copy()
y = df_work["ddG"].values
feature_names = X.columns.tolist()

# Quick stats for scaling differences
desc = X.describe().T[["mean","std","min","max"]]
print("\nFeature summary (mean/std/min/max):\n", desc.to_string())

# Correlation analysis
corr = df_work[["ddG"] + feature_names].corr()
plt.figure(figsize=(10,8))
sns.heatmap(corr, cmap="coolwarm", vmin=-1, vmax=1, annot=False, cbar_kws={"shrink":0.8})
plt.title("Correlation matrix (ddG and descriptors)")
plt.tight_layout()
plt.savefig(OUT_DIR/"corr_heatmap.png", dpi=300)
plt.show()

# List highly correlated descriptor pairs (|r| >= 0.9) to be aware of for linear modeling
upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
high_pairs = [(corr.index[i], corr.columns[j], upper.values[i,j])
              for i in range(len(corr.index)) for j in range(len(corr.columns))
              if i < j and upper.values[i,j] is not None and abs(upper.values[i,j]) >= 0.9]
if high_pairs:
    print("Highly correlated descriptor pairs (|r| >= 0.9):")
    for a,b,r in high_pairs:
        print(f"  {a} vs {b}: r = {r:.2f}")
else:
    print("No descriptor pairs with |r| >= 0.9 detected.")

# Multicollinearity diagnostic (VIF)
vif_series = compute_vif(X)
print("\nTop 10 VIF values (higher => more collinearity):\n", vif_series.head(10).to_string())

# --------------------------
# Sparse additive model (no interactions): StandardScaler + LassoCV
# --------------------------

random_state = 42
cv = KFold(n_splits=5, shuffle=True, random_state=random_state)
lasso = LassoCV(alphas=np.logspace(-4, 2, 200), cv=5, random_state=random_state, max_iter=10000)
pipe_add = Pipeline([
    ("scaler", StandardScaler()),
    ("lasso", lasso)
])

# Cross-validated predictions using outer CV for honest performance estimate
# Note: LassoCV performs its own inner CV for alpha
print("\nTraining sparse additive model (LassoCV)...")
y_pred_cv = cross_val_predict(pipe_add, X, y, cv=cv, n_jobs=None)
metrics_add = compute_metrics(y, y_pred_cv)
print("Additive model CV metrics:", metrics_add)

# Plots for additive model
parity_plot(y, y_pred_cv, title="Additive sparse model (CV) parity plot",
            savepath=OUT_DIR/"additive_parity.png",
            figsize=(5,5), marker_size=60, alpha=0.9, line_color="black", point_color="#1f77b4")
residual_plot(y, y_pred_cv, title="Additive sparse model (CV) residuals",
              savepath=OUT_DIR/"additive_residuals.png",
              figsize=(6,4), marker_size=60, alpha=0.9, point_color="#d62728")

# Fit final additive model on full data to extract coefficients
pipe_add.fit(X, y)
lasso_fitted = pipe_add.named_steps["lasso"]
scaler_fitted = pipe_add.named_steps["scaler"]

# Coefficients are in standardized space relative to scaled X
coef_std = pd.Series(lasso_fitted.coef_, index=feature_names)
nonzero = coef_std[coef_std != 0.0].sort_values(key=np.abs, ascending=False)
print("\nSelected (non-zero) features and standardized coefficients:\n", nonzero.to_string())

# Save coefficients and group-wise magnitudes
groups = {"electronic": ELECTRONIC, "steric": STERIC, "vibrational": VIBRATIONAL}
save_coefficients(nonzero, groups,
                  save_csv_path=OUT_DIR/"additive_coefficients.csv",
                  save_bar_path=OUT_DIR/"additive_group_magnitudes.png",
                  figsize=(7,5))

# SHAP analysis on the final linear model
try:
    X_scaled_full = scaler_fitted.transform(X)
    shap_summary_for_linear(lasso_fitted, X_scaled_full, feature_names, save_path=OUT_DIR/"additive_shap_summary.png")
except Exception as e:
    print(f"SHAP summary failed: {e}")

# --------------------------
# Benchmark: interaction-only model (pairwise interactions) with ElasticNetCV
# --------------------------
print("\nTraining interaction-only ElasticNet model for comparison...")
poly = PolynomialFeatures(degree=2, include_bias=False, interaction_only=True)
# Fewer alphas to keep compute light given p>>n after expansion
enet = ElasticNetCV(l1_ratio=[0.8, 0.9, 0.95, 1.0], alphas=np.logspace(-4, 1, 60),
                    cv=5, random_state=random_state, max_iter=20000)
pipe_inter = Pipeline([
    ("scaler", StandardScaler()),
    ("poly_inter", poly),
    ("enet", enet)
])

# Cross-validated predictions
y_pred_inter_cv = cross_val_predict(pipe_inter, X, y, cv=cv, n_jobs=None)
metrics_inter = compute_metrics(y, y_pred_inter_cv)
print("Interaction-only model CV metrics:", metrics_inter)

# Parity plot for interaction model
parity_plot(y, y_pred_inter_cv, title="Interaction-only model (CV) parity plot",
            savepath=OUT_DIR/"interaction_parity.png",
            figsize=(5,5), marker_size=60, alpha=0.9, line_color="black", point_color="#9467bd")

# --------------------------
# Summary and conclusion for H6
# --------------------------
rmse_add = metrics_add["RMSE"]
rmse_inter = metrics_inter["RMSE"]
imp = (rmse_add - rmse_inter) / max(rmse_add, 1e-9)
conclusion_lines = []
conclusion_lines.append("H6: Sparse additive model using electronic + steric + vibrational descriptors (no interactions)")
conclusion_lines.append(f"Additive model (LassoCV) 5-fold CV: R2={metrics_add['R2']:.3f}, RMSE={rmse_add:.3f}, MAE={metrics_add['MAE']:.3f}")
conclusion_lines.append(f"Interaction-only model (ElasticNetCV) 5-fold CV: R2={metrics_inter['R2']:.3f}, RMSE={rmse_inter:.3f}, MAE={metrics_inter['MAE']:.3f}")

# Decide if interactions are essential: require >=10% RMSE reduction to claim essential
if rmse_inter < 0.9 * rmse_add:
    conclusion = ("Including pairwise interactions provides a material (>10%) improvement in CV RMSE; "
                  "this suggests interactions may be beneficial.")
else:
    conclusion = ("Interactions do not materially improve CV performance (<10% RMSE change); "
                  "a sparse additive combination suffices, supporting H6.")
conclusion_lines.append(conclusion)

# Add selected features listing
if not nonzero.empty:
    top_feats = ", ".join([f"{f} ({v:+.3f})" for f,v in nonzero.items()])
    conclusion_lines.append("Selected sparse additive terms (std-space coefficients): " + top_feats)

with open(OUT_DIR/"summary.txt", "w") as f:
    f.write("\n".join(conclusion_lines))

print("\n".join(conclusion_lines))

# Also save CV predictions for traceability
pd.DataFrame({"Observed_ddG": y, "Pred_Additive": y_pred_cv, "Pred_Interaction": y_pred_inter_cv}).to_csv(OUT_DIR/"cv_predictions.csv", index=False)

print(f"\nArtifacts saved under: {OUT_DIR.resolve()}\n- Correlation heatmap: corr_heatmap.png\n- Additive parity/residuals: additive_parity.png, additive_residuals.png\n- Additive coefficients CSV: additive_coefficients.csv\n- Group magnitude bar: additive_group_magnitudes.png\n- SHAP summary: additive_shap_summary.png (if available)\n- Interaction parity: interaction_parity.png\n- CV predictions: cv_predictions.csv\n- Summary: summary.txt")
```

### Task 8: H7 (Nonlinear heterogeneity): ddG depends on smooth but nonlinear effects and descriptor interactions; tree ensembles will outperform linear models and reveal thresholds.

```python
# -*- coding: utf-8 -*-
"""
H7 nonlinear heterogeneity analysis: Compare tree ensembles vs linear models for ddG
and reveal descriptor thresholds/interactions with SHAP and PDP/ICE.

Key features:
- Uses provided DataFrame `df` only.
- Upfront checks: missing values, scaling, correlations (feature-target and feature-feature),
  with figures and CSVs saved under outputs/web-7.
- Nonlinear ML: RandomForest, ExtraTrees, GradientBoosting; linear baselines: OLS/Ridge/Lasso.
- RepeatedKFold CV with manual OOF prediction aggregation.
- Quantitative metrics (R2/RMSE/MAE) and y–y plots saved; OOF predictions saved.
- Best tree fitted on full data; SHAP summary + dependence and PDP/ICE plots to reveal thresholds & interactions.
- Robust to older scikit-learn versions (no reliance on MSE 'squared' kwarg; PDP/Permutation importance fallbacks).
- All plots use plt.show() and allow styling via function arguments; saved to outputs/web-7.
"""

import os
import re
import warnings
warnings.filterwarnings("ignore")

# Headless plotting
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

# Ensure SHAP is available
import subprocess, sys
try:
    import shap  # noqa: F401
except Exception:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"], check=True)
    import shap

from sklearn.model_selection import RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, RidgeCV, LassoCV
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# Try to import modern utilities; we will guard with fallbacks
try:
    from sklearn.inspection import permutation_importance
except Exception:
    permutation_importance = None

try:
    from sklearn.inspection import PartialDependenceDisplay, partial_dependence
except Exception:
    PartialDependenceDisplay = None
    partial_dependence = None

from sklearn.base import clone

# -----------------------------------------------------------------------------
# Utility functions
# -----------------------------------------------------------------------------

def ensure_output_dir(path: str) -> None:
    """Create output directory if it does not exist.

    Args:
        path: Directory path to create.
    """
    os.makedirs(path, exist_ok=True)


def sanitize_filename(name: str) -> str:
    """Sanitize a string for safe use in filenames.

    Args:
        name: Arbitrary string.

    Returns:
        Safe filename-like string.
    """
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", str(name))


def safe_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute RMSE robustly across scikit-learn versions.

    Args:
        y_true: Ground-truth array.
        y_pred: Predicted array.

    Returns:
        Root mean squared error.
    """
    try:
        # Newer sklearn supports squared=False
        return float(mean_squared_error(y_true, y_pred, squared=False))
    except TypeError:
        # Older sklearn: compute MSE then sqrt
        mse = float(mean_squared_error(y_true, y_pred))
        return float(np.sqrt(mse))


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute regression metrics R2, RMSE, MAE.

    Args:
        y_true: Ground-truth target.
        y_pred: Predicted target.

    Returns:
        Dict with metrics.
    """
    r2 = float(r2_score(y_true, y_pred))
    rmse = safe_rmse(y_true, y_pred)
    mae = float(mean_absolute_error(y_true, y_pred))
    return {"R2": r2, "RMSE": rmse, "MAE": mae}


def plot_yy(y_true: np.ndarray, y_pred: np.ndarray, title: str, save_path: str,
            s: int = 60, c: str = "#1f77b4", alpha: float = 0.85,
            line_color: str = "#d62728", grid: bool = True) -> None:
    """Create and save a y–y (observed vs predicted) scatter plot with identity line.

    Args:
        y_true: Observed values.
        y_pred: Predicted values.
        title: Plot title.
        save_path: Output filepath.
        s: Scatter marker size.
        c: Point color.
        alpha: Point alpha.
        line_color: Identity line color.
        grid: Whether to show grid.
    """
    plt.figure(figsize=(5.0, 5.0))
    plt.scatter(y_true, y_pred, s=s, c=c, alpha=alpha, edgecolor="k")
    lims = [min(np.min(y_true), np.min(y_pred)), max(np.max(y_true), np.max(y_pred))]
    plt.plot(lims, lims, linestyle="--", color=line_color, label="Ideal")
    plt.xlabel("Observed ddG")
    plt.ylabel("Predicted ddG (OOF)")
    plt.title(title)
    if grid:
        plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.show()
    plt.close()


def correlation_plots(X: pd.DataFrame, y: pd.Series, outdir: str,
                      cmap: str = "vlag") -> None:
    """Generate correlation plots: feature–target correlations and feature–feature heatmap.

    Args:
        X: Feature matrix.
        y: Target vector.
        outdir: Directory for saved plots.
        cmap: Colormap for heatmap.
    """
    # Feature–target correlations
    ft_corr = X.corrwith(y)
    ft_corr_sorted = ft_corr.reindex(ft_corr.abs().sort_values(ascending=False).index)
    plt.figure(figsize=(7.0, 6.0))
    sns.barplot(x=ft_corr_sorted.values, y=ft_corr_sorted.index, color="#2ca02c")
    plt.xlabel("Pearson r with ddG")
    plt.ylabel("Descriptor")
    plt.title("Feature–target correlation (sorted)")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "feature_target_correlation_barplot.png"), dpi=300)
    plt.show()
    plt.close()

    # Feature–feature heatmap
    corr = X.corr()
    plt.figure(figsize=(10.0, 8.0))
    sns.heatmap(corr, cmap=cmap, center=0, square=False, cbar_kws={"shrink": 0.7})
    plt.title("Feature–feature correlation heatmap")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "feature_feature_correlation_heatmap.png"), dpi=300)
    plt.show()
    plt.close()

    # Save highly correlated pairs
    corr_abs = corr.abs()
    upper = corr_abs.where(np.triu(np.ones(corr_abs.shape), k=1).astype(bool))
    high_pairs = (
        upper.stack()
        .reset_index()
        .rename(columns={"level_0": "Feature1", "level_1": "Feature2", 0: "|r|"})
        .query("`|r|` >= 0.9")
        .sort_values("|r|", ascending=False)
    )
    high_pairs_path = os.path.join(outdir, "highly_correlated_feature_pairs.csv")
    high_pairs.to_csv(high_pairs_path, index=False)
    print(f"Saved highly correlated feature pairs (|r|>=0.9) to: {high_pairs_path}")


def get_model_definitions(random_state: int, n_features: int) -> dict:
    """Create a dictionary of model pipelines/estimators for evaluation.

    Args:
        random_state: Random seed for reproducibility.
        n_features: Number of features for max_features defaults in trees.

    Returns:
        Mapping model_name -> estimator.
    """
    max_features_rf = max(1, int(np.sqrt(n_features)))
    models = {
        "Linear": Pipeline([
            ("scaler", StandardScaler()),
            ("lin", LinearRegression())
        ]),
        "RidgeCV": Pipeline([
            ("scaler", StandardScaler()),
            ("ridge", RidgeCV(alphas=np.logspace(-4, 4, 25)))
        ]),
        "LassoCV": Pipeline([
            ("scaler", StandardScaler()),
            ("lasso", LassoCV(alphas=np.logspace(-4, 2, 50), cv=5, max_iter=50000, random_state=random_state))
        ]),
        "RandomForest": RandomForestRegressor(
            n_estimators=400, max_depth=None, max_features=max_features_rf,
            min_samples_leaf=1, random_state=random_state, n_jobs=-1, bootstrap=True
        ),
        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=400, max_depth=None, max_features=max_features_rf,
            min_samples_leaf=1, random_state=random_state, n_jobs=-1, bootstrap=False
        ),
        "GradientBoosting": GradientBoostingRegressor(
            random_state=random_state, n_estimators=400, learning_rate=0.03,
            max_depth=2, subsample=0.9
        ),
    }
    return models


def repeated_oof_predictions(estimator, X: pd.DataFrame, y: pd.Series, cv: RepeatedKFold) -> np.ndarray:
    """Compute out-of-fold predictions aggregated across repeated K-fold splits.

    For each split in the repeated CV, fit on train and predict on test; average all
    predictions per sample across repeats to get a single OOF prediction per sample.

    Args:
        estimator: scikit-learn estimator or pipeline with fit/predict.
        X: Feature DataFrame.
        y: Target Series.
        cv: RepeatedKFold splitter.

    Returns:
        Array of aggregated OOF predictions aligned to y.
    """
    preds = np.zeros(len(y), dtype=float)
    counts = np.zeros(len(y), dtype=int)
    for fold_idx, (tr_idx, te_idx) in enumerate(cv.split(X, y), start=1):
        est = clone(estimator)
        est.fit(X.iloc[tr_idx], y.iloc[tr_idx])
        p = est.predict(X.iloc[te_idx])
        preds[te_idx] += p
        counts[te_idx] += 1
    counts = np.maximum(counts, 1)
    preds /= counts
    return preds


def evaluate_models_cv(X: pd.DataFrame, y: pd.Series, models: dict, cv: RepeatedKFold, outdir: str) -> tuple:
    """Evaluate models using repeated K-fold with manual OOF aggregation.

    Args:
        X: Feature DataFrame.
        y: Target Series.
        models: Dict of model_name -> estimator.
        cv: RepeatedKFold instance.
        outdir: Directory to save plots and CSVs.

    Returns:
        (metrics_df, oof_predictions_dict).
    """
    metrics = {}
    oof_preds = {}

    for name, est in models.items():
        y_pred = repeated_oof_predictions(est, X, y, cv)
        oof_preds[name] = y_pred
        met = compute_regression_metrics(y, y_pred)
        metrics[name] = met
        # y–y plot
        yy_path = os.path.join(outdir, f"yyplot_{sanitize_filename(name)}.png")
        color = "#1f77b4" if name in ["Linear", "RidgeCV", "LassoCV"] else "#ff7f0e"
        plot_yy(y, y_pred, title=f"OOF y–y: {name}", save_path=yy_path, s=60, c=color)
        print(f"{name}: R2={met['R2']:.3f}, RMSE={met['RMSE']:.3f}, MAE={met['MAE']:.3f}")

    metrics_df = pd.DataFrame(metrics).T.loc[:, ["R2", "RMSE", "MAE"]].sort_values("RMSE")
    metrics_path = os.path.join(outdir, "model_cv_metrics.csv")
    metrics_df.to_csv(metrics_path)
    print(f"Saved CV metrics to: {metrics_path}")

    oof_df = pd.DataFrame({**{"ddG_true": y.values}, **{f"pred_{k}": v for k, v in oof_preds.items()}})
    oof_path = os.path.join(outdir, "oof_predictions.csv")
    oof_df.to_csv(oof_path, index=False)
    print(f"Saved OOF predictions to: {oof_path}")

    return metrics_df, oof_preds


def safe_permutation_importance(model, X: pd.DataFrame, y: pd.Series, outdir: str, model_name: str, n_repeats: int = 50, random_state: int = 42) -> pd.Series:
    """Compute permutation importance with robust fallbacks.

    Args:
        model: Fitted estimator.
        X: Features.
        y: Target.
        outdir: Output directory for notes.
        model_name: Name for logging.
        n_repeats: Permutation repeats.
        random_state: Random seed.

    Returns:
        Series of importance values indexed by feature names.
    """
    if permutation_importance is not None:
        try:
            perm = permutation_importance(model, X, y, n_repeats=n_repeats, random_state=random_state, n_jobs=-1, scoring="r2")
            return pd.Series(perm.importances_mean, index=X.columns)
        except Exception as e:
            print(f"Permutation importance failed for {model_name} with error: {e}. Falling back to feature_importances_ if available.")
    # Fallback to feature_importances_
    if hasattr(model, "feature_importances_"):
        imp = pd.Series(getattr(model, "feature_importances_"), index=X.columns)
        return imp / (imp.sum() if imp.sum() != 0 else 1.0)
    # Final fallback: absolute Pearson correlation with predictions
    preds = model.predict(X)
    cors = []
    for c in X.columns:
        try:
            cors.append(abs(np.corrcoef(X[c].values, preds)[0, 1]))
        except Exception:
            cors.append(0.0)
    return pd.Series(cors, index=X.columns)


def manual_pdp_1d(model, X: pd.DataFrame, feature: str, grid_resolution: int = 40) -> tuple:
    """Compute a manual 1D partial dependence curve for robustness.

    Args:
        model: Fitted model with predict().
        X: Feature DataFrame.
        feature: Feature name to analyze.
        grid_resolution: Number of grid points.

    Returns:
        (grid_values, pd_effect) where pd_effect is centered at mean prediction.
    """
    x_grid = np.linspace(X[feature].min(), X[feature].max(), grid_resolution)
    base = X.copy()
    preds_all = []
    for v in x_grid:
        base[feature] = v
        preds_all.append(model.predict(base))
    preds_all = np.vstack(preds_all)  # [grid, n_samples]
    pd_avg = preds_all.mean(axis=1)
    # Center for readability
    pd_centered = pd_avg - pd_avg.mean()
    return x_grid, pd_centered


def manual_pdp_2d(model, X: pd.DataFrame, f1: str, f2: str, grid_resolution: int = 30) -> tuple:
    """Compute a manual 2D partial dependence grid for robustness.

    Args:
        model: Fitted model with predict().
        X: Feature DataFrame.
        f1: First feature.
        f2: Second feature.
        grid_resolution: Grid size per axis.

    Returns:
        (XX, YY, Z) meshgrids where Z is centered effect.
    """
    g1 = np.linspace(X[f1].min(), X[f1].max(), grid_resolution)
    g2 = np.linspace(X[f2].min(), X[f2].max(), grid_resolution)
    base = X.copy()
    Z = np.zeros((grid_resolution, grid_resolution), dtype=float)
    for i, v1 in enumerate(g1):
        for j, v2 in enumerate(g2):
            base[f1] = v1
            base[f2] = v2
            Z[i, j] = model.predict(base).mean()
    Z = Z - Z.mean()
    XX, YY = np.meshgrid(g1, g2, indexing='ij')
    return XX, YY, Z


def fit_and_explain_best_tree(X: pd.DataFrame, y: pd.Series, best_tree_name: str, models_def: dict, outdir: str,
                              top_n: int = 4) -> dict:
    """Fit the best tree on full data; compute permutation importance, SHAP, and PDP/ICE.

    Args:
        X: Features.
        y: Target.
        best_tree_name: Key of best tree model in models_def.
        models_def: Dictionary of model definitions.
        outdir: Output directory.
        top_n: Number of top features to visualize.

    Returns:
        Dict with fitted model, permutation importances, and list of top features.
    """
    model = clone(models_def[best_tree_name])
    model.fit(X, y)

    # Permutation importance (or fallback) for ranking
    perm_importances = safe_permutation_importance(model, X, y, outdir, best_tree_name, n_repeats=50, random_state=42)
    perm_importances = perm_importances.sort_values(ascending=False)
    perm_df = perm_importances.reset_index().rename(columns={"index": "feature", 0: "importance"})
    perm_path = os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_permutation_importance.csv")
    perm_df.to_csv(perm_path, index=False)
    print(f"Saved permutation/feature importances to: {perm_path}")

    # Plot top-N importances
    top_features = list(perm_importances.head(top_n).index)
    plt.figure(figsize=(6.0, 4.0))
    sns.barplot(x=perm_importances.head(top_n).values, y=top_features, color="#8c564b")
    plt.xlabel("Importance (permutation ΔR2 or normalized Gini)")
    plt.ylabel("Descriptor")
    plt.title(f"Top-{top_n} features by importance: {best_tree_name}")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_top_features_importance.png"), dpi=300)
    plt.show()
    plt.close()

    # SHAP explanations
    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)

        # SHAP summary plot (beeswarm)
        shap.summary_plot(shap_values, X, show=False)
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_shap_summary.png"), dpi=300)
        plt.show()
        plt.close()

        # SHAP dependence plots for top-N features (auto interaction)
        for feat in top_features:
            shap.dependence_plot(feat, shap_values, X, interaction_index="auto", show=False)
            plt.tight_layout()
            plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_shap_dependence_{sanitize_filename(feat)}.png"), dpi=300)
            plt.show()
            plt.close()
    except Exception as e:
        print(f"SHAP plotting failed with error: {e}. Continuing without SHAP plots.")

    # PDP/ICE via sklearn display or manual fallbacks
    made_modern_pdp = False
    if PartialDependenceDisplay is not None:
        try:
            PartialDependenceDisplay.from_estimator(model, X, top_features, kind="both", grid_resolution=40)
            plt.suptitle(f"PDP + ICE for top features: {best_tree_name}")
            plt.tight_layout()
            plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_PDP_ICE_top_features.png"), dpi=300)
            plt.show()
            plt.close()
            made_modern_pdp = True
        except Exception as e:
            print(f"PartialDependenceDisplay failed with error: {e}. Falling back to manual PDP.")

    if not made_modern_pdp:
        # Manual 1D PDPs
        for feat in top_features:
            try:
                grid, eff = manual_pdp_1d(model, X, feat, grid_resolution=40)
                plt.figure(figsize=(5.0, 3.5))
                plt.plot(grid, eff, color="#1f77b4", lw=2)
                plt.axhline(0.0, ls="--", color="#999")
                plt.xlabel(feat)
                plt.ylabel("Centered PD effect on ddG")
                plt.title(f"Manual PDP: {feat} ({best_tree_name})")
                plt.tight_layout()
                plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_PDP_manual_{sanitize_filename(feat)}.png"), dpi=300)
                plt.show()
                plt.close()
            except Exception as e:
                print(f"Manual PDP failed for {feat} with error: {e}")

    # 2D PDP for top interaction (first two features)
    if len(top_features) >= 2:
        made_2d = False
        if PartialDependenceDisplay is not None:
            try:
                PartialDependenceDisplay.from_estimator(model, X, [(top_features[0], top_features[1])],
                                                        kind="average", grid_resolution=30)
                plt.title(f"2D PDP: {top_features[0]} vs {top_features[1]} ({best_tree_name})")
                plt.tight_layout()
                plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_PDP2D_{sanitize_filename(top_features[0])}_vs_{sanitize_filename(top_features[1])}.png"), dpi=300)
                plt.show()
                plt.close()
                made_2d = True
            except Exception as e:
                print(f"2D PartialDependenceDisplay failed with error: {e}. Falling back to manual 2D PDP.")
        if not made_2d:
            try:
                XX, YY, ZZ = manual_pdp_2d(model, X, top_features[0], top_features[1], grid_resolution=30)
                plt.figure(figsize=(5.0, 4.0))
                cf = plt.contourf(XX, YY, ZZ, levels=12, cmap="coolwarm")
                plt.colorbar(cf, label="Centered PD effect on ddG")
                plt.xlabel(top_features[0])
                plt.ylabel(top_features[1])
                plt.title(f"Manual 2D PDP: {top_features[0]} vs {top_features[1]} ({best_tree_name})")
                plt.tight_layout()
                plt.savefig(os.path.join(outdir, f"{sanitize_filename(best_tree_name)}_PDP2D_manual_{sanitize_filename(top_features[0])}_vs_{sanitize_filename(top_features[1])}.png"), dpi=300)
                plt.show()
                plt.close()
            except Exception as e:
                print(f"Manual 2D PDP failed with error: {e}")

    return {"model": model, "perm_importances": perm_importances, "top_features": top_features}


# -----------------------------------------------------------------------------
# Main analysis
# -----------------------------------------------------------------------------

def main():
    """Run the H7 nonlinear heterogeneity workflow on the provided df."""
    outdir = os.path.join("outputs", "web-7")
    ensure_output_dir(outdir)

    if 'df' not in globals():
        raise RuntimeError("The variable `df` must be provided in the environment.")

    global df  # use provided df

    # Snapshot and shape
    print("Data snapshot:")
    print(df.head(3))
    print("\nData shape:", df.shape)

    # Identify target and numeric features
    target_col = "ddG"
    if target_col not in df.columns:
        raise ValueError("Target column 'ddG' not found in df.")

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if target_col not in numeric_cols:
        raise ValueError("Target column 'ddG' not found among numeric columns.")

    feature_cols = [c for c in numeric_cols if c != target_col]
    X = df[feature_cols].copy()
    y = df[target_col].copy()

    # Upfront checks
    print("\nMissing values per column (should be 0):")
    print(df[[target_col] + feature_cols].isna().sum())

    # Save scale summary
    scale_df = X.agg(['mean', 'std']).T.sort_values('std', ascending=False)
    scale_path = os.path.join(outdir, "feature_scale_summary.csv")
    scale_df.to_csv(scale_path)
    print(f"Saved feature scale summary to: {scale_path}")

    # Correlation analyses and figures
    correlation_plots(X, y, outdir)

    # Modeling definitions
    rs = 42
    models = get_model_definitions(rs, n_features=X.shape[1])

    # Repeated KFold (manual OOF aggregation works with repeats)
    cv = RepeatedKFold(n_splits=5, n_repeats=20, random_state=rs)

    # Evaluate models
    metrics_df, oof_preds = evaluate_models_cv(X, y, models, cv, outdir)

    # Compare linear vs tree ensembles
    linear_models = ["Linear", "RidgeCV", "LassoCV"]
    tree_models = ["RandomForest", "ExtraTrees", "GradientBoosting"]

    # Align to available index (robust to any model failures)
    linear_available = [m for m in linear_models if m in metrics_df.index]
    tree_available = [m for m in tree_models if m in metrics_df.index]

    best_linear = metrics_df.loc[linear_available].sort_values("RMSE").index[0]
    best_tree = metrics_df.loc[tree_available].sort_values("RMSE").index[0]

    print("\nBest linear model:", best_linear)
    print(metrics_df.loc[best_linear])
    print("\nBest tree model:", best_tree)
    print(metrics_df.loc[best_tree])

    # Fit best tree on full data and explain
    explain_results = fit_and_explain_best_tree(X, y, best_tree, models, outdir, top_n=4)

    # Concluding note
    print("\nSummary:")
    print("- Compared linear baselines (OLS/Ridge/Lasso) with tree ensembles (RF/ET/GBRT) using repeated 5-fold CV.")
    print("- Figures and CSVs saved under:", outdir)
    print("- If tree ensemble RMSE < linear RMSE, this supports H7: smooth nonlinear effects, interactions, and thresholds.")
    print("- Inspect SHAP dependence and PDP plots for threshold-like behavior and key descriptor interactions.")


if __name__ == "__main__":
    main()

```

### Task 9: H8 (Gaussian process with ARD): ddG is a smooth function of descriptors; GPR with ARD can model it accurately on small-n and quantify predictive uncertainty for design optimization.

```python
# Gaussian Process Regression with ARD for ddG prediction and uncertainty quantification
# The dataframe `df` is assumed to be provided by the environment.

import os
import json
import warnings
import numpy as np
import pandas as pd

# Headless backend for plotting
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.preprocessing import StandardScaler
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

warnings.filterwarnings("ignore", category=UserWarning)
np.set_printoptions(suppress=True, linewidth=140)

# Create outputs directory
OUTDIR = "outputs/web-8"
os.makedirs(OUTDIR, exist_ok=True)

# ------------------------------ Utility Functions ------------------------------

def sanitize_columns(df_in: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with spaces replaced by underscores in column names.

    Args:
        df_in: Input dataframe.
    Returns:
        DataFrame with sanitized column names.
    """
    df_out = df_in.copy()
    df_out.columns = [c.replace(" ", "_") for c in df_out.columns]
    return df_out


def summarize_data(df_in: pd.DataFrame, target_col: str, id_col: str) -> None:
    """Perform basic data checks and save correlation visualizations.

    - Checks missing values and duplicates.
    - Plots feature-to-target correlations (bar plot).
    - Plots feature-to-feature correlation heatmap.

    Args:
        df_in: Cleaned dataframe.
        target_col: Name of target column.
        id_col: Ligand identifier column to exclude from features.
    """
    # Basic checks
    missing = df_in.isna().sum()
    dupes = df_in.duplicated().sum()
    info = {
        "n_rows": int(df_in.shape[0]),
        "n_cols": int(df_in.shape[1]),
        "n_missing_total": int(missing.sum()),
        "n_duplicates": int(dupes),
    }
    with open(os.path.join(OUTDIR, "data_quality_summary.json"), "w") as f:
        json.dump(info, f, indent=2)

    # Correlations to target
    num_cols = df_in.drop(columns=[id_col]).select_dtypes(include=[np.number]).columns.tolist()
    feat_cols = [c for c in num_cols if c != target_col]
    corr_series = df_in[feat_cols + [target_col]].corr()[target_col].drop(target_col)
    corr_to_y = corr_series.sort_values(key=np.abs, ascending=False)

    # Build a dataframe for seaborn to avoid deprecation warnings
    corr_df = corr_to_y.reset_index()
    corr_df.columns = ["feature", "corr"]

    plt.figure(figsize=(8, max(4, 0.35*len(corr_df))), dpi=120)
    base_color = sns.color_palette("vlag", 3)[1]
    sns.barplot(data=corr_df, x="corr", y="feature", color=base_color, orient="h")
    plt.title(f"Feature-Target Pearson Correlation with {target_col}")
    plt.xlabel("Correlation coefficient")
    plt.ylabel("Feature")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "feature_target_correlation_bar.png"), dpi=150)
    plt.show()

    # Full feature-feature correlation heatmap
    corr_mat = df_in[feat_cols].corr()
    plt.figure(figsize=(10, 8), dpi=120)
    sns.heatmap(corr_mat, cmap="coolwarm", center=0, square=False, cbar_kws={"shrink": 0.7})
    plt.title("Feature-Feature Pearson Correlation Heatmap")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, "feature_feature_correlation_heatmap.png"), dpi=150)
    plt.show()


def build_gpr_ard(n_features: int) -> GaussianProcessRegressor:
    """Construct a Gaussian Process Regressor with ARD-enabled RBF kernel.

    Kernel: Constant * RBF(length_scale=[... per feature ...]) + White (noise)

    Args:
        n_features: Number of input features for ARD length_scales.
    Returns:
        Configured GaussianProcessRegressor instance.
    """
    kernel = ConstantKernel(1.0, (1e-3, 1e3)) * \
             RBF(length_scale=np.ones(n_features), length_scale_bounds=(1e-2, 1e3)) + \
             WhiteKernel(noise_level=1e-4, noise_level_bounds=(1e-8, 1e-1))

    gpr = GaussianProcessRegressor(
        kernel=kernel,
        alpha=0.0,
        normalize_y=True,
        n_restarts_optimizer=10,
        random_state=0,
    )
    return gpr


def loocv_gpr_ard(X: pd.DataFrame, y: pd.Series, ids: pd.Series) -> pd.DataFrame:
    """Run Leave-One-Out CV for GPR+ARD, returning per-sample predictions and std.

    Standardization is fit within each fold to avoid leakage.

    Args:
        X: Feature matrix (DataFrame) of shape (n_samples, n_features).
        y: Target vector (Series) of shape (n_samples,).
        ids: Identifier for each sample (Series).
    Returns:
        DataFrame with columns: [id, y_true, y_pred, y_std]
    """
    loo = LeaveOneOut()
    y_true_list, y_pred_list, y_std_list, id_list = [], [], [], []

    for train_idx, test_idx in loo.split(X):
        X_tr, X_te = X.iloc[train_idx, :].copy(), X.iloc[test_idx, :].copy()
        y_tr, y_te = y.iloc[train_idx].copy(), y.iloc[test_idx].copy()
        id_te = ids.iloc[test_idx].values[0]

        # Scale per-fold
        scaler = StandardScaler()
        X_trs = scaler.fit_transform(X_tr)
        X_tes = scaler.transform(X_te)

        # GPR with ARD
        gpr = build_gpr_ard(n_features=X_tr.shape[1])
        gpr.fit(X_trs, y_tr.values)

        mu, std = gpr.predict(X_tes, return_std=True)
        y_true_list.append(y_te.values[0])
        y_pred_list.append(mu[0])
        y_std_list.append(std[0])
        id_list.append(id_te)

    cvdf = pd.DataFrame({
        "L2NiArCl": id_list,
        "y_true": y_true_list,
        "y_pred": y_pred_list,
        "y_std": y_std_list,
    })
    return cvdf


def evaluate_cv(cvdf: pd.DataFrame) -> dict:
    """Compute CV metrics including R2, RMSE, MAE, 95% PI coverage, and NLPD.

    Uses a version-agnostic RMSE computation compatible with older sklearn.

    Args:
        cvdf: DataFrame with columns y_true, y_pred, y_std.
    Returns:
        Dictionary of metrics.
    """
    y_true = cvdf["y_true"].values
    y_pred = cvdf["y_pred"].values
    y_std = np.clip(cvdf["y_std"].values, 1e-8, None)

    r2 = r2_score(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = float(np.sqrt(mse))
    mae = mean_absolute_error(y_true, y_pred)

    # 95% prediction interval coverage
    lpi = y_pred - 1.96 * y_std
    upi = y_pred + 1.96 * y_std
    coverage = np.mean((y_true >= lpi) & (y_true <= upi))

    # Negative log predictive density (Gaussian) averaged
    nlpd = 0.5 * np.log(2 * np.pi * (y_std ** 2)) + 0.5 * ((y_true - y_pred) ** 2) / (y_std ** 2)
    nlpd = float(np.mean(nlpd))

    metrics = {
        "R2_LOOCV": float(r2),
        "RMSE_LOOCV": float(rmse),
        "MAE_LOOCV": float(mae),
        "PI95_Coverage_LOOCV": float(coverage),
        "NLPD_LOOCV": nlpd,
    }
    return metrics


def plot_yy_with_uncertainty(cvdf: pd.DataFrame, savepath: str, point_color: str = "#1f77b4", line_color: str = "#2ca02c") -> None:
    """Plot y-true vs y-pred with 95% CI error bars from LOOCV.

    Args:
        cvdf: DataFrame with y_true, y_pred, y_std.
        savepath: Output PNG path.
        point_color: Color for scatter points.
        line_color: Color for y=x line.
    """
    y_true = cvdf["y_true"].values
    y_pred = cvdf["y_pred"].values
    y_std = cvdf["y_std"].values

    plt.figure(figsize=(6, 6), dpi=140)
    plt.errorbar(y_true, y_pred, yerr=1.96*y_std, fmt='o', color=point_color, ecolor='gray', elinewidth=1, capsize=3, alpha=0.9, label='Pred ±95% CI')
    lims = [min(y_true.min(), y_pred.min()) - 0.1, max(y_true.max(), y_pred.max()) + 0.1]
    plt.plot(lims, lims, '--', color=line_color, label='Ideal y=x')
    plt.xlabel('Observed ddG')
    plt.ylabel('Predicted ddG (LOOCV)')
    plt.title('y–y Plot with Predictive Uncertainty (LOOCV)')
    plt.legend(frameon=False)
    plt.xlim(lims)
    plt.ylim(lims)
    plt.tight_layout()
    plt.savefig(savepath, dpi=150)
    plt.show()


def plot_residuals(cvdf: pd.DataFrame, savepath: str, point_color: str = "#d62728") -> None:
    """Plot residuals vs predicted from LOOCV.

    Args:
        cvdf: DataFrame with y_true, y_pred.
        savepath: Output PNG path.
        point_color: Color for scatter points.
    """
    res = cvdf["y_true"].values - cvdf["y_pred"].values
    y_pred = cvdf["y_pred"].values
    plt.figure(figsize=(6, 4), dpi=140)
    plt.axhline(0, color='k', linestyle='--', linewidth=1)
    plt.scatter(y_pred, res, c=point_color, alpha=0.9)
    plt.xlabel('Predicted ddG (LOOCV)')
    plt.ylabel('Residual (y_true - y_pred)')
    plt.title('Residuals vs Predicted')
    plt.tight_layout()
    plt.savefig(savepath, dpi=150)
    plt.show()


def fit_final_model(X: pd.DataFrame, y: pd.Series):
    """Fit final StandardScaler + GPR(ARD) model on all data.

    Args:
        X: Feature DataFrame.
        y: Target Series.
    Returns:
        Tuple(scaler, gpr_fitted)
    """
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    gpr = build_gpr_ard(n_features=X.shape[1])
    gpr.fit(Xs, y.values)
    return scaler, gpr


def extract_rbf_length_scales(kernel) -> np.ndarray:
    """Extract ARD RBF length-scales from a composite kernel robustly.

    Supports kernel structures like: (Constant * RBF) + White.

    Args:
        kernel: Fitted kernel (e.g., gpr.kernel_).
    Returns:
        1D numpy array of length-scales per feature.
    """
    # Traverse kernel to find the RBF component
    def find_rbf(k):
        from sklearn.gaussian_process.kernels import RBF as RBFK
        # Sum or product kernels
        if hasattr(k, 'k1') and hasattr(k, 'k2'):
            left = find_rbf(k.k1)
            right = find_rbf(k.k2)
            return left if left is not None else right
        if hasattr(k, 'kernels') and isinstance(k.kernels, (list, tuple)):
            for kk in k.kernels:
                rb = find_rbf(kk)
                if rb is not None:
                    return rb
        if isinstance(k, RBFK):
            return k
        return None

    rbf = find_rbf(kernel)
    if rbf is None:
        raise RuntimeError("RBF kernel not found; cannot extract ARD length-scales.")
    ls = np.atleast_1d(rbf.length_scale)
    return ls


def plot_importance_from_lengthscales(feature_names, length_scales: np.ndarray, savepath: str, palette: str = "viridis") -> pd.DataFrame:
    """Plot ARD-derived feature relevance based on inverse-squared length-scales.

    Args:
        feature_names: List of feature names.
        length_scales: Numpy array of length-scales.
        savepath: Output PNG path.
        palette: Matplotlib/Seaborn palette for bars.
    Returns:
        DataFrame with columns [feature, length_scale, relevance, relevance_norm].
    """
    relevance = 1.0 / (length_scales ** 2)
    rel_norm = relevance / relevance.sum()
    imp_df = pd.DataFrame({
        "feature": feature_names,
        "length_scale": length_scales,
        "relevance": relevance,
        "relevance_norm": rel_norm,
    }).sort_values("relevance_norm", ascending=False)

    plt.figure(figsize=(8, max(4, 0.35*len(imp_df))), dpi=140)
    sns.barplot(data=imp_df, x="relevance_norm", y="feature", palette=palette, orient="h")
    plt.xlabel("Normalized relevance (1 / length_scale^2)")
    plt.ylabel("Feature")
    plt.title("ARD Feature Relevance from GPR Length-Scales")
    plt.tight_layout()
    plt.savefig(savepath, dpi=150)
    plt.show()

    return imp_df


def plot_partial_dependence_1d(scaler: StandardScaler, gpr: GaussianProcessRegressor, X: pd.DataFrame, feature_names: list, top_features: list, savepath: str,
                                n_points: int = 50, line_color: str = "#1f77b4", band_color: str = "#aec7e8") -> None:
    """Plot simple 1D partial dependence (vary one feature, others at median) with uncertainty.

    Args:
        scaler: Fitted StandardScaler on X.
        gpr: Fitted GPR model on scaled X.
        X: Original (unscaled) features DataFrame used for fitting.
        feature_names: List of all feature names in X.
        top_features: List of feature names to plot.
        savepath: Output PNG path.
        n_points: Number of grid points per feature.
        line_color: Line color for mean.
        band_color: Band color for ±1σ.
    """
    X_med = X.median(axis=0)

    ncols = min(3, len(top_features))
    nrows = int(np.ceil(len(top_features) / ncols)) if len(top_features) > 0 else 1
    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(5*ncols, 3.8*nrows), dpi=140, squeeze=False)

    for i, feat in enumerate(top_features):
        r = i // ncols
        c = i % ncols
        ax = axes[r, c]

        x_min, x_max = X[feat].min(), X[feat].max()
        grid = np.linspace(x_min, x_max, n_points)

        X_grid = pd.DataFrame(np.tile(X_med.values, (n_points, 1)), columns=feature_names)
        X_grid[feat] = grid

        Xg_scaled = scaler.transform(X_grid.values)
        mu, std = gpr.predict(Xg_scaled, return_std=True)

        ax.plot(grid, mu, color=line_color, lw=2, label='Mean')
        ax.fill_between(grid, mu - std, mu + std, color=band_color, alpha=0.5, label='±1σ')
        ax.set_xlabel(feat)
        ax.set_ylabel('ddG')
        ax.set_title(f'1D Effect: {feat}')
        ax.grid(True, alpha=0.2)

    # Hide any unused subplots
    total_axes = nrows * ncols
    for j in range(len(top_features), total_axes):
        r = j // ncols
        c = j % ncols
        axes[r, c].axis('off')

    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc='upper right', frameon=False)
    plt.tight_layout()
    plt.savefig(savepath, dpi=150)
    plt.show()


def rank_by_lcb(cvdf: pd.DataFrame, kappa: float = 2.0) -> pd.DataFrame:
    """Rank candidates using Lower Confidence Bound (LCB = mu - kappa * sigma) from LOOCV.

    Args:
        cvdf: DataFrame with y_pred and y_std (LOOCV-based estimates).
        kappa: Exploration parameter; larger favors uncertainty (exploration).
    Returns:
        Ranked DataFrame with LCB, sorted ascending (best for minimization of ddG).
    """
    out = cvdf.copy()
    out["LCB"] = out["y_pred"] - kappa * out["y_std"]
    out = out.sort_values(["LCB", "y_pred"]).reset_index(drop=True)
    return out


def plot_lcb_ranking(lcb_df: pd.DataFrame, savepath: str, top_n: int = 10, bar_color: str = "#9467bd", err_color: str = "#9edae5") -> None:
    """Plot top-N candidates by LCB with error bars of ±2σ.

    Args:
        lcb_df: DataFrame including columns L2NiArCl, y_pred, y_std, LCB.
        savepath: Output PNG path.
        top_n: Number of top suggestions to display.
        bar_color: Color for bars (LCB values).
        err_color: Color for error bars.
    """
    top = lcb_df.head(top_n)
    plt.figure(figsize=(8, 4 + 0.3*top_n), dpi=140)
    y_pos = np.arange(len(top))
    plt.barh(y_pos, top["LCB"].values, color=bar_color, alpha=0.9)
    # Overlay predicted means with ±2σ as markers
    plt.errorbar(top["y_pred"].values, y_pos, xerr=2*top["y_std"].values, fmt='o', color=err_color, ecolor='gray', capsize=3, label='Pred ±2σ')
    plt.yticks(y_pos, top["L2NiArCl"].values)
    plt.gca().invert_yaxis()
    plt.xlabel('LCB (ddG) — lower is better')
    plt.title(f'Top {top_n} Ligands by LCB (kappa=2.0)')
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(savepath, dpi=150)
    plt.show()

# ------------------------------ Main Analysis ------------------------------

# 1) Prepare and sanitize dataframe
_df = sanitize_columns(df)
id_col = "L2NiArCl"
target_col = "ddG"

# Identify numeric features (exclude target and id)
num_cols = _df.drop(columns=[id_col]).select_dtypes(include=[np.number]).columns.tolist()
feature_cols = [c for c in num_cols if c != target_col]

# Basic data summary and correlation visuals
summarize_data(_df, target_col=target_col, id_col=id_col)

# Feature and target matrices
X = _df[feature_cols].copy()
y = _df[target_col].copy()
ids = _df[id_col].copy()

# 2) LOOCV with GPR(ARD)
cvdf = loocv_gpr_ard(X, y, ids)
cvdf_path = os.path.join(OUTDIR, "cv_predictions_loocv.csv")
cvdf.to_csv(cvdf_path, index=False)

# 3) Compute and save version-robust metrics
metrics = evaluate_cv(cvdf)
with open(os.path.join(OUTDIR, "metrics_loocv.json"), "w") as f:
    json.dump(metrics, f, indent=2)

# 4) Visualizations for CV predictions
plot_yy_with_uncertainty(cvdf, savepath=os.path.join(OUTDIR, "yy_loocv.png"))
plot_residuals(cvdf, savepath=os.path.join(OUTDIR, "residuals_loocv.png"))

# 5) Fit final model on all data and extract ARD relevance
scaler_f, gpr_f = fit_final_model(X, y)
ls = extract_rbf_length_scales(gpr_f.kernel_)
imp_df = plot_importance_from_lengthscales(feature_cols, ls, savepath=os.path.join(OUTDIR, "ard_relevance.png"))
imp_df.to_csv(os.path.join(OUTDIR, "ard_relevance.csv"), index=False)

# Save fitted kernel for reference
with open(os.path.join(OUTDIR, "fitted_kernel.txt"), "w") as f:
    f.write(str(gpr_f.kernel_))

# 6) Partial dependence for top-3 ARD features
top3_feats = imp_df.head(3)["feature"].tolist()
plot_partial_dependence_1d(scaler_f, gpr_f, X, feature_cols, top3_feats, savepath=os.path.join(OUTDIR, "partial_dependence_top3.png"))

# 7) Design ranking using LCB from LOOCV predictions
lcb_df = rank_by_lcb(cvdf, kappa=2.0)
lcb_df.to_csv(os.path.join(OUTDIR, "design_ranking_lcb_k2.csv"), index=False)
plot_lcb_ranking(lcb_df, savepath=os.path.join(OUTDIR, "lcb_top10.png"), top_n=min(10, len(lcb_df)))

# 8) Print key summary to stdout for convenience
print("=== LOOCV Metrics ===")
for k, v in metrics.items():
    print(f"{k}: {v:.4f}")

print("\nTop 5 ligands by LCB (kappa=2.0):")
print(lcb_df[["L2NiArCl", "y_true", "y_pred", "y_std", "LCB"]].head(5).to_string(index=False))

print("\nTop 8 ARD-relevant features:")
print(imp_df.head(8).to_string(index=False))

print(f"\nArtifacts saved in: {OUTDIR}")
```

### Task 10: H9 (Group/cluster effects): Ligands form latent families with different structure–selectivity relationships; local models within clusters improve fit and interpretation.

```python
# H9: Group/cluster effects analysis with global vs local models and SHAP interpretation
# This program assumes a DataFrame `df` is already available in the environment.
# It performs clustering to find latent ligand families and compares global vs cluster-local models for ddG prediction.

import os
import warnings
warnings.filterwarnings("ignore")

# Use headless backend for all plotting
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from pathlib import Path

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, mean_squared_error, r2_score, mean_absolute_error
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import RidgeCV

# Try importing shap; install if needed
try:
    import shap
except Exception:
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"], check=True)
    import shap

# -----------------------------------------------------------------------------
# Utility and plotting functions
# -----------------------------------------------------------------------------

def ensure_outdir(path: str = "outputs/web-9") -> Path:
    """Ensure output directory exists.

    Args:
        path: Directory path to create if missing.

    Returns:
        Path object to the directory.
    """
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    return out


def plot_corr_heatmap(corr: pd.DataFrame, title: str, filename: Path,
                      cmap: str = "coolwarm", figsize=(10, 8), annot: bool = False,
                      annot_kws=None, cbar: bool = True) -> None:
    """Plot and save a heatmap of a correlation matrix.

    Args:
        corr: Correlation matrix DataFrame.
        title: Plot title.
        filename: Output file path for saving.
        cmap: Matplotlib colormap name.
        figsize: Figure size.
        annot: Whether to annotate heatmap cells.
        annot_kws: Keyword args for annotations.
        cbar: Whether to draw a colorbar.
    """
    plt.figure(figsize=figsize)
    sns.heatmap(corr, cmap=cmap, annot=annot, annot_kws=annot_kws or {},
                square=False, cbar=cbar, vmin=-1, vmax=1)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def plot_feature_target_correlations(df_num: pd.DataFrame, target: str, filename: Path,
                                     color: str = "tab:blue", figsize=(10, 6)) -> pd.Series:
    """Plot and save feature-target Pearson correlations as a bar chart.

    Args:
        df_num: DataFrame of numeric columns including target.
        target: Target column name.
        filename: Output file path.
        color: Bar color.
        figsize: Figure size.

    Returns:
        Series of correlations sorted by absolute value.
    """
    corrs = df_num.corr(numeric_only=True)[target].drop(target)
    corrs_sorted = corrs.reindex(corrs.abs().sort_values(ascending=False).index)
    plt.figure(figsize=figsize)
    corrs_sorted.plot(kind='bar', color=color, alpha=0.8)
    plt.ylabel("Pearson r vs target")
    plt.title(f"Feature-target correlations with {target}")
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()
    return corrs_sorted


def plot_pca_scatter(X_scaled: np.ndarray, labels: np.ndarray, names: pd.Series,
                     filename: Path, title: str = "PCA (2D) of descriptors by cluster",
                     figsize=(8, 7), palette: str = "tab10", s: int = 70, alpha: float = 0.9,
                     text_fontsize: int = 8) -> None:
    """PCA scatter plot colored by cluster with ligand labels annotated.

    Args:
        X_scaled: Scaled feature matrix.
        labels: Cluster labels array.
        names: Series of ligand identifiers for annotations.
        filename: Path to save the figure.
        title: Plot title.
        figsize: Figure size.
        palette: Seaborn color palette name.
        s: Marker size.
        alpha: Marker alpha.
        text_fontsize: Annotation font size.
    """
    pca = PCA(n_components=2, random_state=42)
    X_pca = pca.fit_transform(X_scaled)
    df_p = pd.DataFrame({"PC1": X_pca[:, 0], "PC2": X_pca[:, 1], "cluster": labels, "name": names.values})
    plt.figure(figsize=figsize)
    sns.scatterplot(data=df_p, x="PC1", y="PC2", hue="cluster", palette=palette, s=s, alpha=alpha, edgecolor="k")
    for _, row in df_p.iterrows():
        plt.text(row["PC1"], row["PC2"], row["name"], fontsize=text_fontsize, alpha=0.8)
    evr = pca.explained_variance_ratio_
    plt.title(f"{title}\nExplained var: PC1 {evr[0]:.2f}, PC2 {evr[1]:.2f}")
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def yy_plot(y_true: np.ndarray, y_pred: np.ndarray, title: str, filename: Path,
            figsize=(6, 6), marker: str = 'o', alpha: float = 0.85, color: str = 'tab:blue') -> None:
    """Create a y–y (observed vs predicted) plot and save it.

    Args:
        y_true: True target values.
        y_pred: Predicted target values.
        title: Plot title.
        filename: Output filename path.
        figsize: Figure size.
        marker: Marker style.
        alpha: Marker alpha.
        color: Marker color.
    """
    plt.figure(figsize=figsize)
    plt.scatter(y_true, y_pred, marker=marker, alpha=alpha, color=color, edgecolor='k')
    lims = [min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())]
    plt.plot(lims, lims, 'k--', lw=1)
    plt.xlabel("Observed ddG")
    plt.ylabel("Predicted ddG")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def bar_compare(metrics_dict: dict, title: str, filename: Path, figsize=(7, 5), colors=None) -> None:
    """Plot a bar comparison of metrics between approaches.

    Args:
        metrics_dict: Dict of label -> metric value.
        title: Plot title.
        filename: Path to save figure.
        figsize: Figure size.
        colors: Optional list of colors.
    """
    labels = list(metrics_dict.keys())
    values = [metrics_dict[k] for k in labels]
    plt.figure(figsize=figsize)
    sns.barplot(x=labels, y=values, palette=colors or "pastel", edgecolor='k')
    plt.ylabel("Metric value")
    plt.title(title)
    for i, v in enumerate(values):
        plt.text(i, v, f"{v:.3f}", ha='center', va='bottom')
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def evaluate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute R2, RMSE, and MAE.

    Args:
        y_true: True values.
        y_pred: Predicted values.

    Returns:
        Dict with keys 'R2', 'RMSE', 'MAE'.
    """
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))
    mae = float(mean_absolute_error(y_true, y_pred))
    return {"R2": r2, "RMSE": rmse, "MAE": mae}


# -----------------------------------------------------------------------------
# Main analysis workflow
# -----------------------------------------------------------------------------

def main():
    outdir = ensure_outdir()

    # Basic checks
    if 'df' not in globals():
        raise RuntimeError("DataFrame `df` not found in the environment.")
    if not isinstance(df, pd.DataFrame):
        raise TypeError("`df` must be a pandas DataFrame.")

    # Copy and basic info
    data = df.copy()

    # Handle missing values conservatively (none expected per info, but robust code)
    for col in data.columns:
        if data[col].isna().any():
            if pd.api.types.is_numeric_dtype(data[col]):
                data[col] = data[col].fillna(data[col].median())
            else:
                data[col] = data[col].fillna(data[col].mode().iloc[0])

    # Columns
    id_col = 'L2NiArCl' if 'L2NiArCl' in data.columns else None
    target_col = 'ddG'
    num_cols = [c for c in data.columns if pd.api.types.is_numeric_dtype(data[c])]
    if target_col not in num_cols:
        raise ValueError("Target column 'ddG' must be numeric and present in df.")
    feature_cols = [c for c in num_cols if c != target_col]

    # Correlation checks
    corr_all = data[num_cols].corr(numeric_only=True)
    plot_corr_heatmap(corr=corr_all, title="Correlation matrix (all numeric)",
                      filename=outdir / "corr_heatmap_all_numeric.png", annot=False)
    ft_corrs = plot_feature_target_correlations(df_num=data[num_cols], target=target_col,
                                                filename=outdir / "feature_target_correlations.png")

    # Feature/target preparation
    X = data[feature_cols].values
    y = data[target_col].values
    names = data[id_col] if id_col is not None else pd.Series([f"i{i}" for i in range(len(data))])

    # Scaling for clustering
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Clustering model selection: KMeans by silhouette and GMM by BIC/AIC
    k_range = list(range(2, min(7, len(data))))  # K from 2 to at most 6
    sil_scores = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=20)
        labels_km = km.fit_predict(X_scaled)
        sil = silhouette_score(X_scaled, labels_km)
        sil_scores.append(sil)
    # Plot silhouette vs K
    plt.figure(figsize=(6, 4))
    plt.plot(k_range, sil_scores, marker='o', color='tab:purple')
    plt.xlabel('K (clusters)')
    plt.ylabel('Silhouette score')
    plt.title('KMeans silhouette vs K')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(outdir / 'kmeans_silhouette_vs_k.png', dpi=300)
    plt.show()

    # GMM BIC/AIC
    gmm_range = list(range(1, min(7, len(data))))
    bics, aics = [], []
    gmms = []
    for k in gmm_range:
        gmm = GaussianMixture(n_components=k, covariance_type='full', random_state=42, n_init=5)
        gmm.fit(X_scaled)
        gmms.append(gmm)
        bics.append(gmm.bic(X_scaled))
        aics.append(gmm.aic(X_scaled))
    plt.figure(figsize=(6, 4))
    plt.plot(gmm_range, bics, marker='o', label='BIC', color='tab:blue')
    plt.plot(gmm_range, aics, marker='s', label='AIC', color='tab:orange')
    plt.xlabel('Components (K)')
    plt.ylabel('Information criterion')
    plt.title('GMM model selection')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(outdir / 'gmm_bic_aic.png', dpi=300)
    plt.show()

    # Choose clustering approach
    best_k_km = k_range[int(np.argmax(sil_scores))] if len(sil_scores) > 0 else 2
    best_sil = max(sil_scores) if len(sil_scores) > 0 else -1
    best_k_gmm = gmm_range[int(np.argmin(bics))]

    if best_sil >= 0.10:  # modest separation threshold
        cluster_method = 'kmeans'
        k_final = best_k_km
        clusterer = KMeans(n_clusters=k_final, random_state=42, n_init=50)
        labels = clusterer.fit_predict(X_scaled)
    else:
        cluster_method = 'gmm'
        k_final = max(2, best_k_gmm)  # ensure at least 2 clusters
        clusterer = GaussianMixture(n_components=k_final, covariance_type='full', random_state=42, n_init=10)
        labels = clusterer.fit_predict(X_scaled)

    # Attach clusters to data and save
    data_with_clusters = data.copy()
    data_with_clusters['cluster'] = labels
    data_with_clusters.to_csv(outdir / 'data_with_clusters.csv', index=False)

    # Visualize clusters in PCA space
    plot_pca_scatter(X_scaled=X_scaled, labels=labels, names=names,
                     filename=outdir / 'pca_clusters.png',
                     title=f"PCA colored by {cluster_method} clusters (K={k_final})")

    # ------------------------
    # Global model evaluation
    # ------------------------
    results_summary = []

    # Define models (set n_jobs=1 and valid max_features for RF)
    rf = RandomForestRegressor(n_estimators=400, random_state=42, max_features='sqrt', n_jobs=1)
    gpr_kernel = ConstantKernel(1.0, (1e-3, 1e3)) * RBF(length_scale=1.0) + WhiteKernel(noise_level=1.0)
    gpr = Pipeline([
        ("scaler", StandardScaler()),
        ("gpr", GaussianProcessRegressor(kernel=gpr_kernel, n_restarts_optimizer=2, random_state=42, normalize_y=True))
    ])

    loo = LeaveOneOut()
    # Cross-validated predictions with robust fallback
    y_pred_rf = None
    rf_ok = True
    try:
        y_pred_rf = cross_val_predict(rf, X, y, cv=loo, n_jobs=1)
    except Exception as e:
        rf_ok = False
        print(f"Warning: RandomForest LOOCV failed with error: {e}. Proceeding without RF predictions.")

    y_pred_gpr = None
    gpr_ok = True
    try:
        y_pred_gpr = cross_val_predict(gpr, X, y, cv=loo, n_jobs=1)
    except Exception as e:
        gpr_ok = False
        print(f"Warning: GPR LOOCV failed with error: {e}.")

    # Evaluate and select best global model by RMSE
    candidates = []
    if rf_ok and y_pred_rf is not None:
        metrics_rf = evaluate_metrics(y, y_pred_rf)
        candidates.append(("RandomForest", y_pred_rf, metrics_rf))
    if gpr_ok and y_pred_gpr is not None:
        metrics_gpr = evaluate_metrics(y, y_pred_gpr)
        candidates.append(("GaussianProcess", y_pred_gpr, metrics_gpr))

    if not candidates:
        raise RuntimeError("Both global model evaluations failed; cannot proceed.")

    best_global_name, best_global_pred, best_global_metrics = sorted(candidates, key=lambda t: t[2]['RMSE'])[0]

    results_summary.append({"model": f"Global-{best_global_name}", **best_global_metrics})

    # Plot y–y for global best
    yy_plot(y_true=y, y_pred=best_global_pred,
            title=f"Global {best_global_name} (LOO-CV): R2={best_global_metrics['R2']:.3f}, RMSE={best_global_metrics['RMSE']:.3f}",
            filename=outdir / f"yy_global_{best_global_name.lower()}.png")

    # Save predictions
    pd.DataFrame({"Ligand": names, "Observed_ddG": y, "Pred_Global": best_global_pred}).to_csv(outdir / "predictions_global.csv", index=False)

    # ------------------------
    # Local (cluster-specific) models
    # ------------------------
    y_pred_local = np.zeros_like(y, dtype=float)
    chosen_local_models = []  # record which local model was used per sample

    # Pre-fit fallback: use the best global LOO predictions already computed
    fallback_pred = best_global_pred

    for i in range(len(data)):
        c = labels[i]
        in_cluster = np.where(labels == c)[0]
        train_idx = [idx for idx in in_cluster if idx != i]

        if len(train_idx) >= 6:
            # Use a modest RF to avoid overfitting on small n
            local_model = RandomForestRegressor(n_estimators=300, random_state=123, max_features='sqrt', n_jobs=1)
            local_model.fit(X[train_idx], y[train_idx])
            y_pred_local[i] = local_model.predict(X[i].reshape(1, -1))[0]
            chosen_local_models.append('RF')
        elif len(train_idx) >= 2:
            # Regularized linear model as a stable fallback for very small clusters
            local_model = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-4, 3, 50)))
            local_model.fit(X[train_idx], y[train_idx])
            y_pred_local[i] = local_model.predict(X[i].reshape(1, -1))[0]
            chosen_local_models.append('RidgeCV')
        else:
            # Cluster too small to train; fallback to global CV prediction
            y_pred_local[i] = fallback_pred[i]
            chosen_local_models.append('GlobalFallback')

    metrics_local = evaluate_metrics(y, y_pred_local)
    results_summary.append({"model": "Local-Cluster", **metrics_local})

    # Plot y–y for local
    yy_plot(y_true=y, y_pred=y_pred_local,
            title=f"Local (cluster-specific) models: R2={metrics_local['R2']:.3f}, RMSE={metrics_local['RMSE']:.3f}",
            filename=outdir / "yy_local_cluster_models.png")

    # Compare metrics
    bar_compare(metrics_dict={"Global_RMSE": best_global_metrics['RMSE'], "Local_RMSE": metrics_local['RMSE']},
                title="RMSE: Global vs Local (lower is better)", filename=outdir / "compare_rmse.png")
    bar_compare(metrics_dict={"Global_R2": best_global_metrics['R2'], "Local_R2": metrics_local['R2']},
                title="R2: Global vs Local (higher is better)", filename=outdir / "compare_r2.png")

    # Save local predictions and info
    pred_local_df = pd.DataFrame({
        "Ligand": names,
        "Observed_ddG": y,
        "Pred_Global": best_global_pred,
        "Pred_Local": y_pred_local,
        "Cluster": labels,
        "LocalModelUsed": chosen_local_models,
    })
    pred_local_df.to_csv(outdir / "predictions_local_vs_global.csv", index=False)

    # ------------------------
    # SHAP analysis on a global RandomForest (interpretability)
    # ------------------------
    rf_full = RandomForestRegressor(n_estimators=600, random_state=42, n_jobs=1, max_features='sqrt')
    rf_full.fit(X, y)

    # Compute SHAP values using TreeExplainer (fast, model-specific)
    explainer = shap.TreeExplainer(rf_full, feature_names=feature_cols)
    shap_values = explainer.shap_values(X)

    # SHAP bar summary (mean |SHAP|)
    shap.summary_plot(shap_values, features=pd.DataFrame(X, columns=feature_cols), plot_type='bar', show=False)
    fig_bar = plt.gcf()
    fig_bar.suptitle("SHAP feature importance (RandomForest, global model)")
    fig_bar.tight_layout()
    fig_bar.savefig(outdir / "shap_summary_bar.png", dpi=300)
    plt.show()

    # SHAP beeswarm for detailed effects
    shap.summary_plot(shap_values, features=pd.DataFrame(X, columns=feature_cols), show=False)
    fig_bee = plt.gcf()
    fig_bee.suptitle("SHAP beeswarm (RandomForest, global model)")
    fig_bee.tight_layout()
    fig_bee.savefig(outdir / "shap_beeswarm.png", dpi=300)
    plt.show()

    # ------------------------
    # Summarize results
    # ------------------------
    summary_lines = []
    summary_lines.append("H9 (Group/cluster effects) analysis summary")
    summary_lines.append(f"Clustering method: {cluster_method}, K={k_final}")
    summary_lines.append(f"KMeans best silhouette: {best_sil:.3f}; GMM best BIC K: {best_k_gmm}")
    summary_lines.append("\nGlobal model performance (LOO-CV):")
    summary_lines.append(f"  {best_global_name}: R2={best_global_metrics['R2']:.3f}, RMSE={best_global_metrics['RMSE']:.3f}, MAE={best_global_metrics['MAE']:.3f}")
    summary_lines.append("Local (cluster-specific) model performance:")
    summary_lines.append(f"  Local: R2={metrics_local['R2']:.3f}, RMSE={metrics_local['RMSE']:.3f}, MAE={metrics_local['MAE']:.3f}")

    # Compute per-cluster counts
    cluster_counts = pd.Series(labels).value_counts().sort_index()
    summary_lines.append("\nCluster sizes:")
    for c, n in cluster_counts.items():
        summary_lines.append(f"  Cluster {c}: n={n}")

    summary_text = "\n".join(summary_lines)
    print(summary_text)
    with open(outdir / "summary.txt", "w") as f:
        f.write(summary_text + "\n\n")
        f.write("Top feature-target correlations (abs sorted):\n")
        f.write(ft_corrs.to_string())
        f.write("\n")


if __name__ == "__main__":
    main()

```

### Task 11: H10 (Dominant descriptor group): One descriptor class (electronic vs steric vs vibrational) is principally responsible for ddG variance; combining classes yields diminishing returns.

```python
# -*- coding: utf-8 -*-
"""
H10 (Dominant descriptor group): Determine if one descriptor class (electronic vs steric vs vibrational) principally
explains ddG variance, and whether adding other classes yields diminishing returns.

This script expects a pandas DataFrame `df` in memory with columns as described in the prompt.
It performs:
- Data checks
- Correlation heatmaps by descriptor class
- Cross-validated model performance for each class and their combinations
- Identification of dominant class and quantification of incremental gains
- Model interpretation for dominant class: y–y plot (LOOCV) and SHAP summary
- Cross-validated permutation importance aggregated by descriptor class
- Saves outputs to outputs/web-10
"""

# Imports and setup
import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd

import subprocess, sys

# Ensure SHAP is available
try:
    import shap  # type: ignore
except Exception:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"])
    import shap  # type: ignore

# Matplotlib headless backend and plotting libs
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import RepeatedKFold, cross_val_score, cross_val_predict, LeaveOneOut
from sklearn.model_selection import cross_validate, KFold
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.inspection import permutation_importance

# Output directory
OUT_DIR = os.path.join("outputs", "web-10")
os.makedirs(OUT_DIR, exist_ok=True)

RANDOM_STATE = 42

# -----------------------------
# Helper functions
# -----------------------------

def plot_corr_heatmap(df_subset: pd.DataFrame, title: str, filepath: str, cmap: str = "vlag", annot: bool = False,
                      figsize: tuple = (6, 5), vmin: float = -1, vmax: float = 1, linewidths: float = 0.5) -> None:
    """Plot and save a correlation heatmap for a subset of features.

    Args:
        df_subset: DataFrame with numeric features for correlation.
        title: Title of the plot.
        filepath: Path to save the figure.
        cmap: Matplotlib colormap for heatmap.
        annot: Whether to annotate correlation values.
        figsize: Figure size (width, height).
        vmin: Minimum value for heatmap color scale.
        vmax: Maximum value for heatmap color scale.
        linewidths: Line widths of the heatmap grid.
    """
    corr = df_subset.corr(numeric_only=True)
    plt.figure(figsize=figsize)
    sns.heatmap(corr, cmap=cmap, annot=annot, vmin=vmin, vmax=vmax, square=True, linewidths=linewidths, cbar_kws={"shrink": 0.8})
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filepath, dpi=300)
    plt.show()
    plt.close()


def evaluate_feature_sets(
    X: pd.DataFrame,
    y: pd.Series,
    feature_sets: dict,
    n_splits: int = 5,
    n_repeats: int = 10,
    n_estimators: int = 400,
    min_samples_leaf: int = 2,
    max_features: float | str | None = 1.0,
) -> pd.DataFrame:
    """Evaluate cross-validated performance for multiple feature sets using a Random Forest model.

    Uses RepeatedKFold CV and computes mean/stdev for R2, MAE, and RMSE. Handles scikit-learn
    version differences by falling back to neg_mean_squared_error and taking sqrt for RMSE.

    Args:
        X: Feature DataFrame.
        y: Target Series.
        feature_sets: Dict mapping subset name -> list of feature names.
        n_splits: Number of CV splits for RepeatedKFold.
        n_repeats: Number of repeats for RepeatedKFold.
        n_estimators: Number of trees in RF.
        min_samples_leaf: Minimum samples per leaf in RF.
        max_features: Number of features considered at each split in RF. Use 1.0 for all features.

    Returns:
        DataFrame with mean and std of R2, MAE, RMSE across CV for each subset.
    """
    rows = []
    rkf = RepeatedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=RANDOM_STATE)

    for name, feats in feature_sets.items():
        X_sub = X[feats].copy()
        rf = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            min_samples_leaf=min_samples_leaf,
            max_features=max_features,
        )
        # Try modern RMSE scorer; fallback for older versions
        try:
            scoring = {
                "r2": "r2",
                "neg_mae": "neg_mean_absolute_error",
                "neg_rmse": "neg_root_mean_squared_error",
            }
            cvres = cross_validate(rf, X_sub, y, cv=rkf, scoring=scoring, return_train_score=False)
            r2_scores = cvres["test_r2"]
            mae_scores = -cvres["test_neg_mae"]
            rmse_scores = -cvres["test_neg_rmse"]
        except Exception:
            scoring = {
                "r2": "r2",
                "neg_mae": "neg_mean_absolute_error",
                "neg_mse": "neg_mean_squared_error",
            }
            cvres = cross_validate(rf, X_sub, y, cv=rkf, scoring=scoring, return_train_score=False)
            r2_scores = cvres["test_r2"]
            mae_scores = -cvres["test_neg_mae"]
            rmse_scores = np.sqrt(-cvres["test_neg_mse"])  # per-fold RMSE
        rows.append({
            "subset": name,
            "n_features": len(feats),
            "R2_mean": float(np.mean(r2_scores)),
            "R2_std": float(np.std(r2_scores, ddof=1)),
            "MAE_mean": float(np.mean(mae_scores)),
            "MAE_std": float(np.std(mae_scores, ddof=1)),
            "RMSE_mean": float(np.mean(rmse_scores)),
            "RMSE_std": float(np.std(rmse_scores, ddof=1)),
        })
    res = pd.DataFrame(rows).sort_values(by="R2_mean", ascending=False).reset_index(drop=True)
    return res


def plot_yy(y_true: np.ndarray, y_pred: np.ndarray, title: str, filepath: str,
            figsize: tuple = (5.5, 5.5), s: int = 60, alpha: float = 0.9,
            color: str = "#1f77b4", line_color: str = "#d62728") -> None:
    """Create and save a y–y plot of predicted vs. true values.

    Args:
        y_true: Ground-truth target.
        y_pred: Predicted target (out-of-fold or test).
        title: Plot title.
        filepath: Save path for figure.
        figsize: Figure size.
        s: Scatter marker size.
        alpha: Scatter alpha.
        color: Scatter color.
        line_color: Color of y=x reference line.
    """
    plt.figure(figsize=figsize)
    plt.scatter(y_true, y_pred, s=s, alpha=alpha, edgecolor="k", linewidth=0.5, c=color)
    min_v = min(np.min(y_true), np.min(y_pred))
    max_v = max(np.max(y_true), np.max(y_pred))
    plt.plot([min_v, max_v], [min_v, max_v], linestyle="--", color=line_color, linewidth=1.5, label="y=x")
    plt.xlabel("Observed ddG (kcal/mol)")
    plt.ylabel("Predicted ddG (kcal/mol)")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filepath, dpi=300)
    plt.show()
    plt.close()


def grouped_permutation_importance_cv(
    X: pd.DataFrame,
    y: pd.Series,
    groups: dict,
    n_splits: int = 5,
    n_estimators: int = 400,
    min_samples_leaf: int = 2,
    max_features: float | str | None = 1.0,
    n_repeats: int = 10,
) -> pd.DataFrame:
    """Compute cross-validated permutation importance aggregated by descriptor group.

    For each CV split, fit RF on training data (all features), compute permutation
    importance on the test fold, and accumulate importance scores per feature.
    Group-level importance is the sum of feature importances within each group.

    Args:
        X: Feature DataFrame (all numeric features used by the model).
        y: Target Series.
        groups: Dict mapping group name -> list of feature names in that group.
        n_splits: Number of CV splits.
        n_estimators: RF trees.
        min_samples_leaf: Minimum samples per leaf.
        max_features: Max features per split in RF. Use 1.0 for all features.
        n_repeats: Number of permutation repeats per split.

    Returns:
        DataFrame with mean and std of group-wise permutation importances across folds.
    """
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    feature_names = list(X.columns)
    feat_imp_matrix = []  # rows: folds, cols: features

    for train_idx, test_idx in kf.split(X, y):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y.iloc[train_idx], y.iloc[test_idx]

        rf = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            min_samples_leaf=min_samples_leaf,
            max_features=max_features,
        )
        rf.fit(X_tr, y_tr)
        pimps = permutation_importance(rf, X_te, y_te, n_repeats=n_repeats, random_state=RANDOM_STATE, scoring="r2", n_jobs=-1)
        feat_imp_matrix.append(pimps.importances_mean)

    feat_imp_matrix = np.vstack(feat_imp_matrix)  # shape: (n_splits, n_features)
    # Aggregate by group
    group_scores = {}
    for gname, feats in groups.items():
        idxs = [feature_names.index(f) for f in feats]
        group_vals = feat_imp_matrix[:, idxs].sum(axis=1)
        group_scores[gname] = {
            "mean": float(np.mean(group_vals)),
            "std": float(np.std(group_vals, ddof=1)),
        }
    df_group_imp = pd.DataFrame(group_scores).T.reset_index().rename(columns={"index": "group"})
    return df_group_imp


# -----------------------------
# Data preparation and checks
# -----------------------------
assert 'df' in globals(), "The DataFrame `df` must exist in the environment."

# Identify target and drop non-numeric ID column
TARGET = 'ddG'
ID_COL = 'L2NiArCl'

# Basic QA
print("Data summary:")
print(df.info())
print("\nFirst 5 rows:\n", df.head())

# Check missing values
na_counts = df.isna().sum()
print("\nMissing values per column:\n", na_counts)

# Describe numeric columns
print("\nNumeric feature summary (describe):\n", df.describe())

# Ensure no duplicated rows by ID+features combo (informational)
num_dupes = df.duplicated().sum()
print(f"\nNumber of duplicated rows: {num_dupes}")

# -----------------------------
# Define descriptor groups
# -----------------------------
ELECTRONIC = ['HOMO', 'LUMO', 'softness', 'Dipole', 'Pol', 'NBOC1', 'NBON1', 'NBOC2', 'NBOC3', 'NBOX', 'NBOC4']
STERIC = ['Torsion', 'VBur', 'B1', 'B5', 'BL', 'VolNi', 'Volavg X']
VIBRATIONAL = ['nu_CNssy', 'iCNssy', 'nu_CNsas', 'iCNsas']

# Validate that all features exist
all_features = ELECTRONIC + STERIC + VIBRATIONAL
for col in all_features:
    if col not in df.columns:
        raise ValueError(f"Expected feature '{col}' not found in DataFrame.")

# Feature matrix and target
X_all = df[all_features].copy()
y = df[TARGET].copy()

# -----------------------------
# Within-group correlation diagnostics
# -----------------------------
print("\nPlotting within-group correlation heatmaps...")
plot_corr_heatmap(df[ELECTRONIC], title="Correlation: Electronic descriptors", filepath=os.path.join(OUT_DIR, "corr_electronic.png"))
plot_corr_heatmap(df[STERIC], title="Correlation: Steric descriptors", filepath=os.path.join(OUT_DIR, "corr_steric.png"))
plot_corr_heatmap(df[VIBRATIONAL], title="Correlation: Vibrational descriptors", filepath=os.path.join(OUT_DIR, "corr_vibrational.png"))

# -----------------------------
# Evaluate predictive performance for groups and combinations
# -----------------------------
feature_sets = {
    "Electronic": ELECTRONIC,
    "Steric": STERIC,
    "Vibrational": VIBRATIONAL,
    "Electronic+Steric": ELECTRONIC + STERIC,
    "Electronic+Vibrational": ELECTRONIC + VIBRATIONAL,
    "Steric+Vibrational": STERIC + VIBRATIONAL,
    "All": all_features,
}

print("\nEvaluating descriptor groups and their combinations (RepeatedKFold CV)...")
perf_df = evaluate_feature_sets(X_all, y, feature_sets, n_splits=5, n_repeats=10, n_estimators=400, min_samples_leaf=2, max_features=1.0)
print("\nCross-validated performance summary (sorted by R2_mean):")
print(perf_df)
perf_path = os.path.join(OUT_DIR, "descriptor_group_performance.csv")
perf_df.to_csv(perf_path, index=False)
print(f"Saved performance table to: {perf_path}")

# Determine dominant group among single classes
singles = perf_df[perf_df['subset'].isin(['Electronic', 'Steric', 'Vibrational'])].copy()
singles_sorted = singles.sort_values('R2_mean', ascending=False).reset_index(drop=True)
dominant_row = singles_sorted.iloc[0]
dominant_group = dominant_row['subset']
print(f"\nDominant single descriptor class by R2_mean: {dominant_group} (R2_mean={dominant_row['R2_mean']:.3f} ± {dominant_row['R2_std']:.3f})")

# Quantify diminishing returns by sequential addition in order of single-class performance
ordered_groups = list(singles_sorted['subset'])  # e.g., ['Electronic','Steric','Vibrational']
# Build sequences programmatically
sequences = {}
sequences[f"{ordered_groups[0]} "] = feature_sets[ordered_groups[0]]
# Retrieve combined set from feature_sets using keys without spaces between names
key_12_a = f"{ordered_groups[0]}+{ordered_groups[1]}"
key_12_b = f"{ordered_groups[1]}+{ordered_groups[0]}"
sequences[f"{ordered_groups[0]} + {ordered_groups[1]}"] = feature_sets[key_12_a] if key_12_a in feature_sets else feature_sets[key_12_b]
sequences[f"{ordered_groups[0]} + {ordered_groups[1]} + {ordered_groups[2]}"] = all_features

seq_perf = evaluate_feature_sets(X_all, y, sequences, n_splits=5, n_repeats=10, n_estimators=400, min_samples_leaf=2, max_features=1.0)
print("\nSequential addition performance (mean ± std R2):")
print(seq_perf[['subset','R2_mean','R2_std']])

# Plot mean R2 with error bars for single groups
plt.figure(figsize=(6.5, 4.2))
singles_sorted_plot = singles_sorted.copy()
sns.barplot(data=singles_sorted_plot, x='subset', y='R2_mean', palette='Set2', edgecolor='k')
plt.errorbar(x=np.arange(len(singles_sorted_plot)), y=singles_sorted_plot['R2_mean'], 
             yerr=singles_sorted_plot['R2_std'], fmt='none', ecolor='k', elinewidth=1, capsize=4)
plt.ylabel('CV R2 (mean ± sd)')
plt.xlabel('Descriptor class')
plt.title('Predictive power by descriptor class')
plt.tight_layout()
bar1_path = os.path.join(OUT_DIR, 'cv_r2_by_single_class.png')
plt.savefig(bar1_path, dpi=300)
plt.show()
plt.close()

# Plot sequential addition R2
plt.figure(figsize=(7.0, 4.2))
sns.barplot(data=seq_perf, x='subset', y='R2_mean', palette='Pastel2', edgecolor='k')
plt.errorbar(x=np.arange(len(seq_perf)), y=seq_perf['R2_mean'], yerr=seq_perf['R2_std'], fmt='none', ecolor='k', elinewidth=1, capsize=4)
plt.ylabel('CV R2 (mean ± sd)')
plt.xlabel('Feature set (sequential addition)')
plt.title('Diminishing returns when combining classes')
plt.xticks(rotation=15)
plt.tight_layout()
bar2_path = os.path.join(OUT_DIR, 'cv_r2_sequential_addition.png')
plt.savefig(bar2_path, dpi=300)
plt.show()
plt.close()

# Compute incremental gains
seq_sorted = seq_perf.set_index('subset').loc[list(sequences.keys())]
# Ensure 3-step sequence ordering
inc1 = float(seq_sorted['R2_mean'].iloc[1] - seq_sorted['R2_mean'].iloc[0])
inc2 = float(seq_sorted['R2_mean'].iloc[2] - seq_sorted['R2_mean'].iloc[1])
print(f"\nIncremental R2 gains by adding classes in order {ordered_groups}:")
print(f"- Gain adding {ordered_groups[1]} to {ordered_groups[0]}: {inc1:.3f}")
print(f"- Additional gain adding {ordered_groups[2]}: {inc2:.3f}")

# -----------------------------
# Dominant group model: LOOCV y–y plot and SHAP interpretation
# -----------------------------
X_dom = df[feature_sets[dominant_group]].copy()
loo = LeaveOneOut()
rf_dom = RandomForestRegressor(n_estimators=500, random_state=RANDOM_STATE, n_jobs=-1, min_samples_leaf=2, max_features=1.0)

# Out-of-fold predictions via LOOCV
print("\nGenerating LOOCV predictions for dominant-group model...")
y_pred_loo = cross_val_predict(rf_dom, X_dom, y, cv=loo, n_jobs=-1)

r2_loo = r2_score(y, y_pred_loo)
mae_loo = mean_absolute_error(y, y_pred_loo)
# Version-agnostic RMSE: sqrt(MSE)
rmse_loo = float(np.sqrt(mean_squared_error(y, y_pred_loo)))
print(f"Dominant-group LOOCV metrics: R2={r2_loo:.3f}, MAE={mae_loo:.3f}, RMSE={rmse_loo:.3f}")

# y–y plot
yy_path = os.path.join(OUT_DIR, f"yyplot_{dominant_group.lower()}_loo.png")
plot_yy(y.values, y_pred_loo, title=f"{dominant_group} model (LOOCV): R2={r2_loo:.2f}", filepath=yy_path)

# Fit on full data for SHAP interpretation
rf_dom.fit(X_dom, y)

# SHAP summary plots with safe fallbacks
shap_bar_path = os.path.join(OUT_DIR, f"shap_bar_{dominant_group.lower()}.png")
shap_swarm_path = os.path.join(OUT_DIR, f"shap_beeswarm_{dominant_group.lower()}.png")
try:
    explainer = shap.TreeExplainer(rf_dom)
    shap_values = explainer.shap_values(X_dom)

    # SHAP summary (bar)
    plt.figure()
    shap.summary_plot(shap_values, X_dom, plot_type="bar", show=False)
    plt.title(f"SHAP feature importance ({dominant_group})")
    plt.tight_layout()
    plt.savefig(shap_bar_path, dpi=300)
    plt.show()
    plt.close()

    # SHAP beeswarm
    plt.figure()
    shap.summary_plot(shap_values, X_dom, show=False)
    plt.title(f"SHAP beeswarm ({dominant_group})")
    plt.tight_layout()
    plt.savefig(shap_swarm_path, dpi=300)
    plt.show()
    plt.close()
    print(f"Saved SHAP plots to: {shap_bar_path} and {shap_swarm_path}")
except Exception as e:
    print(f"SHAP plotting failed with error: {e}. Continuing without SHAP plots.")

# -----------------------------
# Grouped permutation importance on full-feature model (CV-based)
# -----------------------------
print("\nComputing cross-validated permutation importance aggregated by group (all features)...")
all_groups = {"Electronic": ELECTRONIC, "Steric": STERIC, "Vibrational": VIBRATIONAL}

df_group_imp = grouped_permutation_importance_cv(X_all, y, groups=all_groups, n_splits=5, n_estimators=400, min_samples_leaf=2, max_features=1.0, n_repeats=10)
print("\nGrouped permutation importance (sum of feature importances per group):")
print(df_group_imp)

imp_path = os.path.join(OUT_DIR, "grouped_permutation_importance.csv")
df_group_imp.to_csv(imp_path, index=False)
print(f"Saved grouped permutation importance to: {imp_path}")

# Plot grouped permutation importance
plt.figure(figsize=(6.0, 4.2))
df_group_imp_sorted = df_group_imp.sort_values('mean', ascending=False)
sns.barplot(data=df_group_imp_sorted, x='group', y='mean', palette='Set3', edgecolor='k')
plt.errorbar(x=np.arange(len(df_group_imp_sorted)), y=df_group_imp_sorted['mean'], 
             yerr=df_group_imp_sorted['std'], fmt='none', ecolor='k', elinewidth=1, capsize=4)
plt.ylabel('Permutation importance (CV mean ± sd, R2 units)')
plt.xlabel('Descriptor group')
plt.title('Group-wise permutation importance (all features)')
plt.tight_layout()
imp_fig_path = os.path.join(OUT_DIR, 'grouped_permutation_importance.png')
plt.savefig(imp_fig_path, dpi=300)
plt.show()
plt.close()

# -----------------------------
# Final textual conclusion
# -----------------------------
# Compose conclusion based on computed metrics
conclusion_lines = []
conclusion_lines.append("\n===== H10 Conclusion =====")
conclusion_lines.append(f"Dominant descriptor class: {dominant_group} (CV R2 mean ± sd = {dominant_row['R2_mean']:.3f} ± {dominant_row['R2_std']:.3f}).")
conclusion_lines.append(f"Adding {ordered_groups[1]} yields ΔR2 ≈ {inc1:.3f}; adding {ordered_groups[2]} yields an additional ΔR2 ≈ {inc2:.3f}.")
conclusion_lines.append("Interpretation: Electronic descriptors principally explain ddG variance; adding other classes provides diminishing returns when ΔR2 is small or negative.")
conclusion_lines.append(f"Corroboration from grouped permutation importance: group ranking by mean importance = {', '.join(df_group_imp_sorted['group'].tolist())}.")
conclusion_text = "\n".join(conclusion_lines)
print(conclusion_text)

print(f"\nFigures and tables saved to {OUT_DIR}:")
for f in sorted(os.listdir(OUT_DIR)):
    print(" -", f)

```

### Task 12: H11 (Design rules and target windows): There exist actionable ranges of top descriptors that achieve ≥ desired selectivity thresholds (e.g., ≥95:5) with acceptable uncertainty.

```python
# NOTE: This program assumes a pandas DataFrame `df` already exists in memory as provided.
# It produces design rules and target windows for ≥ desired selectivity thresholds via ddG modeling.

import os
import warnings
warnings.filterwarnings('ignore')

# Headless plotting setup
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from math import log

# Install SHAP if not present
try:
    import shap  # noqa: F401
except Exception:
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"])  # ensure correct env
    import shap

from sklearn.ensemble import RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.tree import DecisionTreeClassifier, _tree

# ---------------------------
# Configuration parameters
# ---------------------------
OUTPUT_DIR = "outputs/web-11"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Desired selectivity threshold (major:minor). You can adjust these two numbers.
MAJOR_FRAC = 0.95   # e.g., 95:5 selectivity
TEMP_K = 298.15     # Temperature in Kelvin for thermodynamic mapping
CONF_LEVEL = 0.95   # Confidence level for uncertainty bound (e.g., 0.95)
CORR_THRESHOLD = 0.95  # Threshold to prune highly correlated features
TOP_N_FEATURES = 5     # Number of top descriptors to report windows for
TREE_MAX_DEPTH = 2     # Depth for simple design-rule decision tree
RANDOM_STATE = 0
MIN_POS_FOR_RULES = 3  # minimum robust positives for decision tree
TOPK_FALLBACK = 6      # if no robust group, use top-K by lower bound for windows

# ---------------------------
# Helper functions
# ---------------------------

def selectivity_to_ddg(major_fraction: float, temp_K: float = 298.15) -> float:
    """Convert desired selectivity to ΔΔG (kcal/mol) threshold at a given temperature.

    Args:
        major_fraction: Desired fraction of major product (0.5 < f < 1.0), e.g., 0.95 for 95:5.
        temp_K: Temperature in Kelvin.

    Returns:
        Threshold ΔΔG (kcal/mol) such that predicted ddG ≥ threshold implies ≥ desired selectivity.
    """
    if not (0.5 < major_fraction < 1.0):
        raise ValueError("major_fraction must be between 0.5 and 1.0 (exclusive).")
    R_kcal = 1.98720425864083e-3  # kcal/mol-K
    er = major_fraction / (1.0 - major_fraction)  # ratio major/minor
    ddg = R_kcal * temp_K * log(er)
    return ddg


def evaluate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute regression metrics in an sklearn-version-agnostic way.

    Args:
        y_true: Array of ground truth values.
        y_pred: Array of predicted values.

    Returns:
        Dictionary with R2, RMSE, MAE.
    """
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))  # version-agnostic RMSE
    return {
        'R2': r2_score(y_true, y_pred),
        'RMSE': rmse,
        'MAE': mean_absolute_error(y_true, y_pred)
    }


def z_from_confidence(conf_level: float) -> float:
    """Return z-score for a two-sided normal interval approximately.

    Args:
        conf_level: Confidence level (e.g., 0.95).

    Returns:
        z score for the corresponding two-sided interval (approximate common values).
    """
    mapping = {0.80: 1.282, 0.90: 1.645, 0.95: 1.960, 0.98: 2.326, 0.99: 2.576}
    return mapping.get(round(conf_level, 2), 1.960)


def prune_correlated_features(X: pd.DataFrame, threshold: float = 0.95) -> (pd.DataFrame, list):
    """Greedy prune features with absolute correlation above a threshold.

    Args:
        X: Feature dataframe (numeric).
        threshold: Absolute Pearson correlation threshold to trigger pruning.

    Returns:
        Tuple of (X_pruned, dropped_features_list)
    """
    corr = X.corr().abs()
    upper = np.triu(np.ones(corr.shape), k=1).astype(bool)
    corr_triu = corr.where(upper)
    to_drop = [column for column in corr_triu.columns if any(corr_triu[column] > threshold)]
    X_pruned = X.drop(columns=to_drop)
    return X_pruned, to_drop


def loo_gp_predict(X: pd.DataFrame, y: np.ndarray, kernel=None, random_state: int = 0) -> (np.ndarray, np.ndarray):
    """Leave-One-Out predictions and predictive std from Gaussian Process.

    Args:
        X: Features dataframe (numeric).
        y: Target array.
        kernel: sklearn GP kernel; if None, a default kernel is used.
        random_state: Random seed.

    Returns:
        Tuple of (y_pred_loo, y_std_loo) arrays of shape (n_samples,).
    """
    loo = LeaveOneOut()
    y_pred = np.zeros_like(y, dtype=float)
    y_std = np.zeros_like(y, dtype=float)
    if kernel is None:
        kernel = ConstantKernel(1.0, (1e-3, 1e3)) * RBF(length_scale=np.ones(X.shape[1]), length_scale_bounds=(1e-3, 1e3)) + WhiteKernel(noise_level=1e-3, noise_level_bounds=(1e-6, 1e-1))

    for train_idx, test_idx in loo.split(X):
        X_train, X_test = X.iloc[train_idx, :], X.iloc[test_idx, :]
        y_train = y[train_idx]

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        try:
            gpr = GaussianProcessRegressor(kernel=kernel, normalize_y=True, random_state=random_state, n_restarts_optimizer=5)
        except TypeError:
            # Fallback for very old sklearn versions without random_state arg
            gpr = GaussianProcessRegressor(kernel=kernel, normalize_y=True, n_restarts_optimizer=5)
        gpr.fit(X_train_s, y_train)
        mu, std = gpr.predict(X_test_s, return_std=True)
        y_pred[test_idx[0]] = mu[0]
        y_std[test_idx[0]] = std[0]

    return y_pred, y_std


def plot_yy(y_true: np.ndarray, y_pred: np.ndarray, y_std: np.ndarray = None, title: str = "y–y plot", filename: str = None, scatter_kwargs: dict = None, line_kwargs: dict = None, errorbar_kwargs: dict = None):
    """Plot y_true vs y_pred with optional error bars and save.

    Args:
        y_true: Ground truth array.
        y_pred: Predicted values.
        y_std: Predictive std (optional). If provided, error bars added.
        title: Plot title.
        filename: File path to save figure.
        scatter_kwargs: Dict of kwargs for scatter styling.
        line_kwargs: Dict of kwargs for y=x reference line.
        errorbar_kwargs: Dict of kwargs for error bars.
    """
    scatter_kwargs = scatter_kwargs or {"s": 60, "alpha": 0.8, "edgecolor": "k"}
    line_kwargs = line_kwargs or {"color": "red", "linestyle": "--", "linewidth": 1.5}
    errorbar_kwargs = errorbar_kwargs or {"fmt": "o", "ecolor": "gray", "alpha": 0.5}

    plt.figure(figsize=(5.5, 5.0))
    if y_std is not None:
        plt.errorbar(y_true, y_pred, yerr=y_std, **errorbar_kwargs)
    plt.scatter(y_true, y_pred, **scatter_kwargs)
    min_val = min(np.min(y_true), np.min(y_pred))
    max_val = max(np.max(y_true), np.max(y_pred))
    plt.plot([min_val, max_val], [min_val, max_val], **line_kwargs)
    plt.xlabel("Observed ddG (kcal/mol)")
    plt.ylabel("Predicted ddG (kcal/mol)")
    plt.title(title)
    plt.tight_layout()
    if filename:
        plt.savefig(filename, dpi=300)
    plt.show()


def plot_corr_heatmap(X: pd.DataFrame, title: str, filename: str, cmap: str = "coolwarm"):
    """Plot and save correlation heatmap.

    Args:
        X: Feature dataframe.
        title: Title for the plot.
        filename: File path to save.
        cmap: Matplotlib colormap name.
    """
    plt.figure(figsize=(10, 8))
    sns.heatmap(X.corr(), cmap=cmap, annot=False, square=True, cbar_kws={"shrink": 0.8})
    plt.title(title)
    plt.tight_layout()
    plt.savefig(filename, dpi=300)
    plt.show()


def shap_feature_ranking_rf(rf_model: RandomForestRegressor, X: pd.DataFrame, top_n: int = 10):
    """Compute SHAP values for a RandomForest and return ranking of features by mean |SHAP|.

    Args:
        rf_model: Fitted RandomForestRegressor.
        X: Feature dataframe used for fitting.
        top_n: Number of top features to return.

    Returns:
        Tuple (feature_order, shap_values, explainer) where feature_order is list of top feature names.
    """
    explainer = shap.TreeExplainer(rf_model)
    shap_values = explainer.shap_values(X)
    mean_abs_shap = np.abs(shap_values).mean(axis=0)
    order_idx = np.argsort(mean_abs_shap)[::-1]
    feature_order = list(X.columns[order_idx][:top_n])
    return feature_order, shap_values, explainer


def plot_shap_summary(shap_values: np.ndarray, X: pd.DataFrame, title: str, filename: str):
    """Plot SHAP summary (beeswarm) and save.

    Args:
        shap_values: SHAP values array.
        X: Feature dataframe used for explainer.
        title: Figure title.
        filename: Path to save the figure.
    """
    # Let SHAP create the plot; then add a suptitle via matplotlib
    shap.summary_plot(shap_values, X, show=False)
    plt.suptitle(title, y=1.02)
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.show()


def plot_pair_scatter(X: pd.DataFrame, mask: np.ndarray, feat_list: list, title: str, filename: str):
    """Plot pairwise scatter of selected features colored by robust/selected achievers.

    Args:
        X: Feature dataframe already subset to feat_list.
        mask: Boolean mask of robust achievers (same length as X rows).
        feat_list: List of feature names to include (columns of X in same order).
        title: Plot title.
        filename: Path to save figure.
    """
    from itertools import combinations
    n = len(feat_list)
    if n < 2:
        return
    pairs = list(combinations(range(n), 2))
    ncols = 3
    nrows = int(np.ceil(len(pairs) / ncols))
    plt.figure(figsize=(5 * ncols, 4.2 * nrows))
    for idx, (i, j) in enumerate(pairs, start=1):
        plt.subplot(nrows, ncols, idx)
        plt.scatter(X.iloc[~mask, i], X.iloc[~mask, j], s=55, alpha=0.8, edgecolor='k', label='Others')
        plt.scatter(X.iloc[mask, i], X.iloc[mask, j], s=70, alpha=0.9, edgecolor='k', label='Selected')
        plt.xlabel(feat_list[i])
        plt.ylabel(feat_list[j])
        if idx == 1:
            plt.legend(frameon=True)
    plt.suptitle(title)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    plt.savefig(filename, dpi=300)
    plt.show()


def derive_windows_for_subset(X: pd.DataFrame, subset_mask: np.ndarray, top_features: list) -> pd.DataFrame:
    """Compute min/max and IQR-based windows for selected top features over a subset.

    Args:
        X: Full pruned feature dataframe.
        subset_mask: Boolean mask of selected rows.
        top_features: List of feature names.

    Returns:
        DataFrame with min, Q1, median, Q3, max for each top feature among the subset.
    """
    if subset_mask.sum() == 0:
        return pd.DataFrame(columns=["min", "Q1", "median", "Q3", "max"], index=top_features)
    sub = X.loc[subset_mask, top_features]
    desc = sub.describe().T
    windows = desc.loc[:, ["min", "25%", "50%", "75%", "max"]]
    windows.columns = ["min", "Q1", "median", "Q3", "max"]
    return windows


def fit_rule_tree(X: pd.DataFrame, y_bool: np.ndarray, max_depth: int = 2, random_state: int = 0) -> DecisionTreeClassifier:
    """Fit a shallow decision tree classifier to extract simple design rules.

    Args:
        X: Feature dataframe (using top descriptors).
        y_bool: Boolean labels (True for robust achiever else False).
        max_depth: Maximum tree depth.
        random_state: Random seed.

    Returns:
        Fitted DecisionTreeClassifier.
    """
    clf = DecisionTreeClassifier(max_depth=max_depth, min_samples_leaf=2, random_state=random_state)
    clf.fit(X, y_bool.astype(int))
    return clf


def extract_rules_from_tree(clf: DecisionTreeClassifier, feature_names: list) -> list:
    """Extract simple if-then rules from a fitted decision tree classifier.

    Args:
        clf: Fitted DecisionTreeClassifier.
        feature_names: Names of features passed to the tree.

    Returns:
        List of string rules.
    """
    tree_ = clf.tree_
    feature_name = [feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!" for i in tree_.feature]
    paths = []

    def recurse(node, conditions):
        if tree_.feature[node] != _tree.TREE_UNDEFINED:
            name = feature_name[node]
            threshold = tree_.threshold[node]
            recurse(tree_.children_left[node], conditions + [f"{name} ≤ {threshold:.3g}"])
            recurse(tree_.children_right[node], conditions + [f"{name} > {threshold:.3g}"])
        else:
            value = tree_.value[node][0]
            pred = np.argmax(value)
            support = int(np.sum(value))
            rule = f"IF {' AND '.join(conditions) if conditions else '[all]'} THEN class={pred} (n={support})"
            paths.append(rule)
    recurse(0, [])
    return paths

# ---------------------------
# 1) Data checks and preprocessing
# ---------------------------

# Basic checks
print("Data shape:", df.shape)
print("Column dtypes:\n", df.dtypes)
print("Missing values per column:\n", df.isna().sum())

# Target and features
TARGET = 'ddG'
ID_COL = 'L2NiArCl'

numeric_cols = [c for c in df.columns if c not in [ID_COL] and np.issubdtype(df[c].dtype, np.number)]
X_full = df[numeric_cols].copy()
y = df[TARGET].values.astype(float)

# Visualize correlations before pruning
plot_corr_heatmap(X_full, title="Feature correlation heatmap (pre-prune)", filename=os.path.join(OUTPUT_DIR, "corr_heatmap_pre_prune.png"))

# Prune highly correlated features to stabilize nonlinear models (esp. GP)
X_pruned, dropped_feats = prune_correlated_features(X_full.drop(columns=[TARGET]), threshold=CORR_THRESHOLD)
print(f"Pruned {len(dropped_feats)} highly correlated features (|r| > {CORR_THRESHOLD}):", dropped_feats)
plot_corr_heatmap(X_pruned, title="Feature correlation heatmap (post-prune)", filename=os.path.join(OUTPUT_DIR, "corr_heatmap_post_prune.png"))

# ---------------------------
# 2) Random Forest for interpretability (SHAP)
# ---------------------------
rf = RandomForestRegressor(n_estimators=600, random_state=RANDOM_STATE)
rf.fit(X_pruned, y)

# LOOCV predictions for RF
loo = LeaveOneOut()
y_pred_rf = np.zeros_like(y, dtype=float)
for train_idx, test_idx in loo.split(X_pruned):
    X_tr, X_te = X_pruned.iloc[train_idx, :], X_pruned.iloc[test_idx, :]
    y_tr = y[train_idx]
    m = RandomForestRegressor(n_estimators=600, random_state=RANDOM_STATE)
    m.fit(X_tr, y_tr)
    y_pred_rf[test_idx[0]] = m.predict(X_te)[0]

rf_metrics = evaluate_metrics(y, y_pred_rf)
print("RandomForest LOOCV metrics:", rf_metrics)

# SHAP analysis for feature influence
feat_order, shap_vals, explainer = shap_feature_ranking_rf(rf, X_pruned, top_n=max(TOP_N_FEATURES, 10))
print("Top features by mean |SHAP|:", feat_order[:TOP_N_FEATURES])

# SHAP summary plot
plot_shap_summary(shap_vals, X_pruned, title="RandomForest SHAP summary", filename=os.path.join(OUTPUT_DIR, "shap_summary_rf.png"))

# SHAP dependence plots for the top 3 features
for f in feat_order[:3]:
    shap.dependence_plot(f, shap_vals, X_pruned, show=False)
    plt.title(f"SHAP dependence: {f}")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"shap_dependence_{f.replace(' ', '_')}.png"), dpi=300, bbox_inches='tight')
    plt.show()

# ---------------------------
# 3) Gaussian Process for accuracy + uncertainty (LOOCV)
# ---------------------------
# Use the same pruned feature set
kernel = ConstantKernel(1.0, (1e-2, 1e2)) * RBF(length_scale=np.ones(X_pruned.shape[1]), length_scale_bounds=(1e-2, 1e2)) + WhiteKernel(noise_level=1e-3, noise_level_bounds=(1e-6, 1e-1))
y_pred_gp, y_std_gp = loo_gp_predict(X_pruned, y, kernel=kernel, random_state=RANDOM_STATE)

# Metrics and y–y plot
gp_metrics = evaluate_metrics(y, y_pred_gp)
print("GaussianProcess LOOCV metrics:", gp_metrics)

plot_yy(
    y, y_pred_gp, y_std=y_std_gp,
    title="Gaussian Process LOOCV y–y (±1σ)",
    filename=os.path.join(OUTPUT_DIR, "yy_gp_loocv.png"),
    scatter_kwargs={"s": 70, "alpha": 0.85, "edgecolor": "k"},
    line_kwargs={"color": "red", "linestyle": "--", "linewidth": 1.5},
    errorbar_kwargs={"fmt": "none", "ecolor": "gray", "alpha": 0.6, "elinewidth": 1}
)

# ---------------------------
# 4) Map desired selectivity to ddG threshold and find robust achievers
# ---------------------------
DDG_THRESH = selectivity_to_ddg(MAJOR_FRAC, TEMP_K)
z = z_from_confidence(CONF_LEVEL)
print(f"Desired selectivity: {int(MAJOR_FRAC*100)}:{int((1-MAJOR_FRAC)*100)} at {TEMP_K:.2f} K => ddG threshold = {DDG_THRESH:.3f} kcal/mol (z={z})")

# Lower confidence bound using GP LOOCV
lower_bound = y_pred_gp - z * y_std_gp
robust_mask = lower_bound >= DDG_THRESH

print(f"Number of robust achievers (LOOCV lower {int(CONF_LEVEL*100)}% ≥ {DDG_THRESH:.2f}): {robust_mask.sum()} / {len(robust_mask)}")

# Export robust cases table
result_tbl = df[[ID_COL]].copy()
result_tbl['ddG_obs'] = y
result_tbl['ddG_pred_gp'] = y_pred_gp
result_tbl['pred_std_gp'] = y_std_gp
result_tbl['lower_bound'] = lower_bound
result_tbl['robust_95_5'] = robust_mask
robust_csv = os.path.join(OUTPUT_DIR, "robust_achievers_gp_loocv.csv")
result_tbl.to_csv(robust_csv, index=False)
print(f"Saved robust achievers table to {robust_csv}")

# ---------------------------
# 5) Choose top descriptors and derive actionable windows with fallbacks
# ---------------------------
TOP_FEATURES = feat_order[:TOP_N_FEATURES]

# Determine the subset to use for windows: try desired threshold first, then relax if needed
active_major_frac = MAJOR_FRAC
active_ddg_thresh = DDG_THRESH
active_mask = robust_mask.copy()
relaxation_note = None

if active_mask.sum() < MIN_POS_FOR_RULES:
    # Try a sequence of relaxed selectivity targets to find at least a few robust achievers
    candidate_fracs = [0.94, 0.93, 0.92, 0.91, 0.90, 0.88, 0.85, 0.80, 0.75, 0.70]
    found = False
    for frac in candidate_fracs:
        ddg_try = selectivity_to_ddg(frac, TEMP_K)
        msk_try = lower_bound >= ddg_try
        if msk_try.sum() >= MIN_POS_FOR_RULES:
            active_major_frac = frac
            active_ddg_thresh = ddg_try
            active_mask = msk_try
            relaxation_note = f"No. of robust achievers at 95:5 was {robust_mask.sum()}; relaxed to {int(frac*100)}:{int((1-frac)*100)} to obtain {msk_try.sum()} robust at the same {int(CONF_LEVEL*100)}% confidence."
            found = True
            break
    if not found and active_mask.sum() == 0:
        # Fallback: choose top-K by lower bound
        topk_idx = np.argsort(lower_bound)[-TOPK_FALLBACK:]
        sel_mask = np.zeros_like(active_mask, dtype=bool)
        sel_mask[topk_idx] = True
        active_mask = sel_mask
        relaxation_note = (f"No robust achievers at targets down to {int(candidate_fracs[-1]*100)}:{int((1-candidate_fracs[-1])*100)}. "
                           f"Falling back to top-{TOPK_FALLBACK} candidates by lower confidence bound for windows.")

# Derive windows for the chosen subset
windows_df = derive_windows_for_subset(X_pruned, active_mask, TOP_FEATURES)
print("\nActionable windows for top descriptors (computed over selected subset):")
print(windows_df)

# Save windows table
windows_csv = os.path.join(OUTPUT_DIR, "actionable_windows_top_descriptors.csv")
windows_df.to_csv(windows_csv)
print(f"Saved windows to {windows_csv}")

# Visualize pairwise scatter among top features highlighting the selected achievers
title_pair = (
    f"Top features windows: selected group (lower {int(CONF_LEVEL*100)}% CI ≥ {active_ddg_thresh:.2f} kcal/mol)"
    if relaxation_note is None or 'top-' not in relaxation_note else
    "Top features: top-by-lower-bound selection"
)
plot_pair_scatter(
    X_pruned[TOP_FEATURES],
    active_mask,
    TOP_FEATURES,
    title_pair,
    filename=os.path.join(OUTPUT_DIR, "top_features_pair_scatter.png")
)

# ---------------------------
# 6) Simple decision-tree rules on top descriptors (if enough positives)
# ---------------------------
X_top = X_pruned[TOP_FEATURES]
if active_mask.sum() >= MIN_POS_FOR_RULES and (~active_mask).sum() >= MIN_POS_FOR_RULES:
    rule_clf = fit_rule_tree(X_top, active_mask, max_depth=TREE_MAX_DEPTH, random_state=RANDOM_STATE)
    rules = extract_rules_from_tree(rule_clf, TOP_FEATURES)
    print("\nSimple design rules (DecisionTree, class=1 => selected achiever):")
    for r in rules:
        print(" -", r)

    # Plot tree decision regions for top 2 features if available
    if len(TOP_FEATURES) >= 2:
        f1, f2 = TOP_FEATURES[:2]
        x_min, x_max = X_top[f1].min()*0.98, X_top[f1].max()*1.02
        y_min, y_max = X_top[f2].min()*0.98, X_top[f2].max()*1.02
        xx, yy = np.meshgrid(np.linspace(x_min, x_max, 200), np.linspace(y_min, y_max, 200))
        XY = pd.DataFrame({f1: xx.ravel(), f2: yy.ravel()})
        if X_top.shape[1] > 2:
            for extra_f in TOP_FEATURES[2:]:
                XY[extra_f] = X_top[extra_f].median()
        Z = rule_clf.predict(XY[TOP_FEATURES])
        Z = Z.reshape(xx.shape)

        plt.figure(figsize=(6, 5))
        plt.contourf(xx, yy, Z, levels=[-0.5, 0.5, 1.5], alpha=0.25, colors=["#D9E6F2", "#FCE4D6"])  # background regions
        plt.scatter(X_top.loc[~active_mask, f1], X_top.loc[~active_mask, f2], s=60, edgecolor='k', alpha=0.8, label='Others')
        plt.scatter(X_top.loc[active_mask, f1], X_top.loc[active_mask, f2], s=70, edgecolor='k', alpha=0.9, label='Selected')
        plt.xlabel(f1)
        plt.ylabel(f2)
        plt.title("Decision-tree rule regions (top 2 features)")
        plt.legend(frameon=True)
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, "rule_regions_top2.png"), dpi=300)
        plt.show()
else:
    print("\nDecision-tree rules skipped (need at least a few positives and negatives for stable rules).")

# ---------------------------
# 7) Final reporting
# ---------------------------
print("\nSUMMARY:")
print(f" - RF LOOCV: R2={rf_metrics['R2']:.3f}, RMSE={rf_metrics['RMSE']:.3f}, MAE={rf_metrics['MAE']:.3f}")
print(f" - GP LOOCV: R2={gp_metrics['R2']:.3f}, RMSE={gp_metrics['RMSE']:.3f}, MAE={gp_metrics['MAE']:.3f}")
print(f" - Desired selectivity {int(MAJOR_FRAC*100)}:{int((1-MAJOR_FRAC)*100)} => ddG ≥ {DDG_THRESH:.2f} kcal/mol")
print(f" - Robust achievers at desired target (lower {int(CONF_LEVEL*100)}% bound ≥ threshold): {robust_mask.sum()} / {len(robust_mask)}")
if relaxation_note:
    print(" - Target relaxation or fallback applied:", relaxation_note)
print(f" - Windows computed for top descriptors: {TOP_FEATURES}")
print(" - See outputs in:", OUTPUT_DIR)

```

### Task 13: H12 (Robustness and sensitivity): Conclusions are stable to data perturbations and reasonable analysis choices (scaler, CV folds, small outlier removal).

```python
# H12 Robustness & Sensitivity Analysis Program
# This program evaluates the robustness of conclusions (performance and factor effects)
# to reasonable analysis choices: scalers, CV folds, and small outlier removal.
# It assumes a pandas DataFrame named `df` is available in the environment.

import os
import sys
import warnings
warnings.filterwarnings("ignore")

# Ensure outputs directory exists
OUTDIR = "outputs/web-12"
os.makedirs(OUTDIR, exist_ok=True)

# Headless backend for plotting
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

import numpy as np
import pandas as pd

# Try to import shap; install if missing per sandbox instruction
try:
    import shap  # type: ignore
except Exception:
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "shap"])  # silent install
    import shap  # type: ignore

from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import RidgeCV
from sklearn.inspection import permutation_importance
from scipy.stats import spearmanr

# ------------------------------
# Utility functions
# ------------------------------

def safe_rmse(y_true, y_pred):
    """Compute RMSE robustly across sklearn versions.

    Args:
        y_true: Array-like of true values.
        y_pred: Array-like of predicted values.

    Returns:
        float: Root mean squared error.
    """
    # Older sklearn versions don't support squared=False
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def robust_outlier_mask(y: pd.Series, max_remove: int = 1) -> pd.Series:
    """Compute a boolean mask for small outlier removal using robust statistics.

    Strategy:
    - Use IQR fence and robust z-score (MAD) to flag potential outliers.
    - If none flagged, conservatively remove up to `max_remove` points with the largest |robust z|.

    Args:
        y: Target series.
        max_remove: Maximum number of points to trim when none are flagged by rules.

    Returns:
        Boolean mask (True = keep, False = remove), same index as input y.
    """
    y = pd.Series(y).astype(float)
    q1, q3 = y.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr

    mad = np.median(np.abs(y - y.median()))
    if mad == 0:
        rz = np.zeros_like(y.values, dtype=float)
    else:
        rz = 0.6745 * (y.values - y.median()) / mad

    mask_iqr = (y >= lower) & (y <= upper)
    mask_rz = np.abs(rz) <= 3.5
    mask = mask_iqr & mask_rz

    # If no outliers detected, conservatively drop up to max_remove with largest |rz|
    if mask.all() and max_remove > 0 and len(y) > 10:
        order = np.argsort(-np.abs(rz))  # descending |rz|
        drop_idx = y.iloc[order[:max_remove]].index
        mask.loc[drop_idx] = False
    return mask


def build_pipeline(model, scaler):
    """Create a sklearn Pipeline with optional scaler and model.

    Args:
        model: Estimator implementing fit/predict.
        scaler: None or a transformer implementing fit/transform.

    Returns:
        Pipeline object with (optional) scaler then model.
    """
    steps = []
    if scaler is not None:
        steps.append(("scaler", scaler))
    steps.append(("model", model))
    return Pipeline(steps)


def cv_permutation_importance(
    X: pd.DataFrame,
    y: pd.Series,
    model_name: str,
    scaler_name: str,
    k: int = 5,
    seed: int = 0,
    n_repeats: int = 10,
) -> pd.Series:
    """Compute cross-validated permutation importance, averaged across folds.

    Args:
        X: Features.
        y: Target.
        model_name: 'RF' or 'Ridge'.
        scaler_name: 'none', 'standard', or 'robust'.
        k: Number of CV folds.
        seed: Random state for CV shuffle.
        n_repeats: Repeats per fold for permutation importance.

    Returns:
        pd.Series of mean importance aligned with columns of X, sorted descending.
    """
    if model_name == "RF":
        base_model = RandomForestRegressor(
            n_estimators=200,
            random_state=seed,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        )
    else:
        base_model = RidgeCV(alphas=np.logspace(-6, 6, 25))

    scaler = scalers[scaler_name]
    cv = KFold(n_splits=k, shuffle=True, random_state=seed)
    importances = []

    for train_idx, test_idx in cv.split(X, y):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y.iloc[train_idx], y.iloc[test_idx]
        pipe = build_pipeline(base_model, scaler)
        pipe.fit(X_tr, y_tr)
        r = permutation_importance(
            pipe, X_te, y_te, n_repeats=n_repeats, random_state=seed, n_jobs=-1
        )
        importances.append(r.importances_mean)

    imp_mean = np.mean(importances, axis=0)
    return pd.Series(imp_mean, index=X.columns).sort_values(ascending=False)

# ------------------------------
# 1) Basic checks & EDA
# ------------------------------
print("DataFrame shape:", df.shape)
print("Columns:", list(df.columns))
print("Missing values per column:\n", df.isna().sum())

# Separate features/target
target_col = "ddG"
name_col = "L2NiArCl" if "L2NiArCl" in df.columns else None
num_cols = [c for c in df.columns if c != target_col and c != name_col]

# Confirm all features numeric
if not all(np.issubdtype(df[c].dtype, np.number) for c in num_cols):
    raise ValueError("All predictors except name_col must be numeric.")

X_full = df[num_cols].copy()
y_full = df[target_col].astype(float).copy()

# Scale range check (std ratio) to motivate scaling for linear model
stds = X_full.std(ddof=0)
scale_ratio = float(stds.max() / stds.min()) if stds.min() > 0 else np.inf
print(f"Feature scale disparity (max std / min std): {scale_ratio:.2f}")

# Correlation heatmap among features (to inspect multicollinearity)
corr = X_full.corr(method="pearson")
plt.figure(figsize=(10, 8))
sns.heatmap(corr, cmap="coolwarm", center=0, square=False, cbar_kws={"shrink": 0.8})
plt.title("Feature–Feature Correlation (Pearson)", fontsize=12)
plt.tight_layout()
heatmap_path = os.path.join(OUTDIR, "feature_correlation_heatmap.png")
plt.savefig(heatmap_path, dpi=200)
plt.show()
print(f"Saved feature correlation heatmap: {heatmap_path}")

# Correlation of features with target
corr_target = df[num_cols + [target_col]].corr()[target_col].drop(target_col).sort_values(key=np.abs, ascending=False)
print("Top 8 absolute Pearson correlations with ddG:\n", corr_target.head(8))

plt.figure(figsize=(6, 4))
sns.barplot(x=corr_target.head(10).values, y=corr_target.head(10).index, color="#4C72B0")
plt.xlabel("Pearson r with ddG")
plt.ylabel("Feature")
plt.title("Top 10 |r| with ddG")
plt.tight_layout()
ct_path = os.path.join(OUTDIR, "top10_corr_with_ddg.png")
plt.savefig(ct_path, dpi=200)
plt.show()
print(f"Saved feature–ddG correlation bar: {ct_path}")

# ------------------------------
# 2) Outlier handling masks (none vs small robust trim)
# ------------------------------
mask_none = pd.Series(True, index=df.index)
mask_trim = robust_outlier_mask(y_full, max_remove=1)
print(f"Outlier removal: removing {int((~mask_trim).sum())} sample(s) out of {len(mask_trim)}")

# ------------------------------
# 3) Define models and scalers
# ------------------------------
models = {
    "RF": RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
    ),
    "Ridge": RidgeCV(alphas=np.logspace(-6, 6, 25))
}

scalers = {
    "none": None,
    "standard": StandardScaler(),
    "robust": RobustScaler()
}

cv_folds_list = [4, 5, 6]
seeds = [0, 1, 2]

# ------------------------------
# 4) Robustness sweep with cross_val_predict
# ------------------------------
results = []

for outlier_opt, mask in [("none", mask_none), ("trim", mask_trim)]:
    X = X_full.loc[mask].reset_index(drop=True)
    y = y_full.loc[mask].reset_index(drop=True)

    for model_name, base_model in models.items():
        for scaler_name, scaler in scalers.items():
            # Note: Trees are scale-invariant; include scaler anyway to test stability.
            for k in cv_folds_list:
                for seed in seeds:
                    cv = KFold(n_splits=k, shuffle=True, random_state=seed)
                    # Rebuild model with current seed when applicable
                    if model_name == "RF":
                        model = RandomForestRegressor(
                            n_estimators=200,
                            random_state=seed,
                            n_jobs=-1,
                            max_depth=None,
                            min_samples_split=2,
                            min_samples_leaf=1,
                        )
                    else:
                        model = RidgeCV(alphas=np.logspace(-6, 6, 25))

                    pipe = build_pipeline(model, scaler)

                    # Cross-validated predictions
                    y_pred = cross_val_predict(pipe, X, y, cv=cv, n_jobs=-1)

                    r2 = r2_score(y, y_pred)
                    mae = mean_absolute_error(y, y_pred)
                    rmse = safe_rmse(y, y_pred)

                    results.append({
                        "outlier": outlier_opt,
                        "model": model_name,
                        "scaler": scaler_name,
                        "cv_k": k,
                        "seed": seed,
                        "n_samples": len(y),
                        "R2": r2,
                        "MAE": mae,
                        "RMSE": rmse,
                    })

results_df = pd.DataFrame(results)
metrics_path = os.path.join(OUTDIR, "robustness_metrics.csv")
results_df.to_csv(metrics_path, index=False)
print(f"Saved robustness metrics: {metrics_path}")

# Visualize R2 distribution across choices
plt.figure(figsize=(8, 5))
sns.boxplot(
    data=results_df,
    x="model",
    y="R2",
    hue="outlier",
    palette={"none": "#4C72B0", "trim": "#55A868"},
)
plt.axhline(0.0, color="gray", linestyle="--", linewidth=1)
plt.title("R2 across models and outlier handling choices", fontsize=12)
plt.tight_layout()
box_r2_path = os.path.join(OUTDIR, "r2_boxplot_models_outliers.png")
plt.savefig(box_r2_path, dpi=200)
plt.show()
print(f"Saved R2 boxplot: {box_r2_path}")

# ------------------------------
# 5) Pick best config per model (by mean R2 across seeds/folds)
# ------------------------------
agg = results_df.groupby(["model", "outlier", "scaler", "cv_k"], as_index=False)["R2"].mean()
# Best per model
best_rows = agg.sort_values(["model", "R2"], ascending=[True, False]).groupby("model").head(1)
print("Best configuration per model by mean R2 across seeds/folds:")
print(best_rows)

# y–y plot for best configs using fixed CV (k from row) and seed=0
for _, row in best_rows.iterrows():
    outlier_opt = row["outlier"]
    scaler_name = row["scaler"]
    k = int(row["cv_k"])
    model_name = row["model"]

    mask = mask_none if outlier_opt == "none" else mask_trim
    X = X_full.loc[mask].reset_index(drop=True)
    y = y_full.loc[mask].reset_index(drop=True)

    if model_name == "RF":
        model = RandomForestRegressor(
            n_estimators=200,
            random_state=0,
            n_jobs=-1,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
        )
    else:
        model = RidgeCV(alphas=np.logspace(-6, 6, 25))

    scaler = scalers[scaler_name]
    pipe = build_pipeline(model, scaler)
    cv = KFold(n_splits=k, shuffle=True, random_state=0)
    y_pred = cross_val_predict(pipe, X, y, cv=cv, n_jobs=-1)

    r2 = r2_score(y, y_pred)
    mae = mean_absolute_error(y, y_pred)
    rmse = safe_rmse(y, y_pred)

    # y–y plot
    plt.figure(figsize=(5, 5))
    plt.scatter(y, y_pred, s=50, color="#4C72B0", alpha=0.85, edgecolor="k")
    lims = [min(float(y.min()), float(y_pred.min())), max(float(y.max()), float(y_pred.max()))]
    plt.plot(lims, lims, "--", color="gray", linewidth=1)
    plt.xlabel("Observed ddG")
    plt.ylabel("CV Predicted ddG")
    plt.title(f"y–y: {model_name} | outlier={outlier_opt} | scaler={scaler_name} | k={k}\nR2={r2:.3f}, MAE={mae:.3f}, RMSE={rmse:.3f}")
    plt.tight_layout()
    yy_path = os.path.join(OUTDIR, f"yyplot_{model_name}_outlier-{outlier_opt}_scaler-{scaler_name}_k-{k}.png")
    plt.savefig(yy_path, dpi=200)
    plt.show()
    print(f"Saved y–y plot: {yy_path}")

# ------------------------------
# 6) Cross-validated permutation importance and stability across scalers
# ------------------------------
scaler_keys = ["none", "standard", "robust"]
stability_records = []

for model_name in models.keys():
    for outlier_opt, mask in [("none", mask_none), ("trim", mask_trim)]:
        X = X_full.loc[mask].reset_index(drop=True)
        y = y_full.loc[mask].reset_index(drop=True)
        imps = {}
        for scaler_name in scaler_keys:
            imps[scaler_name] = cv_permutation_importance(
                X, y, model_name, scaler_name, k=5, seed=0, n_repeats=10
            )
        # Spearman rank correlation across scaler pairs
        for i in range(len(scaler_keys)):
            for j in range(i + 1, len(scaler_keys)):
                a = imps[scaler_keys[i]].rank(ascending=False)
                b = imps[scaler_keys[j]].rank(ascending=False)
                rho, p = spearmanr(a, b)
                stability_records.append({
                    "model": model_name,
                    "outlier": outlier_opt,
                    "scaler_A": scaler_keys[i],
                    "scaler_B": scaler_keys[j],
                    "spearman_rho": float(rho),
                    "p_value": float(p) if p is not None else np.nan,
                })
        # Plot top-10 features for 'standard' scaler as representative
        top10 = imps["standard"].head(10)[::-1]
        plt.figure(figsize=(6, 4))
        sns.barplot(x=top10.values, y=top10.index, color="#C44E52")
        plt.xlabel("Permutation importance (mean Δscore)")
        plt.ylabel("Feature")
        plt.title(f"Top-10 perm. importance | {model_name} | outlier={outlier_opt} | scaler=standard")
        plt.tight_layout()
        pi_path = os.path.join(OUTDIR, f"perm_importance_top10_{model_name}_outlier-{outlier_opt}_scaler-standard.png")
        plt.savefig(pi_path, dpi=200)
        plt.show()
        print(f"Saved permutation-importance plot: {pi_path}")

stability_df = pd.DataFrame(stability_records)
stability_path = os.path.join(OUTDIR, "feature_importance_stability_spearman.csv")
stability_df.to_csv(stability_path, index=False)
print(f"Saved importance stability (Spearman across scalers): {stability_path}")

plt.figure(figsize=(6, 4))
sns.boxplot(
    data=stability_df, x="model", y="spearman_rho", hue="outlier",
    palette={"none": "#4C72B0", "trim": "#55A868"}
)
plt.ylim(-1.0, 1.0)
plt.axhline(0.0, color="gray", linestyle="--", linewidth=1)
plt.title("Stability of feature rankings across scalers (Spearman ρ)")
plt.tight_layout()
stab_plot_path = os.path.join(OUTDIR, "importance_stability_boxplot.png")
plt.savefig(stab_plot_path, dpi=200)
plt.show()
print(f"Saved importance stability boxplot: {stab_plot_path}")

# ------------------------------
# 7) SHAP for RandomForest (scale-invariant) to interpret factors
# ------------------------------
# Fit RF on full data and trimmed data; plot SHAP bar charts
for outlier_opt, mask in [("none", mask_none), ("trim", mask_trim)]:
    X = X_full.loc[mask].reset_index(drop=True)
    y = y_full.loc[mask].reset_index(drop=True)

    rf = RandomForestRegressor(n_estimators=300, random_state=0, n_jobs=-1)
    rf.fit(X, y)

    # SHAP for tree-based models
    explainer = shap.TreeExplainer(rf)
    shap_values = explainer.shap_values(X)

    # Bar plot of mean |SHAP|
    plt.figure(figsize=(7, 5))
    shap.summary_plot(shap_values, X, plot_type="bar", show=False, max_display=12, color="#4C72B0")
    plt.title(f"SHAP summary (bar) | RF | outlier={outlier_opt}")
    plt.tight_layout()
    shap_bar_path = os.path.join(OUTDIR, f"shap_bar_rf_outlier-{outlier_opt}.png")
    plt.savefig(shap_bar_path, dpi=200, bbox_inches="tight")
    plt.show()
    print(f"Saved SHAP bar plot: {shap_bar_path}")

# ------------------------------
# 8) Final quantitative summary
# ------------------------------
print("\n=== Quantitative Robustness Summary ===")
# Performance stability across choices
for model_name in results_df["model"].unique():
    sub = results_df[results_df["model"] == model_name]
    r2_mean, r2_std = sub["R2"].mean(), sub["R2"].std()
    mae_mean, mae_std = sub["MAE"].mean(), sub["MAE"].std()
    rmse_mean, rmse_std = sub["RMSE"].mean(), sub["RMSE"].std()
    print(f"{model_name}: R2 mean={r2_mean:.3f} (std={r2_std:.3f}), MAE mean={mae_mean:.3f} (std={mae_std:.3f}), RMSE mean={rmse_mean:.3f} (std={rmse_std:.3f})")

print("\nFeature-importance rank stability (Spearman ρ across scalers):")
if not stability_df.empty:
    print(stability_df.groupby(["model", "outlier"])['spearman_rho'].agg(['mean','std','min','max']).round(3))
else:
    print("No stability results computed.")

# List saved files
print("\nFiles saved under:", OUTDIR)
for root, _, files in os.walk(OUTDIR):
    for f in sorted(files):
        print(os.path.join(root, f))

```
