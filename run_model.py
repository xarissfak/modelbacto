import joblib , numpy as np, pandas as pd




elgo = joblib.load("model_elgo.pkl")
results = joblib.load("model_results.pkl")

loaded_model = elgo
new_ibc = 23293
log_ibc = np.log10(new_ibc + 1)
# Αντί για: pred_log_cfu = loaded_model.predict([[log_ibc]])
# Χρησιμοποίησε:
input_df = pd.DataFrame([[log_ibc]], columns=['IBC_log'])
pred_log_cfu = loaded_model.predict(input_df)
final_cfu = 10**pred_log_cfu[0] - 1
print(f"Πρόβλεψη CFU: {final_cfu}")