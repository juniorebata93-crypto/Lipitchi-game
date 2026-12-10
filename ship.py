from game import GameActor
from sdk import SimeisError, get_dist

class Ship(GameActor):
    def __init__(self, sdk, player_id, station_id, ship_id, msg):
        GameActor.__init__(self, msg)
        self.player_id = player_id
        self.station_id = station_id
        self.ship_id = ship_id
        self.sdk = sdk
        self.alive = True
        self.state = "refuel"
        self.mine_pos = None
        
    # Ici, j'initialise mon ship
    # Exécuté une seule fois
    def init(self):
        self.log("Init ship")      # Message à afficher dans les logs
        self.log("Status:", str(self.sdk.get_ship_status(self.ship_id)))

    # Ici, je gère les messages envoyés par mes compatriotes
    def handle_message(self, src, msg):
        super().handle_message(src, msg)    

    # Ici, le code qui sera appelé en boucle
    # Retourne le nombre de secondes à attendre avant l'exécution
    # de la prochaine boucle
    
    def loop(self):
        try:
            getattr(self, f"step_{self.state}")()
            self.log("Etape :", self.state, "/ soute :", str(self.sdk.get_ship_status(self.ship_id)["cargo"]["usage"]))   
        except SimeisError as e:
            self.log(f"Erreur API ({self.state}): {e}")
        return 1

    def is_idle(self):
        return self.sdk.get_ship_status(self.ship_id)["state"] == "Idle"

    def cargo_full(self, ship):
        # À adapter avec les vrais noms de champs vus dans le log "Status:"
        used = ship["cargo"]["usage"]            
        capacity = ship["cargo"]["capacity"]     
        return used >= capacity * 0.95

    def go_to(self, position):
        # wait_end=False : ne bloque pas le thread
        self.sdk.travel(self.ship_id, position, wait_end=False)

    def step_refuel(self):
        sta, sid = self.station_id, self.ship_id
        self.sdk.buy_fuel_for_refuel(sta, sid)
        self.sdk.refuel_ship(sta, sid)
        self.sdk.buy_hull_for_repair(sta, sid)
        self.sdk.repair_ship(sta, sid)
        self.state = "choose_planet"

    def step_choose_planet(self):
        planets = self.sdk.scan_planets(self.station_id)
        planets = [p for p in planets if p.get("solid", True)][:5]
        if not planets:
            self.log("Aucune planète trouvée")
            return

        prix = self.sdk.get_market_prices()
        prix = prix.get("prices", prix)
        ship = self.sdk.get_ship_status(self.ship_id)
        base = self.sdk.get_station_status(self.station_id)["position"]

        def score(planete):
            taux = self.sdk.compute_ship_mining_rate(self.ship_id, planete["position"])
            taux = {r: t for r, t in taux.items() if r in prix and t > 0}
            if not taux:
                return 0
            total = sum(taux.values())
            capacite = ship["cargo"]["capacity"]
            gain = capacite * sum(t * prix[r] for r, t in taux.items()) / total
            trajet = 2 * get_dist(base, planete["position"]) / ship["stats"]["speed"]
            return gain / (capacite / total + trajet)

        scores = [score(p) for p in planets]
        meilleur = max(scores)
        self.log("Scores des planètes :", str(scores))
        self.mine_pos = planets[scores.index(meilleur)]["position"]
        self.go_to(self.mine_pos)
        self.state = "travel_to_mine"

    def step_travel_to_mine(self):
        if self.is_idle():
            self.sdk.start_extraction(self.ship_id)
            self.state = "mining"

    def step_mining(self):
        ship = self.sdk.get_ship_status(self.ship_id)
        if ship["state"] == "Idle" or self.cargo_full(ship):
            if ship["state"] != "Idle":
                self.sdk.stop_extraction(self.ship_id)
            station = self.sdk.get_station_status(self.station_id)
            self.go_to(station["position"])
            self.state = "travel_to_station"

    def step_travel_to_station(self):
        if self.is_idle():
            self.sdk.unload_all(self.station_id, self.ship_id)
            for res, qte in self.sdk.get_station_resources(self.station_id).items():               
                if res.lower() not in ("fuel", "hull") and qte > 0:                                
                    self.log("Vente :", res, str(self.sdk.sell_resource(self.station_id, res, qte)))   
            self.msg.put(ship_unloaded=self.ship_id)  # prévient le trader
            self.state = "refuel"
        
def acheter_premier_vaisseau(sdk, player_id, station_id, poste):
    all_ships = sdk.shop_list_ship(station_id)
    # Ordonnés du - cher au + cher
    # je prends le 1er prix
    ship_id = all_ships[0]["id"]
    sdk.buy_ship(station_id, ship_id)

    # Recruter le pilote et le mettre dans le vaisseau
    pilote = sdk.hire_crew(station_id, "pilot")
    sdk.assign_crew_to_ship(station_id, ship_id, pilote["id"], "pilot")

    # Acheter le module de minage
    module = sdk.buy_module_on_ship(station_id, ship_id, "Miner")

    # Recruter l'opérateur et le mettre sur le module
    operateur = sdk.hire_crew(station_id, "operator")
    sdk.assign_crew_to_ship(station_id, ship_id, operateur["id"], module["id"])

    return Ship(sdk, player_id, station_id, ship_id, poste.new(f"ship-{ship_id}"))
    
    sdk.assign_crew_to_ship(station_id, ship_id, operateur["id"], module["id"])
    print("Pilote et opérateur recrutés et assignés :", pilote["id"], operateur["id"])  
    return Ship(sdk, player_id, station_id, ship_id, poste.new(f"ship-{ship_id}"))
    
    
