import os
import joblib
import numpy as np
import pandas as pd

# Ορισμός ονομάτων αρχείων
MODEL_ELGO_PATH = "model_elgo.pkl"
MODEL_RESULTS_PATH = "model_results.pkl"
INPUT_FILE = "test_data.xlsx"
OUTPUT_FILE = "Final_Predictions.xlsx"


def load_models():
    """Φορτώνει τα μοντέλα και ελέγχει αν υπάρχουν τα αρχεία."""
    if not os.path.exists(MODEL_ELGO_PATH) or not os.path.exists(
        MODEL_RESULTS_PATH
    ):
        print(
            "❌ Σφάλμα: Δεν βρέθηκαν τα αρχεία .pkl (μοντέλα). Τρέξε πρώτα το script εκπαίδευσης."
        )
        return None, None

    try:
        m_elgo = joblib.load(MODEL_ELGO_PATH)
        m_res = joblib.load(MODEL_RESULTS_PATH)
        print("✅ Τα μοντέλα φορτώθηκαν επιτυχώς.")
        return m_elgo, m_res
    except Exception as e:
        print(f"❌ Σφάλμα κατά τη φόρτωση των μοντέλων: {e}")
        return None, None


def main():
    # 1. Φόρτωση μοντέλων
    model_elgo, model_results = load_models()
    if not model_elgo:
        return

    # 2. Διάβασμα του αρχείου εισόδου
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Σφάλμα: Δεν βρέθηκε το αρχείο εισόδου '{INPUT_FILE}'.")
        return

    print(f"🔄 Ανάγνωση του αρχείου {INPUT_FILE}...")
    df_new = pd.read_excel(INPUT_FILE)

    # Μετατροπή όλων των ονομάτων στηλών σε κεφαλαία για να αποφύγουμε λάθη (π.χ. ibc, Ibc)
    df_new.columns = df_new.columns.str.upper()

    if "IBC" not in df_new.columns:
        print(
            f"❌ Σφάλμα: Δεν βρέθηκε στήλη με όνομα 'IBC' (ή 'ibc') στο αρχείο {INPUT_FILE}."
        )
        return

    # 3. Καθαρισμός δεδομένων: Αφαίρεση γραμμών όπου το IBC είναι κενό ή μη έγκυρο
    original_len = len(df_new)
    df_new = df_new.dropna(subset=["IBC"])
    df_new = df_new[df_new["IBC"] >= 0]  # Μόνο θετικές τιμές

    if len(df_new) < original_len:
        print(
            f"⚠️ Αφαιρέθηκαν {original_len - len(df_new)} γραμμές με κενές ή αρνητικές τιμές IBC."
        )

    # 4. Προετοιμασία δεδομένων (Log Transform)
    # Δημιουργούμε DataFrame με το σωστό feature name για αποφυγή UserWarning
    X_new = pd.DataFrame(np.log10(df_new["IBC"] + 1))
    X_new.columns = ["IBC_log"]

    # 5. Πραγματοποίηση Προβλέψεων
    print("🔮 Υπολογισμός προβλέψεων...")
    log_pred_elgo = model_elgo.predict(X_new)
    log_pred_results = model_results.predict(X_new)

    # 6. Μετατροπή από Log πίσω σε πραγματικές τιμές CFU
    # Χρησιμοποιούμε clip(0) ώστε αν κάποια πρόβλεψη βγει αρνητική (σε πολύ χαμηλά IBC), να γίνει 0.
    df_new["CFU_ELGO_PREDICTED"] = (
        ((10**log_pred_elgo) - 1).clip(0).round(0).astype(int)
    )
    df_new["CFU_RESULTS_PREDICTED"] = (
        ((10**log_pred_results) - 1).clip(0).round(0).astype(int)
    )

    # 7. Αποθήκευση σε νέο αρχείο
    df_new.to_excel(OUTPUT_FILE, index=False)
    print(f"✅ Οι προβλέψεις ολοκληρώθηκαν! Το αρχείο σώθηκε ως: {OUTPUT_FILE}")

    # Εκτύπωση δείγματος
    print("\n📊 Πρώτες 5 γραμμές αποτελεσμάτων:")
    print(
        df_new[["IBC", "CFU_ELGO_PREDICTED", "CFU_RESULTS_PREDICTED"]].head()
    )


if __name__ == "__main__":
    main()