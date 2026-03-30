import pandas as pd
import numpy as np
import time

print("Avvio generazione dati sintetici (Data Augmentation)...")
start_time = time.time()

# 1. Caricamento dei dati originali
print("1/5: Caricamento file originali...")
df_demo = pd.read_csv('hh_demographic.csv')
df_trans = pd.read_csv('transaction_data.csv')

# --- LA CURA PER IL KEYERROR: Normalizziamo i nomi delle colonne ---
# Togliamo gli spazi vuoti iniziali/finali e mettiamo tutto in MAIUSCOLO
df_demo.columns = df_demo.columns.str.strip().str.upper()
df_trans.columns = df_trans.columns.str.strip().str.upper()
# -------------------------------------------------------------------

# 2. Configurazione dei nuovi clienti
NUM_NUOVI_CLIENTI = 2500
original_hh_ids = df_demo['HOUSEHOLD_KEY'].unique()
max_hh_id = df_trans['HOUSEHOLD_KEY'].max()
new_hh_ids = np.arange(max_hh_id + 1, max_hh_id + 1 + NUM_NUOVI_CLIENTI)

# Selezioniamo casualmente quali clienti originali clonare
np.random.seed(42) # Per la riproducibilità
source_hh_ids = np.random.choice(original_hh_ids, size=NUM_NUOVI_CLIENTI, replace=True)

# Creiamo una mappa di collegamento tra i cloni e gli originali
mapping_df = pd.DataFrame({
    'NEW_HOUSEHOLD_KEY': new_hh_ids,
    'SOURCE_HOUSEHOLD_KEY': source_hh_ids
})

# 3. Generazione Anagrafiche Sintetiche
print("2/5: Clonazione anagrafiche (Demographics)...")
df_demo_new = mapping_df.merge(df_demo, left_on='SOURCE_HOUSEHOLD_KEY', right_on='HOUSEHOLD_KEY')
df_demo_new['HOUSEHOLD_KEY'] = df_demo_new['NEW_HOUSEHOLD_KEY']
df_demo_new = df_demo_new.drop(columns=['NEW_HOUSEHOLD_KEY', 'SOURCE_HOUSEHOLD_KEY'])

# Uniamo vecchi e nuovi
df_demo_extended = pd.concat([df_demo, df_demo_new], ignore_index=True)

# 4. Generazione Scontrini Sintetici
print("3/5: Clonazione scontrini e iniezione del rumore statistico...")
# Uniamo gli scontrini originali alla mappa dei cloni
df_trans_new = mapping_df.merge(df_trans, left_on='SOURCE_HOUSEHOLD_KEY', right_on='HOUSEHOLD_KEY')

# Dobbiamo creare BASKET_ID univoci per i cloni per non accavallarli con gli originali
df_trans_new['BASKET_ID'] = df_trans_new['BASKET_ID'] + (df_trans_new['NEW_HOUSEHOLD_KEY'] * 10000000)
df_trans_new['HOUSEHOLD_KEY'] = df_trans_new['NEW_HOUSEHOLD_KEY']

# INIEZIONE DEL RUMORE: Variamo i prezzi del +/- 5% in modo casuale
noise = np.random.uniform(0.95, 1.05, size=len(df_trans_new))
df_trans_new['SALES_VALUE'] = np.round(df_trans_new['SALES_VALUE'] * noise, 2)

# Pulizia colonne temporanee e unione
df_trans_new = df_trans_new.drop(columns=['NEW_HOUSEHOLD_KEY', 'SOURCE_HOUSEHOLD_KEY'])
df_trans_extended = pd.concat([df_trans, df_trans_new], ignore_index=True)

# 5. Esportazione
print("4/5: Salvataggio dei nuovi file CSV 'Extended'...")
df_demo_extended.to_csv('hh_demographic_extended.csv', index=False)
df_trans_extended.to_csv('transaction_data_extended.csv', index=False)

end_time = time.time()
print(f" 5/5: Completato in {round(end_time - start_time, 2)} secondi!")
print(f" Totale clienti finali: {len(df_demo_extended)}")
print(f" Totale righe scontrini finali: {len(df_trans_extended)}")