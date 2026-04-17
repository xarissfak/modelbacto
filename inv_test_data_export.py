import pandas as pd
import numpy as np
import joblib
import os

# 1. Ρυθμίσεις αρχείων
INPUT_FILE = "inv_test_data.xlsx"  # Το νέο όνομα αρχείου
OUTPUT_FILE = "CFU_to_IBC_Results.xlsx"
MODEL_ELGO_INV = "inverse_model_elgo.pkl"
MODEL_RES_INV = "inverse_model_results.pkl"

def main():
    # 2. Έλεγχος αν υπάρχουν τα αρχεία
    files_to_check = [INPUT_FILE, MODEL_ELGO_INV, MODEL_RES_INV]
    missing_files = [f for f in files_to_check if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Σφάλμα: Λείπουν τα εξής αρχεία: {', '.join(missing_files)}")
        return

    # 3. Φόρτωση μοντέλων
    print("📂 Φόρτωση μοντέλων και δεδομένων...")
    model_elgo = joblib.load(MODEL_ELGO_INV)
    model_res = joblib.load(MODEL_RES_INV)
    
    # 4. Ανάγνωση Excel
    df = pd.read_excel(INPUT_FILE)
    df.columns = df.columns.str.upper() 

    if 'CFU' not in df.columns:
        print(f"❌ Σφάλμα: Δεν βρέθηκε στήλη 'CFU' στο αρχείο {INPUT_FILE}")
        return

    # 5. Καθαρισμός και Προετοιμασία (Log Transform)
    # Αφαιρούμε κενά και μηδενικές τιμές που θα "χάλαγαν" τον λογάριθμο
    df_clean = df.dropna(subset=['CFU']).copy()
    X_new = pd.DataFrame(np.log10(df_clean['CFU'] + 1))
    X_new.columns = ['CFU_log'] 

    # 6. Πραγματοποίηση Προβλέψεων
    print("🔮 Υπολογισμός αντίστροφων τιμών IBC...")
    log_pred_elgo = model_elgo.predict(X_new)
    log_pred_res = model_res.predict(X_new)

    # 7. Μετατροπή πίσω σε φυσική κλίμακα IBC
    df_clean['IBC_ELGO_PRED'] = ((10**log_pred_elgo) - 1).clip(0).round(0).astype(int)
    df_clean['IBC_RESULTS_PRED'] = ((10**log_pred_res) - 1).clip(0).round(0).astype(int)

    # 8. Αποθήκευση
    df_clean.to_excel(OUTPUT_FILE, index=False)
    print(f"✅ Η μετατροπή ολοκληρώθηκε!")
    print(f"📊 Το αρχείο '{OUTPUT_FILE}' είναι έτοιμο.")
    
    # Εμφάνιση δείγματος στο τερματικό
    print("\n--- Δείγμα Πρόβλεψης ---")
    print(df_clean[['CFU', 'IBC_ELGO_PRED', 'IBC_RESULTS_PRED']].head())

if __name__ == "__main__":
    main()