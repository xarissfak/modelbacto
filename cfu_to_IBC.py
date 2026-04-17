import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import joblib

def train_inverse_model(file_path, sheet_name, model_save_name):
    # Φόρτωση δεδομένων
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    df = df[['IBC', 'CFU']].dropna()

    # Log Transform
    df["IBC_log"] = np.log10(df["IBC"] + 1)
    df["CFU_log"] = np.log10(df["CFU"] + 1)

    # ΕΔΩ ΑΛΛΑΖΟΥΜΕ: Το X είναι το CFU και το y είναι το IBC
    X = df[["CFU_log"]] 
    y = df["IBC_log"]

    model = LinearRegression()
    model.fit(X, y)

    # Αποθήκευση με νέο όνομα για να μην μπερδευτούν
    joblib.dump(model, model_save_name)
    
    print(f"✅ Αντίστροφο Μοντέλο {sheet_name} εκπαιδεύτηκε.")
    print(f"   R2: {model.score(X, y):.4f}")

# Εκτέλεση
file_path = "Bactoscan_Calibration_Template.xlsx"
train_inverse_model(file_path, "Calibration Results", "inverse_model_results.pkl")
train_inverse_model(file_path, "Calibration ELGO", "inverse_model_elgo.pkl")