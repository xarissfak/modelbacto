import joblib
import numpy as np
import pandas as pd

# Φόρτωση του αντίστροφου μοντέλου
inv_elgo = joblib.load("inverse_model_elgo.pkl")
inv_results = joblib.load("inverse_model_results.pkl")
inv_model = inv_elgo
# Έστω ότι έχεις CFU = 2500
new_cfu = 2500
log_cfu = np.log10(new_cfu + 1)

# Πρόβλεψη IBC
pred_log_ibc = inv_model.predict(pd.DataFrame([[log_cfu]], columns=['CFU_log']))
final_ibc = (10**pred_log_ibc[0]) - 1

print(f"Για {new_cfu} CFU, το Bactoscan θα έδειχνε περίπου {int(final_ibc)} IBC.")