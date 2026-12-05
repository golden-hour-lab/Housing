# House Price Predictor (Python + Linear Regression + Web UI)

An end-to-end beginner-friendly machine learning project that trains a Linear Regression model on housing data (`train.csv`), evaluates it with 10-fold cross-validation, saves the trained model with `joblib`, and serves an interactive browser UI where sliders and dropdowns update price predictions in real time.

## Project Structure

- `train.csv` — Housing dataset (`545` rows) with numeric size/room features (`area`, `bedrooms`, `bathrooms`, `stories`, `parking`), yes/no features (`mainroad`, `guestroom`, `basement`, `airconditioning`, `prefarea`), and target `price`.
- `model_builder.py` — Loads `train.csv`, converts `yes`/`no` columns to `1`/`0`, runs 10-fold cross-validation (`LinearRegression`), saves `(model, feature_cols)` to `model.joblib`, and defines `predict_price(...)`.
- `web_app.py` — Starts a local server using Python's built-in `http.server`, serves the interactive UI, and calls `/predict` to fetch live predictions from `model_builder.py`.
- `model.joblib` — Generated after running `model_builder.py`; stores the trained model and feature column order.

## Setup & Usage

**Install dependencies** (if not already installed):
   pip install pandas scikit-learn joblib

**Train the model and generate model.joblib:**
  python3 model_builder.py

**Launch the interactive web app:**
  python3 web_app.py

**How It Works**
Data Prep (model_builder.py): Maps yes to 1 and no to 0 for categorical yes/no columns and splits features (X) from the target (y = price).

Validation & Saving: Evaluates LinearRegression using 10-fold cross-validation, fits the final model on the full dataset, and saves both the model and feature column list to model.joblib.

Live Prediction (web_app.py): Changes to sliders or dropdowns in the browser trigger a JavaScript fetch call to /predict, which passes the inputs into predict_price(...) and returns the updated price as JSON.

   
