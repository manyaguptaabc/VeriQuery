
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


# ==================================================
# 1. LOAD DATASETS
# ==================================================

orders = pd.read_csv(
    "data/raw/olist/olist_orders_dataset.csv"
)

customers = pd.read_csv(
    "data/raw/olist/olist_customers_dataset.csv"
)

items = pd.read_csv(
    "data/raw/olist/olist_order_items_dataset.csv"
)


# ==================================================
# 2. FILTER SUCCESSFULLY DELIVERED ORDERS
# ==================================================

orders = orders[
    orders["order_status"] == "delivered"
].copy()

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)


# ==================================================
# 3. CONNECT ORDERS WITH CUSTOMER IDENTITIES
# ==================================================

customer_data = orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)


# ==================================================
# 4. CALCULATE ORDER VALUE
# ==================================================

items["order_value"] = (
    items["price"] + items["freight_value"]
)

order_values = (
    items.groupby("order_id")["order_value"]
    .sum()
    .reset_index()
)

customer_data = customer_data.merge(
    order_values,
    on="order_id",
    how="inner"
)


# ==================================================
# 5. CALCULATE RFM FEATURES
# ==================================================

reference_date = pd.Timestamp("2018-10-18")

rfm = customer_data.groupby("customer_unique_id").agg(
    Recency=(
        "order_purchase_timestamp",
        lambda x: (reference_date - x.max()).days
    ),
    Frequency=("order_id", "nunique"),
    Monetary=("order_value", "sum")
)


print("\nDELIVERED-ORDER RFM ANALYSIS")
print("=" * 45)

print("Unique customers:", len(rfm))

print("\nRFM Summary:")
print(rfm.describe().round(2))

print("\nFirst 10 customers:")
print(rfm.head(10).round(2).to_string())


# ==================================================
# 6. RFM DATA QUALITY CHECK
# ==================================================

print("\nRFM DATA QUALITY CHECK")
print("=" * 45)

print("\nMissing values:")
print(rfm.isnull().sum())

print("\nOriginal skewness:")
print(rfm.skew().round(2))

print(
    "\nDuplicate customers:",
    rfm.index.duplicated().sum()
)


# ==================================================
# 7. LOG TRANSFORMATION
# ==================================================

rfm_log = rfm.copy()

rfm_log["Frequency"] = np.log1p(
    rfm_log["Frequency"]
)

rfm_log["Monetary"] = np.log1p(
    rfm_log["Monetary"]
)

print("\nSKEWNESS AFTER LOG TRANSFORMATION")
print("=" * 45)

print(rfm_log.skew().round(2))


# ==================================================
# 8. STANDARD SCALING
# ==================================================

scaler = StandardScaler()

rfm_scaled = scaler.fit_transform(rfm_log)

rfm_scaled = pd.DataFrame(
    rfm_scaled,
    columns=["Recency", "Frequency", "Monetary"],
    index=rfm_log.index
)

print("\nSTANDARD SCALER RESULTS")
print("=" * 45)

print("\nFirst 10 scaled customers:")
print(rfm_scaled.head(10).round(2).to_string())

print("\nScaled feature means:")
print(rfm_scaled.mean().round(2))

print("\nScaled feature standard deviations:")
print(rfm_scaled.std().round(2))


# ==================================================
# 9. ELBOW METHOD
# ==================================================

inertia_values = []

for k in range(2, 9):

    kmeans_test = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    kmeans_test.fit(rfm_scaled)

    inertia_values.append(
        kmeans_test.inertia_
    )


print("\nELBOW METHOD RESULTS")
print("=" * 45)

for k, inertia in zip(range(2, 9), inertia_values):

    print(
        f"Clusters: {k}, Inertia: {inertia:.2f}"
    )


# ==================================================
# 10. ELBOW METHOD GRAPH
# ==================================================

plt.figure(figsize=(8, 5))

plt.plot(
    range(2, 9),
    inertia_values,
    marker="o"
)

plt.title("Elbow Method for Optimal K")
plt.xlabel("Number of Clusters (K)")
plt.ylabel("Inertia")

plt.xticks(range(2, 9))
plt.grid(True)

plt.tight_layout()
plt.show()


# ==================================================
# 11. TRAIN FINAL K-MEANS MODEL
# ==================================================

kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

rfm["Cluster"] = kmeans.fit_predict(
    rfm_scaled
)


print("\nK-MEANS CUSTOMER SEGMENTATION")
print("=" * 45)

print("\nNumber of customers in each cluster:")

print(
    rfm["Cluster"].value_counts().sort_index()
)


print("\nAverage RFM values by cluster:")

print(
    rfm.groupby("Cluster")[
        ["Recency", "Frequency", "Monetary"]
    ].mean().round(2)
)


# ==================================================

# ==================================================
# 12. SILHOUETTE SCORE EVALUATION
# ==================================================

silhouette_avg = silhouette_score(
    rfm_scaled,
    rfm["Cluster"],
    sample_size=2000,
    random_state=42
)

print("\nCLUSTER EVALUATION")
print("=" * 45)

print("Evaluation sample size: 2000")

print(
    "Silhouette Score:",
    round(silhouette_avg, 4)
)


# ==================================================
# 13. FINAL SUMMARY
# ==================================================

print("\nFINAL CUSTOMER SEGMENTATION SUMMARY")
print("=" * 45)

print("Total customers:", len(rfm))

print("Number of clusters:", rfm["Cluster"].nunique())

print("\nCustomers in each segment:")

print(
    rfm["Cluster"].value_counts().sort_index()
)

print("\nAverage customer values by segment:")

print(
    rfm.groupby("Cluster")[
        ["Recency", "Frequency", "Monetary"]
    ].mean().round(2)
)

print("\nVeriQuery RFM and K-Means analysis completed!")

# SAVE CUSTOMER SEGMENTS

segment_names = {
    0: "High-Spending Occasional",
    1: "Low-Spending Customers",
    2: "Repeat High-Value",
    3: "Less Recently Active"
}

rfm["Segment"] = rfm["Cluster"].map(segment_names)

output_path = "data/processed/customer_segments.csv"

rfm.to_csv(output_path)

print("\nCUSTOMER SEGMENTS SAVED")
print("=" * 45)
print("File location:", output_path)
print("Total customers saved:", len(rfm))
print("\nSegment distribution:")
print(rfm["Segment"].value_counts())

# SAVE CUSTOMER SEGMENTS

segment_names = {
    0: "High-Spending Occasional",
    1: "Low-Spending Customers",
    2: "Repeat High-Value",
    3: "Less Recently Active"
}

rfm["Segment"] = rfm["Cluster"].map(segment_names)

output_path = "data/processed/customer_segments.csv"

rfm.to_csv(output_path)

print("\nCUSTOMER SEGMENTS SAVED")
print("=" * 45)
print("File location:", output_path)
print("Total customers saved:", len(rfm))

print("\nSegment distribution:")
print(rfm["Segment"].value_counts())