from game import GameActor
from sdk import SimeisSDK, SimeisError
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

        # Si la station n'a pas déjà un trader 
        if not self.sdk.station_has_trader(self.station_id):
            # HIRE : on embauche un trader dans cette station.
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

        # Le vaisseau envoie ship_unloaded quand il a déchargé ses marchandises
        if isinstance(msg, dict) and "ship_unloaded" in msg:
            self.log(f"{src} a déchargé, je peux vendre Youhouuu")
            self.vendre()

    def vendre(self):
        # Le stock de la station
        stock = self.sdk.get_station_resources(self.station_id)

        for nom, quantite in stock.items():
            # On garde fuel et coque parce que le vaisseau en a besoin
            if nom in ("fuel", "hull") or quantite <= 0:
                continue
            try:
                reponse = self.sdk.sell_resource(self.station_id, nom, int(quantite))
                self.log(f"Vendu {int(quantite)} de {nom} :", str(reponse))
            except SimeisError as e:
                self.log(f"Erreur lors de la vente de {nom} :", str(e))


    # Ici, le code qui sera appelé en boucle
    # Retourne le nombre de secondes à attendre avant l'exécution
    # de la prochaine boucle
    def loop(self):
        self.msg.put(trader_message="coucou les Slips de l'espace") # Message à envoyer aux autres acteurs
        return 20    # J'ai décidé que j'attendrai 20 sec avant la prochaine boucle

