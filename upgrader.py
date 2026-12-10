from game import GameActor
from sdk import SimeisError

name = "Lucien"

# Argent qu'on garde toujours pour les autres (module, équipage, carburant)
RESERVE = 8000

# Combien d'unités on essaie d'acheter (à changer si besoin)
NB_CARGO = 10
NB_HULL = 10


class Upgrader(GameActor):
    def __init__(self, sdk, player_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.sdk = sdk
        self.alive = True
        self.station_id = None
        self.ship_id = None
        self.reactor_achete = False    # pour ne l'acheter qu'une seule fois
        self.shield_achete = False
        self.cargo_achete = False
        self.hull_achete = False

    # Exécuté une seule fois au démarrage
    def init(self):
        self.log(f"Init upgrader {name}")

        joueur = self.sdk.get_player_status()
        self.station_id = joueur["stations"][0]

    def handle_message(self, src, msg):
        super().handle_message(src, msg)    # LAISSEZ ÇA ICI SVP

    # Appelé en boucle par le jeu
    def loop(self):
        joueur = self.sdk.get_player_status()

        # S'il n'y a pas encore de vaisseau, on attend
        if len(joueur["ships"]) == 0:
            self.log("J'attends qu'un vaisseau soit acheté")
            return 5

        self.ship_id = joueur["ships"][0]
        argent = joueur["money"]

        # Si on a déjà tout acheté, on vérifie plus rarement
        if self.shield_achete and self.reactor_achete and self.cargo_achete and self.hull_achete:
            return 30

        # On regarde les prix actuels
        liste = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)
        self.log(f"Argent : {argent} / Améliorations : {liste}")

        # On Achète le shield 
        if self.shield_achete == False:
            prix = liste["shield"]["price"]
            if argent - prix >= RESERVE:
                self.acheter("shield")
                self.shield_achete = True
                return 2

        # On Achète le reactor 
        if self.reactor_achete == False:
            prix = liste["reactor"]["price"]
            if argent - prix >= RESERVE:
                self.acheter("reactor")
                self.reactor_achete = True
                return 2

        # On Achète le cargo 
        if self.cargo_achete == False:
            prix = liste["cargo"]["price"] * NB_CARGO
            if argent - prix >= RESERVE:
                self.agrandir("cargo", NB_CARGO)
                self.cargo_achete = True
                return 2

        # On Achète la coque (hull)
        if self.hull_achete == False:
            prix = liste["hull"]["price"] * NB_HULL
            if argent - prix >= RESERVE:
                self.agrandir("hull", NB_HULL)
                self.hull_achete = True
                return 2

        return 10    # on recommence dans 10 secondes

    # On Achète une amélioration (shield, reactor) et écrit le résultat dans les logs
    def acheter(self, nom):
        try:
            resultat = self.sdk.buy_ship_upgrade(self.station_id, self.ship_id, nom)
            self.log(f"Achat de {nom} réussi : {resultat}")

            statut = self.sdk.get_ship_status(self.ship_id)
            self.log(f"Rangs : reactor {statut['reactor_rank']}, shield {statut['shield_rank']}")
        except SimeisError as e:
            self.log(f"Achat de {nom} refusé : {e}")

    # On Achète plusieurs unités de cargo ou de hull
    def agrandir(self, nom, nombre):
        try:
            resultat = self.sdk.buy_ship_expansion(self.station_id, self.ship_id, nom, nombre)
            self.log(f"Achat de {nombre} {nom} réussi : {resultat}")

            statut = self.sdk.get_ship_status(self.ship_id)
            self.log(f"Cargo : {statut['cargo']['capacity']} / Coque : {statut['hull_resistance']}")
        except SimeisError as e:
            self.log(f"Achat de {nom} refusé : {e}")