from flask import Flask

app = Flask(__name__)

@app.route('/')
def main():
	return 'LA VOIX DE SON MAÎTRE'

if __name__ == "__main__":
	#Démarrer en mode debug (à desactiver en production)
	app.run(
		host ="0.0.0.0",
		port = 5000,
		#Debug=True affiche les erreur dans le navigateur
	)
