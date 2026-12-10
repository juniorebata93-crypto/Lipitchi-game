from game import GameActor
from sdk import SimeisError

name = "Lucien"

RESERVE = 100000     

NB_CARGO = 20       

# On arrête d'acheter du cargo quand le vaisseau atteint cette capacité
CARGO_MAX = 1000
NB_HULL = 10

# On fait le plein quand le réservoir est à moitié vide ou moins
SEUIL_FUEL = 0.5


class Upgrader(GameActor):
    def __init__(self, sdk, player_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.sdk = sdk
        self.alive = True
        self.station_id = None
        self.ship_id = None
        self.reactor_achete = False    # ces trois-là ne s'achètent qu'une fois
        self.shield_achete = False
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

        # On lit l'état du vaisseau une seule fois pour ce passage
        statut = self.sdk.get_ship_status(self.ship_id)
        capacite = statut["cargo"]["capacity"]

        # Le carburant passe avant tout le reste
        self.faire_le_plein(statut)

        # On regarde les prix actuels
        liste = self.sdk.list_ship_upgrades(self.station_id, self.ship_id)
        self.log(f"Argent : {argent} / Cargo : {capacite}")

        # On Achète le shield (une seule fois)
        if self.shield_achete == False:
            prix = liste["shield"]["price"]
            if argent - prix >= RESERVE:
                self.acheter("shield")
                self.shield_achete = True
                return 2

        # On Achète le reactor (une seule fois)
        if self.reactor_achete == False:
            prix = liste["reactor"]["price"]
            if argent - prix >= RESERVE:
                self.acheter("reactor")
                self.reactor_achete = True
                return 2

        # On Achète du cargo encore et encore tant qu'on n'a pas atteint la limite
        if capacite < CARGO_MAX:
            prix = liste["cargo"]["price"] * NB_CARGO
            if argent - prix >= RESERVE:
                self.agrandir("cargo", NB_CARGO)
                return 2

        # On Achète la coque 
        if self.hull_achete == False:
            prix = liste["hull"]["price"] * NB_HULL
            if argent - prix >= RESERVE:
                self.agrandir("hull", NB_HULL)
                self.hull_achete = True
                return 2

            self.log(f"Rien acheté : argent {argent}, il faut garder {RESERVE}")
        return 5

    # Fait le plein si le vaisseau est à la station et que le réservoir est bas
    def faire_le_plein(self, statut):
        try:
            station = self.sdk.get_station_status(self.station_id)

            # Si le vaisseau n'est pas à la station, on ne peut pas faire le plein
            if statut["position"] != station["position"]:
                return

            # Si le réservoir est encore assez plein, on ne fait rien
            if statut["fuel_tank"] > statut["fuel_tank_capacity"] * SEUIL_FUEL:
                return

            self.sdk.buy_fuel_for_refuel(self.station_id, self.ship_id)
            self.sdk.refuel_ship(self.station_id, self.ship_id)
            self.log("Plein de carburant effectué")
        except SimeisError as e:
            self.log(f"Plein refusé : {e}")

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