import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import joblib

def train_bacto_model(file_path, sheet_name, model_save_name):
    # 1. Φόρτωση συγκεκριμένου sheet
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    
    # 2. Καθαρισμός - Κράτα μόνο τις στήλες που χρειάζεσαι
    # Προσοχή: Σιγουρέψου ότι οι στήλες IBC και CFU υπάρχουν στο sheet
    df = df[['IBC', 'CFU']].dropna()
    
    if len(df) < 5:
        print(f"⚠️ Πολύ λίγα δεδομένα στο sheet {sheet_name}")
        return None

    # 3. Log Transform
    df["IBC_log"] = np.log10(df["IBC"] + 1)
    df["CFU_log"] = np.log10(df["CFU"] + 1)

    X = df[["IBC_log"]]
    y = df["CFU_log"]

    # 4. Εκπαίδευση (Χρησιμοποιούμε όλα τα δεδομένα αν είναι λίγα, 
    # ή split αν έχεις πάνω από 20-30 γραμμές)
    model = LinearRegression()
    model.fit(X, y)

    # 5. Evaluation
    y_pred = model.predict(X)
    r2 = r2_score(y, y_pred)
    
    print(f"--- Model: {sheet_name} ---")
    print(f"R2 Score: {r2:.4f}")
    print(f"Συντελεστής (Slope): {model.coef_[0]:.4f}")
    print(f"Σταθερά (Intercept): {model.intercept_:.4f}\n")

    # 6. Αποθήκευση
    joblib.dump(model, model_save_name)
    return model

# --- ΚΥΡΙΩΣ ΠΡΟΓΡΑΜΜΑ ---
file_path = "Bactoscan_Calibration_Template.xlsx"

# Εκπαίδευση για την εκδοχή Results
model_results = train_bacto_model(file_path, "Calibration Results", "model_results.pkl")

# Εκπαίδευση για την εκδοχή ELGO
model_elgo = train_bacto_model(file_path, "Calibration ELGO", "model_elgo.pkl")