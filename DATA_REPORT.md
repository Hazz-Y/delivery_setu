# DeliverySetu Data Report

## 1. Data Sources Overview
The system aggregates data from three primary Aadhaar-related datasets provided by UIDAI (simulated/public versions). These datasets tracked at the **State/District** level over time.

### A. Enrolment Data
Tracks new Aadhaar generation. High volumes here indicate population growth or new market entry.
*   **File Pattern**: `api_data_aadhar_enrolment_*.csv`
*   **Granularity**: Daily records per Pincode (Aggregated to District).

| Attribute Name | Data Type | Description |
| :--- | :--- | :--- |
| `Date` | Date | The date of the enrolment record. |
| `State` | String | State name (e.g., "Maharashtra"). |
| `District` | String | District name (e.g., "Pune"). |
| `Pincode` | Integer | 6-digit postal code. |
| `Age_0_5` | Integer | Count of new enrolments for children (0-5 years). |
| `Age_5_17` | Integer | Count of new enrolments for minors (5-17 years). |
| `Age_18_Greater`| Integer | Count of new enrolments for adults (18+ years). |

### B. Demographic Update Data
Tracks updates to demographic details (Name, Address, Mobile, Gender, DOB). High volumes often indicate migration or instability.
*   **File Pattern**: `api_data_aadhar_demographic_*.csv`
*   **Granularity**: Daily records per Pincode.

| Attribute Name | Data Type | Description |
| :--- | :--- | :--- |
| `Date` | Date | The date of the update record. |
| `State` | String | State name. |
| `District` | String | District name. |
| `Pincode` | Integer | Postal code. |
| `Demo_Age_5_17` | Integer | Count of demographic updates for minors (5-17). |
| `Demo_Age_17_` | Integer | Count of demographic updates for adults (18+). |
| *(Derived)* | *Heuristic*| *Address vs Mobile updates are derived as 40%/60% splits of these totals.* |

### C. Biometric Update Data
Tracks updates to biometrics (Iris, Fingerprint, Photo). High volumes often indicate mandatory updates for maturing users (e.g., turning 5 or 15), signaling a resident, stable population.
*   **File Pattern**: `api_data_aadhar_biometric_*.csv`

| Attribute Name | Data Type | Description |
| :--- | :--- | :--- |
| `Date` | Date | The date of the update. |
| `State` | String | State name. |
| `District` | String | District name. |
| `Pincode` | Integer | Postal code. |
| `Bio_Age_5_17` | Integer | Count of biometric updates for minors. |
| `Bio_Age_17_` | Integer | Count of biometric updates for adults. |

---

## 2. Processed Logic (ETL)

The pipeline performs the following transformation steps:

1.  **Normalization**:
    *   Column headers are converted to `snake_case` (e.g., `Age_0_5` -> `age_0_5`).
    *   State names are standardized (e.g., `Chattisgarh` -> `Chhattisgarh`, `West Bangal` -> `West Bengal`) to resolve duplicates.
2.  **Aggregation**:
    *   Data is grouped by `State` and `District`.
    *   All numeric counts are summed across all dates and pincodes to create a "Zone Profile".
3.  **Feature Engineering**:
    *   **Total Enrolment**: Sum of all age groups.
    *   **Total Demo Updates**: Sum of all demographic age groups.
    *   **Total Bio Updates**: Sum of all biometric age groups.

---

## 3. Final Output Schema
The processed risk profile is saved as `output/zone_risk_output.csv`. This is the table used by the API and Dashboard.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `state` | String | Normalized State Name. |
| `district` | String | Normalized District Name. |
| `total_enrolment` | Integer | Total Volume of New Users. |
| `address_update_rate` | Float | **Risk Factor 1**: Normalized rate of address changes. High = Unstable. |
| `mobile_update_rate` | Float | **Risk Factor 2**: Normalized rate of mobile changes. High = Churn. |
| `biometric_update_rate`| Float | **Stability Factor**: High = Stable Population. |
| `seasonal_volatility` | Float | Variance in weekly activity. High = Unpredictable. |
| `risk_score` | Float | **Composite Score (0.0 - 1.0)**. Higher is Risky. |
| `risk_level` | String | Classification: `Low` (Safe), `Medium` (Verify), `High` (Prepaid). |
| `cluster_id` | Integer | ML Cluster assignment (0, 1, or 2) grouping similar zones. |
