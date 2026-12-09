import time             
from ship import Ship         
from sdk import SimeisSDK        # On récupère la "télécommande" du jeu (dans sdk.py)

IP = "78.123.114.124"            
PORT = 42666                     
USERNAME = "c pas toi qui decide en faite"

sdk = SimeisSDK(USERNAME, IP, PORT)   # Connexion au serveur et création du joueur

player = sdk.get_player_status()      # On demande l'état du joueur au serveur
print("Nom :", USERNAME)                      # Affiche le nom du joueur
print("Mon argent :", player["money"])        # Affiche l'argent
print("Mes stations :", player["stations"])   # Affiche la liste des stations