import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_val_score

# 1. Read the house data spreadsheet (CSV)
data = pd.read_csv("train.csv")

# 2. Drop columns we are skipping to keep the explanation simple
cols_to_drop = [
    col for col in ["hotwaterheating", "furnishingstatus"] if col in data.columns
]
data = data.drop(columns=cols_to_drop)

# 3. Turn "yes"/"no" words into 1 (yes) and 0 (no) so math can use them
yes_no_cols = [
    "mainroad",
    "guestroom",
    "basement",
    "airconditioning",
    "prefarea",
]
for col in yes_no_cols:
  data[col] = data[col].map({"yes": 1, "no": 0})

# 4. Choose inputs (X) and the answer we want to guess (y = price)
feature_cols = [col for col in data.columns if col != "price"]
X = data[feature_cols]
y = data["price"]

# 5. Create a Linear Regression model and test it 10 times (10-fold cross-validation)
model = LinearRegression()
scores = -cross_val_score(model, X, y, cv=10, scoring="neg_mean_absolute_error")
print("Average error across 10 tests:", round(scores.mean()))

# 6. Train the final model on all rows and save it to a file
model.fit(X, y)
joblib.dump((model, feature_cols), "model.joblib")


def predict_price(
    area,
    bedrooms,
    bathrooms,
    stories,
    parking,
    mainroad,
    guestroom,
    basement,
    airconditioning,
    prefarea,
):
  """Take slider/dropdown choices from the UI and return the predicted price."""
  saved_model, cols = joblib.load("model.joblib")

  # Start with all zeros for every column the model expects
  row = {col: 0 for col in cols}

  # Fill in the numbers from the sliders
  row["area"] = area
  row["bedrooms"] = bedrooms
  row["bathrooms"] = bathrooms
  row["stories"] = stories
  row["parking"] = parking

  # Fill in yes/no choices as 1 or 0
  row["mainroad"] = 1 if mainroad == "yes" else 0
  row["guestroom"] = 1 if guestroom == "yes" else 0
  row["basement"] = 1 if basement == "yes" else 0
  row["airconditioning"] = 1 if airconditioning == "yes" else 0
  row["prefarea"] = 1 if prefarea == "yes" else 0

  # Put the single house into a 1-row table and ask the model for a price
  one_house = pd.DataFrame([row])
  prediction = saved_model.predict(one_house)[0]
  return max(0.0, float(prediction))


if __name__ == "__main__":
  print("Done! Model saved to model.joblib")
