# BillGuard AI - Healthcare Billing Anomaly Detection
## EXL × IIT Madras Shaastra 2027 Hackathon

**Project Focus:** Upcoding & Phantom Billing Detection using AI/ML

---

## 📚 DOCUMENTATION STRUCTURE (Reading Order)

### **🎯 Phase 1: Understanding the Problem** (3 files - ~72KB)

#### **1. Phase1-Understanding-Healthcare-Payments.md** (15KB)
**Read first!** Foundation knowledge about:
- How healthcare payments work
- ICD-10 codes (diagnoses) - What's wrong with patient
- CPT codes (procedures) - What doctor did
- CMS and healthcare regulations
- Fraud patterns overview

**Key takeaway:** Understand basic healthcare billing

---

#### **2. Phase1.2-Problem-Selection-Analysis.md** (22KB)
**Read second!** Why we chose billing anomalies:
- 3 problem options analyzed
- **Option 1: Billing Anomaly Detection** ⭐ SELECTED
  - Upcoding (60% of focus)
  - Phantom Billing (40% of focus)
- Impact: $20-30B/year problem
- Feasibility: Perfect for 48-72 hour hackathon

**Key takeaway:** Why billing anomalies is the best problem to solve

---

#### **3. Phase1.3-Competitive-Analysis.md** (35KB)
**Read third!** Competition research:
- 5 major competitors analyzed (Change Healthcare, Optum, SAS, etc.)
- Their technologies and approaches
- Gaps we can exploit (cost, explainability, accessibility)
- Our competitive advantages

**Key takeaway:** How we differentiate from $500K+ enterprise solutions

---

### **🔬 Phase 2: Research & ML Approach** (3 files - ~77KB)

#### **4. Phase2.1-Healthcare-Data-Standards.md** (30KB)
**Reference guide** - Don't read cover-to-cover:
- Detailed ICD-10 codes (70,000+ codes)
- Detailed CPT codes (E&M codes 99211-99215)
- Code validation rules
- Fraud patterns by code type

**Key takeaway:** Reference this when you need to understand specific codes

---

#### **5. Phase2.2-ML-Approaches-BillingAnomaly.md** (27KB) ⭐
**CRITICAL - Read carefully!** Our ML strategy:
- **3-Layer Detection:**
  - Layer 1: Rule-based (fast, catches 20% of fraud)
  - Layer 2: Isolation Forest (anomaly detection, +30% more)
  - Layer 3: XGBoost (ML classification, +50% more)
- Complete Python code for each layer
- Feature engineering (25 billing-specific features)
- Expected performance: 90-95% AUC-ROC

**Key takeaway:** Understand our 3-layer approach and XGBoost model

---

#### **6. Phase2.3-Data-Requirements-BillingAnomaly.md** (20KB) ⭐
**CRITICAL - Read carefully!** Data & features:
- 25 core features for billing fraud detection
  - Upcoding signals (E&M codes, amounts, peer comparison)
  - Phantom billing signals (volume, patient diversity, temporal)
- Complete synthetic data generator code (100K claims)
- Feature engineering code (production-ready)

**Key takeaway:** Know the 25 features and how to generate data

---

### **🏗️ Phase 3: Complete Solution** (1 file - ~24KB)

#### **7. Phase3-Complete-Solution-BillingAnomaly.md** (24KB) ⭐⭐⭐
**MOST IMPORTANT - Read thoroughly!** Everything you need to build:
- System architecture (simplified for hackathon)
- UI wireframes (3 screens: Dashboard, Claim Analysis, Provider Profile)
- API endpoints (3 core endpoints)
- **3-Day Implementation Timeline** (hour-by-hour breakdown)
- MVP scope (what's essential vs nice-to-have)
- Presentation talking points (what to say to judges)
- Expected results (AUC 0.92, 78% fraud detection, $42M savings)

**Key takeaway:** This is your implementation blueprint

---

### **📖 Reference: Original Plan**

#### **8. Healthcare-Payment-Integrity-Hackathon-Plan.md** (37KB)
Original comprehensive plan covering all fraud types.
- Useful as general reference
- Phase 4-9 timelines
- Prompts library
- Resources

**When to use:** Reference for general healthcare fraud knowledge

---

## 🎯 QUICK START GUIDE

### **For the Hackathon:**

**Step 1: Read these 3 files (60 min)**
1. `Phase1.2-Problem-Selection-Analysis.md` → Understand the problem
2. `Phase2.2-ML-Approaches-BillingAnomaly.md` → Understand the ML approach
3. `Phase3-Complete-Solution-BillingAnomaly.md` → Understand what to build

**Step 2: Reference as needed**
- Need code details? → Phase 2.3
- Need healthcare codes? → Phase 2.1
- Need competitive positioning? → Phase 1.3

**Step 3: Start building!**
Follow the 3-day timeline in Phase 3.

---

## 📊 TOTAL DOCUMENTATION: 8 Files (~210KB)

```
Phase 1: Understanding (3 files, ~72KB)
├── Phase1-Understanding-Healthcare-Payments.md
├── Phase1.2-Problem-Selection-Analysis.md
└── Phase1.3-Competitive-Analysis.md

Phase 2: Research (3 files, ~77KB)
├── Phase2.1-Healthcare-Data-Standards.md
├── Phase2.2-ML-Approaches-BillingAnomaly.md ⭐
└── Phase2.3-Data-Requirements-BillingAnomaly.md ⭐

Phase 3: Solution (1 file, ~24KB)
└── Phase3-Complete-Solution-BillingAnomaly.md ⭐⭐⭐

Reference:
└── Healthcare-Payment-Integrity-Hackathon-Plan.md
```

---

## 🚀 WHAT WE'RE BUILDING

**Project Name:** BillGuard AI

**Problem:** Billing fraud (upcoding + phantom billing) costs $20-30B/year

**Solution:** 3-layer AI detection system
- Rules engine (fast pre-filter)
- Anomaly detection (find unusual patterns)
- XGBoost ML (highest accuracy)
- SHAP explainability (explain "why")

**Key Metrics:**
- AUC-ROC: 0.92 (92% accuracy)
- Fraud Detection: 78% (vs 5-10% baseline)
- Processing Speed: <50ms per claim
- Annual Savings: $42M for 1M claims/year insurer

**Tech Stack:**
- Backend: Python + FastAPI
- ML: XGBoost + Isolation Forest + SHAP
- Frontend: React + Material-UI
- Data: PostgreSQL or CSV (100K synthetic claims)

**Timeline:** 48-72 hours (3 days)

---

## 📞 NEXT STEPS

1. ✅ Read Phase 3 (Complete Solution) - 20 min
2. ✅ Understand 3-day timeline
3. ✅ Start Day 1: Data generation + Model training
4. ✅ Build iteratively following the guide

**Remember:** Focus on MVP first, add features if time permits!

---

## 🎓 KEY CONCEPTS TO KNOW

**Healthcare:**
- ICD-10 = Diagnosis codes (what's wrong)
- CPT = Procedure codes (what doctor did)
- E&M codes = Office visit codes (99211-99215)
- 99215 = Highest/most expensive office visit code ($225)
- Upcoding = Billing 99215 when should be 99213 ($110)

**ML:**
- XGBoost = Best ML for tabular/structured data
- Isolation Forest = Anomaly detection algorithm
- SHAP = Explainability method (shows feature contributions)
- AUC-ROC = Model accuracy metric (0.9+ is excellent)
- Imbalanced data = Fraud is rare (5%), need special handling

**Users:**
- Claims Processor = Daily user, processes 100-500 claims/day
- Fraud Investigator = Investigates flagged claims
- Manager = Views analytics and reports

---

**Good luck with your hackathon! 🚀**

**Last Updated:** December 24, 2026
