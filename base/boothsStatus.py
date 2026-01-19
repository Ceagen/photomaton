import sqlite3
import pandas as pd

# Affiche directement le contenu de la BDD
<<<<<<< HEAD
conn = sqlite3.connect('photomatons_status.db')
df = pd.read_sql('SELECT * FROM status ORDER BY nom', conn)
=======
conn = sqlite3.connect('/home/minutepapillons/photomaiton/photomatons_status.db')
df = pd.read_sql('SELECT nom, niveau_papier as level, statut,derniere_verif FROM status ORDER BY nom', conn)
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
print(df.to_string(index=False))
conn.close()