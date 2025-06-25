from library import get_db_connection

conn = get_db_connection()

cursor = conn.cursor()

#cursor.execute("""
#    ALTER TABLE CONFIGURATION
#    ADD Nom VARCHAR(50);
#""")
#cursor.execute("""
#    ALTER TABLE DESIGN
#    RENAME Nom TO NomDesign;
#""")
#cursor.execute("""
#            CREATE TABLE DESIGN(
#                ID INTEGER PRIMARY KEY AUTOINCREMENT,
#                NomDesign VARCHAR(255),
#                Format VARCHAR(10),
#                Background VARCHAR(10),
#                ID_CONFIG INT,
#                FOREIGN KEY (ID_CONFIG) REFERENCES CONFIGURATION(ID)
#            );
#            """)
#cursor.execute("""
#    ALTER TABLE PHOTOMATON
#    ADD NbConsoleLeft INT;
#""")
cursor.execute(
    """
    CREATE TABLE CONFIGURATION(
                ID INTEGER PRIMARY KEY AUTOINCREMENT,
                bDefault BOOL DEFAULT 0,
                Prix INT,
                Bkpimg BOOL,
                BkpPath BOOL,
                dtDebut DATETIME DEFAULT (datetime('now', 'localtime')),
                dtFin DATETIME DEFAULT (datetime('now', 'localtime')),
                nbPOSES INT,
                ID_PHOTOMATON INT,
                IA BOOL DEFAULT 0,
                bChoixDesign BOOL DEFAULT 0, NomConfig VARCHAR(255),
                FOREIGN KEY (ID_PHOTOMATON) REFERENCES PHOTOMATON(ID)
            );
    """
)
#cursor.execute(
#    """
#    DELETE FROM LAYER;
#    """
#)
conn.commit()