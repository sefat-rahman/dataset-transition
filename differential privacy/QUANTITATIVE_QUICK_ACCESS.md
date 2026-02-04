# 📊 QUANTITATIVE RESULTS - QUICK ACCESS

## 📁 File Locations

All results are in: `Quantitative_Results/`

### Text Reports (EASY TO READ) ✨
```
Quantitative_Results/text_reports/
├── big_slant_metrics.txt      ← One file per dataset
├── bullseye_metrics.txt       ← Contains ALL metrics for that dataset
├── circle_metrics.txt         ← All 6 displacements × 3 optimizations
├── dino_metrics.txt
└── ... (17 files total)
```

### CSV Files (FOR ANALYSIS) 📈
```
Quantitative_Results/
├── comprehensive_metrics.csv       ← ALL 306 results (use for full analysis)
├── metrics_1.0pct.csv             ← All datasets at 1% displacement
├── metrics_2.5pct.csv
├── metrics_5.0pct.csv
├── metrics_10.0pct.csv
├── metrics_15.0pct.csv
├── metrics_20.0pct.csv            ← All datasets at 20% displacement
├── metrics_density.csv            ← All density optimization results
├── metrics_statistical.csv
└── metrics_topological.csv
```

## 🚀 Quick Commands

### Open a Dataset Report
```powershell
notepad "Quantitative_Results\text_reports\dino_metrics.txt"
```

### Open the Text Reports Folder
```powershell
explorer "Quantitative_Results\text_reports"
```

### Open CSV in Excel
```powershell
start "Quantitative_Results\comprehensive_metrics.csv"
```

### Compare Two Datasets
```powershell
notepad "Quantitative_Results\text_reports\circle_metrics.txt"
notepad "Quantitative_Results\text_reports\star_metrics.txt"
```

## 📋 Available Datasets

All 17 datasets have text reports:

| Dataset | File |
|---------|------|
| Big Slant | `big_slant_metrics.txt` |
| Bullseye | `bullseye_metrics.txt` |
| Circle | `circle_metrics.txt` |
| Dino | `dino_metrics.txt` |
| Dots | `dots_metrics.txt` |
| Down Parab | `down_parab_metrics.txt` |
| High Lines | `high_lines_metrics.txt` |
| H Lines | `h_lines_metrics.txt` |
| Random | `random_metrics.txt` |
| Rando | `rando_metrics.txt` |
| Slant | `slant_metrics.txt` |
| Slant Down | `slant_down_metrics.txt` |
| Slant Up | `slant_up_metrics.txt` |
| Star | `star_metrics.txt` |
| V Lines | `v_lines_metrics.txt` |
| Wide Lines | `wide_lines_metrics.txt` |
| X | `x_metrics.txt` |

## 🎯 What's in Each Text Report?

### Structure
1. **Header** - Dataset name
2. **6 Displacement Sections** (1%, 2.5%, 5%, 10%, 15%, 20%)
   - Each section has **3 optimization types**:
     - DENSITY optimization
     - STATISTICAL optimization
     - TOPOLOGICAL optimization
3. **Summary** - Averages and best performing methods

### Metrics per Optimization Type
- **Topological Metrics** (9 values)
  - Persistence differences H0/H1
  - Feature count differences  
  - Bottleneck approximation
  - Cycle counts

- **Statistical Metrics** (10 values)
  - Original: mean X/Y, std X/Y, correlation
  - Displaced: mean X/Y, std X/Y, correlation
  - Changes (Δ): all statistical differences

- **Density Metrics** (4 values)
  - Density MAE
  - Density sums and changes

- **Displacement Metrics** (6 values)
  - Mean, median, std dev
  - Min, max displacements

- **Data Info** (1 value)
  - Number of points

**Total: ~30 lines per optimization type × 3 types × 6 displacements = ~540 lines per dataset**

## 🔍 How to Find Specific Information

### Q: Which dataset preserves topology best?
**A:** Open each dataset's text file, go to SUMMARY → "Topology Preservation"

### Q: How does 5% displacement affect statistics?
**A:** Open any dataset → Find "DISPLACEMENT: 5.0%" section → Check "STATISTICAL CHANGES"

### Q: Compare density vs statistical optimization
**A:** Open any dataset → Within one displacement section, compare:
- `### DENSITY OPTIMIZATION ###`
- `### STATISTICAL OPTIMIZATION ###`

### Q: What's the best optimization for the "dino" dataset?
**A:** 
```powershell
notepad "Quantitative_Results\text_reports\dino_metrics.txt"
```
Scroll to bottom → SUMMARY → BEST PERFORMING OPTIMIZATION

### Q: Get all 10% displacement results for Excel analysis
**A:**
```powershell
start "Quantitative_Results\metrics_10.0pct.csv"
```

## 📊 Metrics Interpretation

### ✅ Good Values (indicating preservation)

| Metric | Good Value | Meaning |
|--------|-----------|---------|
| `persistence_diff_h1` | < 0.01 | Topology well preserved |
| `density_mae` | < 0.05 | Density well preserved |
| `delta_correlation` | < 0.01 | Statistics well preserved |
| `feature_count_diff_h1` | 0 | No topology change |
| `delta_mean_x/y` | ≈ 0 | Mean preserved |
| `delta_std_x/y` | ≈ 0 | Spread preserved |

### ⚠️ Warning Values

| Metric | Warning | Meaning |
|--------|---------|---------|
| `persistence_diff_h1` | > 0.10 | Significant topology change |
| `density_mae` | > 0.15 | Large density changes |
| `delta_correlation` | > 0.05 | Correlation changed significantly |
| `feature_count_diff_h1` | > 5 | Many cycles lost/gained |

## 💡 Example Workflow

### 1. Overview - Start with one dataset
```powershell
notepad "Quantitative_Results\text_reports\circle_metrics.txt"
```
- Read SUMMARY section first
- Identify best optimization type
- Note key metrics

### 2. Detail - Check specific displacement
- Find "DISPLACEMENT: 5.0%" section
- Compare the 3 optimization types
- Look for trade-offs

### 3. Analysis - Excel analysis across datasets
```powershell
start "Quantitative_Results\metrics_5.0pct.csv"
```
- Sort by `persistence_diff_h1`
- Filter by `optimization_type`
- Create charts

### 4. Comparison - Compare datasets
Open multiple files:
```powershell
notepad "Quantitative_Results\text_reports\circle_metrics.txt"
notepad "Quantitative_Results\text_reports\dino_metrics.txt"
notepad "Quantitative_Results\text_reports\star_metrics.txt"
```

## 📚 Full Documentation

For detailed metric explanations and research insights:
```
docs/QUANTITATIVE_RESULTS_GUIDE.md
```

For generation summary:
```
TEXT_REPORTS_SUMMARY.md
```

## 📈 Coverage

- ✅ 17 datasets
- ✅ 6 displacement levels (1%, 2.5%, 5%, 10%, 15%, 20%)
- ✅ 3 optimization types (density, statistical, topological)
- ✅ 306 total results (17 × 6 × 3)
- ✅ 41 metrics per result
- ✅ 12,546 total quantitative metrics

**Both formats available:**
- 📄 **Text reports** for easy reading (17 files)
- 📊 **CSV files** for analysis (10 files)

---

**Ready to explore your results!** 🚀

Start with any dataset text file, or open `comprehensive_metrics.csv` for full analysis.
