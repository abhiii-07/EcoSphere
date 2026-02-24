import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.metrics import r2_score
import joblib

# ==============================
# 1️⃣ LINEAR REGRESSION TRAINING
# ==============================

# Load regression dataset
reg_data = pd.read_csv("carbon_prediction_dataset.csv")

# Select exact feature columns
X = reg_data[[
    "distance_km",
    "transport_factor",
    "electricity_kwh",
    "shopping_amount",
    "shopping_factor"
]]

y = reg_data["total_emission"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
reg_model = LinearRegression()
reg_model.fit(X_train, y_train)

# Evaluate
y_pred = reg_model.predict(X_test)
r2 = r2_score(y_test, y_pred)

print("Linear Regression R2 Score:", r2)

# Save regression model
joblib.dump(reg_model, "carbon_model.pkl")

print("Linear Regression model saved successfully!")

# ==============================
# 2️⃣ KMEANS TRAINING
# ==============================

# Load personality dataset
cluster_data = pd.read_csv("carbon_personality_dataset.csv")

# Use exact clustering features
X_cluster = cluster_data[[
    "avg_transport_emission",
    "avg_electricity_emission",
    "avg_shopping_emission"
]]

# Train KMeans
kmeans = KMeans(n_clusters=3, random_state=42)
kmeans.fit(X_cluster)

# Save KMeans model
joblib.dump(kmeans, "kmeans_model.pkl")

print("KMeans model saved successfully!")