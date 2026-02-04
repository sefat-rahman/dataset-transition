# Breast Cancer Dataset Analysis - Summary

## ✅ Script Created

**File**: `run_breast_cancer_analysis.py`

This script applies the **TDA Privacy Framework** to the Breast Cancer Wisconsin dataset.

---

## 📊 What It Does

### **1. Data Preparation**
- Loads `Dataset/breast_cancer_wisconsin.csv` (569 samples, 32 features)
- Extracts **radius_mean** (x-axis) and **texture_mean** (y-axis)
- Creates 2D dataset: `data/breast_cancer_2d.csv`

### **2. Analysis Configuration**
- **Targets**: 1%, 2.5%, 5%, 10% displacement
- **Method**: Pareto optimization + adaptive refinement
- **Increments**: 0.5% steps
- **Iterations**: 10 per stage
- **Output**: `results_breast_cancer/` folder

### **3. Optimization**
- **3 independent paths**: topological, statistical, density
- **Pareto front**: Balances displacement vs error
- **Adaptive refinement**: Re-perturbs weak points
- **Error tolerance**: Rejects changes >25% error spike

---

## 🚀 How to Run

### **Single Command**

```powershell
python run_breast_cancer_analysis.py
```

### **Expected Runtime**
- ~7-8 minutes for all 4 targets (569 points)
- Varies based on CPU performance

---

## 📁 Output Structure

```
results_breast_cancer/
├── ANALYSIS_SUMMARY.csv          # All stages metrics
├── displacement_1.0%/
│   ├── topological.csv           # Perturbed data (569 points)
│   ├── statistical.csv           # Perturbed data (569 points)
│   ├── density.csv               # Perturbed data (569 points)
│   └── *_comprehensive.png       # 3 visualization files
├── displacement_2.5%/
├── displacement_5.0%/
└── displacement_10.0%/
```

**Each displacement folder contains:**
- ✅ 3 CSV files (one per optimization path)
- ✅ 3 PNG visualizations (3×5 grid: scatter, PD, density, comparison)

---

## 📈 What You Get

### **CSV Files**
Each CSV contains 569 rows (same as original) with perturbed x, y coordinates:

```csv
x,y
18.1234,10.5678
20.9876,17.2345
...
```

### **Visualizations**
Each PNG shows comprehensive 3×5 grid:
- **Row 1**: Original (scatter, persistence diagram, density)
- **Row 2**: Perturbed (scatter, persistence diagram, density)
- **Row 3**: Comparison (overlay + arrows, stats, displacement)

### **Metrics File**
`ANALYSIS_SUMMARY.csv` tracks:
- Mean/median/min/max displacement per stage
- Coverage percentages
- Topological/statistical/density errors
- One row per incremental stage

---

## 🔧 Customization

### **Change Attributes**
Edit line 26-27 in `run_breast_cancer_analysis.py`:

```python
# Current: radius_mean and texture_mean
df_selected = df[['radius_mean', 'texture_mean']].copy()

# Example: Use different attributes
df_selected = df[['perimeter_mean', 'area_mean']].copy()
```

### **Change Targets**
Edit line 95:

```python
target_displacements=[2.0, 5.0, 15.0],  # Custom targets
```

### **Change Output Folder**
Edit line 101:

```python
output_dir="results_custom",
```

---

## 🎯 Use Cases

### **1. Privacy-Preserving Data Release**
- Perturb sensitive medical data while preserving structure
- Choose displacement level based on privacy needs
- Select optimization path (topological/statistical/density)

### **2. Data Augmentation**
- Generate synthetic variations of dataset
- Maintain statistical properties
- Create multiple perturbed versions

### **3. Robustness Testing**
- Test model performance on perturbed data
- Evaluate stability of algorithms
- Measure impact of noise

### **4. Visualization Comparison**
- See how perturbation affects data visually
- Compare topological features (persistence diagrams)
- Analyze density distribution changes

---

## 📋 Verification Checklist

After running, verify:

- [ ] `data/breast_cancer_2d.csv` created (569 rows, 2 columns)
- [ ] `results_breast_cancer/` folder exists
- [ ] `ANALYSIS_SUMMARY.csv` exists with multiple rows
- [ ] 4 displacement folders created (1.0%, 2.5%, 5.0%, 10.0%)
- [ ] Each folder has 3 CSV files
- [ ] Each folder has 3 PNG visualizations
- [ ] Script outputs "SUCCESS" message

---

## 📊 Key Differences from Original Framework

| Aspect | Original (data/) | Breast Cancer |
|--------|------------------|---------------|
| **Dataset** | Synthetic shapes (circle, dino, etc.) | Real medical data |
| **Points** | ~140-200 points | 569 points |
| **Attributes** | x, y (synthetic) | radius_mean, texture_mean |
| **Output** | `results/` | `results_breast_cancer/` |
| **CSV Name** | `<dataset>.csv` | `breast_cancer_2d.csv` |
| **Visualization** | Dataset name in title | "breast_cancer_2d" in title |

---

## 🔍 Example Results Interpretation

After running, check `ANALYSIS_SUMMARY.csv`:

```csv
Stage_%,MeanDisp_%,MedianDisp_%,Error_Statistical,Error_Topological,Error_Density
0.5,0.50,0.50,0.001242,0.012272,0.133600
1.0,0.77,0.77,0.003771,0.001473,0.187200
1.5,1.12,1.12,0.004123,0.002891,0.215400
...
```

**Interpretation**:
- Stage 0.5%: Mean displacement 0.50%, low errors
- Stage 1.0%: Mean displacement 0.77%, errors still controlled
- Each stage builds on previous incrementally

---

## 📞 Documentation

- **Quick Start**: `docs/BREAST_CANCER_GUIDE.md` (comprehensive guide)
- **Visualization**: `docs/VISUALIZATION_QUICK_REF.md` (how to use plots)
- **Algorithm**: `docs/ALGORITHM.md` (technical details)

---

## ✨ Features

✅ **Automatic data preparation** (extracts 2 columns from multi-feature dataset)  
✅ **Separate output folder** (doesn't mix with existing results)  
✅ **Same framework** (Pareto + adaptive refinement)  
✅ **Comprehensive visualizations** (3×5 grid with all analyses)  
✅ **Progress tracking** (ANALYSIS_SUMMARY.csv for all stages)  
✅ **Error handling** (validates dataset, checks for required columns)  
✅ **Detailed logging** (shows displacement stats, error metrics)  

---

## 🎓 Research Use

Perfect for:
- Privacy-preserving medical data release
- Differential privacy experiments
- TDA robustness analysis
- Perturbation impact studies
- Data utility vs privacy trade-offs

---

## 💡 Next Steps

1. **Run the script**: `python run_breast_cancer_analysis.py`
2. **Wait ~7 minutes**: Analysis processes all 4 targets
3. **Check results**: Open `results_breast_cancer/`
4. **View visualizations**: Open PNG files
5. **Analyze metrics**: Review `ANALYSIS_SUMMARY.csv`
6. **Compare paths**: Choose best optimization (topological/statistical/density)

---

**Status**: ✅ Script created and ready to use  
**Location**: `run_breast_cancer_analysis.py`  
**Documentation**: `docs/BREAST_CANCER_GUIDE.md`  
**Running**: Currently processing (check terminal for progress)
