# On récupère la "télécommande" du jeu dans sdk.py
from sdk import SimeisSDK

# On connecte le serveur avec le nom du joueur l'adresse du serveur et le port
sdk = SimeisSDK("Youplala", "78.123.114.124", 42666)

# On demande au jeu l'état du joueur 
player = sdk.get_player_status()

# On prend la première station de la liste
station_id = player["stations"][0]

# On affiche l'argent
print("Mon argent :", player["money"])

# On vérifie au jeu si notre station a un trader
print("A un trader :", sdk.station_has_trader(station_id))

# On embauche un trader seulement s'il n'y en a pas déjà un
if not sdk.station_has_trader(station_id):
    # On demande au jeu d'embaucher un trader à la station
    crew = sdk.hire_crew(station_id, "trader")
    # On affiche la réponse du jeu
    print("Réponse embauche :", crew)