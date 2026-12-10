from game import GameActor
from sdk import SimeisSDK
import os
 

class Trader(GameActor):
    def __init__(self, sdk, player_id, station_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.sdk = sdk
        self.alive = True

    # Ici, j'initialise mon trader
    # Exécuté une seule fois
    def init(self):
        self.log("Init trader") # Message à afficher dans les logs

    ## Si la station n'a pas déjà un trader 
        if not self.sdk.station_has_trader(self.station_id):

            # HIRE : on embauche un trader dans cette station.
            # Le jeu répond avec une « fiche » de la personne, rangée dans crew.
            crew = self.sdk.hire_crew(self.station_id, "trader")
            self.log("Réponse embauche :", str(crew))

            # ID : on lit son numéro unique dans la fiche
            trader_id = crew["id"]   
             # ASSIGN : on l'affecte à la station 
            self.sdk.assign_trader_to_station(self.station_id, trader_id)
            self.log(f"Trader {trader_id} assigné à la station")

    
           
    # Ici, je gère les messages envoyés par mes compatriotes
    def handle_message(self, src, msg):
        super().handle_message(src, msg)    # LAISSEZ ÇA ICI SVP
 
    # Ici, le code qui sera appelé en boucle
    # Retourne le nombre de secondes à attendre avant l'exécution
    # de la prochaine boucle
    def loop(self):
        self.msg.put(trader_message="coucou") # Message à envoyer aux autres acteurs
        return 20    # J'ai décidé que j'attendrai 20 sec avant la prochaine boucle

