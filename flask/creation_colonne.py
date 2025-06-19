from library import get_db_connection

conn = get_db_connection()

cursor = conn.cursor()

cursor.execute("""
    ALTER TABLE CONFIGURATION
    ADD Nom VARCHAR(50);
""")
cursor.execute("""
    ALTER TABLE DESIGN
    ADD Nom VARCHAR(50);
""")
cursor.execute("""
    ALTER TABLE PHOTOMATON
    ADD NbConsoleLeft INT;
""")
conn.commit()