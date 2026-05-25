from typing import Any, List, Dict, Tuple
from collections import deque
 
class GrafoLista:
 
    def __init__(self):
        self.listaAdy: Dict[Any, List[Any]] = {}
        self.tamano: int = 0
 
    def agregarVertice(self, valor: any):
        if valor in self.listaAdy:
            return None
        self.listaAdy[valor] = []
        self.tamano = self.tamano + 1
 
    def agregarConexion(self, vertice1, vertice2, dirigido=False, peso=1):
        if vertice1 not in self.listaAdy:
            self.agregarVertice(vertice1)
        if vertice2 not in self.listaAdy:
            self.agregarVertice(vertice2)
 
        vecinosVertice1 = []
        for vertice in self.listaAdy[vertice1]:
            vecinosVertice1.append(vertice[0])
 
        if vertice2 not in vecinosVertice1:
            self.listaAdy[vertice1].append((vertice2, peso))
 
        if not dirigido:
            vecinosVertice2 = []
            for vertice in self.listaAdy[vertice2]:
                vecinosVertice2.append(vertice[0])
 
            if vertice1 not in vecinosVertice2:
                self.listaAdy[vertice2].append((vertice1, peso))
 
    # -----------------------------------------------------------------------
    # MÉTODO 1: agregarConexionCampus
    # Extiende agregarConexion para manejar los 5 atributos de cada camino:
    #   - distancia   : metros entre los dos lugares
    #   - tiempo      : minutos estimados de recorrido
    #   - congestion  : nivel de 1 (libre) a 5 (muy congestionado)
    #   - accesible   : True si permite movilidad reducida, False si no
    #   - estado      : "disponible", "bloqueado" o "mantenimiento"
    #
    # El peso se guarda como un diccionario con todos esos campos,
    # en vez de un número simple como en la clase base.
    # -----------------------------------------------------------------------
    def agregarConexionCampus(self, vertice1, vertice2,
                               distancia: float,
                               tiempo: float,
                               congestion: int,
                               accesible: bool,
                               estado: str,
                               dirigido=False):
 
        if vertice1 not in self.listaAdy:
            self.agregarVertice(vertice1)
        if vertice2 not in self.listaAdy:
            self.agregarVertice(vertice2)
 
        # Empaquetamos todos los atributos del camino en un diccionario
        atributos = {
            "distancia":  distancia,
            "tiempo":     tiempo,
            "congestion": congestion,
            "accesible":  accesible,
            "estado":     estado
        }
 
        vecinosV1 = [v[0] for v in self.listaAdy[vertice1]]
        if vertice2 not in vecinosV1:
            self.listaAdy[vertice1].append((vertice2, atributos))
 
        if not dirigido:
            vecinosV2 = [v[0] for v in self.listaAdy[vertice2]]
            if vertice1 not in vecinosV2:
                self.listaAdy[vertice2].append((vertice1, atributos))
 
    # -----------------------------------------------------------------------
    # MÉTODO 2: dijkstraCampus
    # Calcula la ruta óptima entre dos vértices según un criterio elegido.
    #
    # Criterios disponibles:
    #   "distancia"  → ruta más corta en metros
    #   "tiempo"     → ruta más rápida en minutos
    #   "congestion" → ruta con menor congestión acumulada
    #   "accesible"  → ruta solo por caminos accesibles para movilidad reducida
    #
    # Reglas que siempre aplican:
    #   - Los caminos con estado "bloqueado" o "mantenimiento" se IGNORAN.
    #   - Si el criterio es "accesible", además se ignoran caminos no accesibles.
    #
    # Retorna: (costo_total, lista_de_vertices_en_orden, explicacion)
    # -----------------------------------------------------------------------
    def dijkstraCampus(self, verticeInicial: any, verticeFinal: any,
                        criterio: str = "distancia") -> Tuple:
 
        criteriosValidos = ["distancia", "tiempo", "congestion", "accesible"]
        if criterio not in criteriosValidos:
            return (float('inf'), [], f"Criterio '{criterio}' no válido. Use: {criteriosValidos}")
 
        if verticeInicial not in self.listaAdy or verticeFinal not in self.listaAdy:
            return (float('inf'), [], "Uno o ambos vértices no existen en el grafo.")
 
        # Inicializar todas las distancias en infinito
        distancias   = {v: float('inf') for v in self.listaAdy}
        predecesores = {v: None         for v in self.listaAdy}
        visitados    = []
 
        distancias[verticeInicial] = 0
        verticeActual = verticeInicial
 
        while verticeActual is not None and verticeActual != verticeFinal:
 
            for vecino, atributos in self.listaAdy[verticeActual]:
 
                # --- FILTRO 1: ignorar caminos bloqueados o en mantenimiento ---
                if atributos["estado"] in ("bloqueado", "mantenimiento"):
                    continue
 
                # --- FILTRO 2: si el criterio es accesible, ignorar no accesibles ---
                if criterio == "accesible" and not atributos["accesible"]:
                    continue
 
                if vecino in visitados:
                    continue
 
                # --- Selección del peso según el criterio elegido ---
                # Para "accesible" usamos tiempo como métrica de optimización,
                # ya que la restricción de accesibilidad ya fue aplicada arriba
                if criterio == "accesible":
                    peso = atributos["tiempo"]
                else:
                    peso = atributos[criterio]
 
                nuevaDistancia = distancias[verticeActual] + peso
 
                if nuevaDistancia < distancias[vecino]:
                    distancias[vecino]   = nuevaDistancia
                    predecesores[vecino] = verticeActual
 
            visitados.append(verticeActual)
 
            # Buscar el siguiente vértice no visitado con menor costo acumulado
            distanciaMenor = float('inf')
            verticeMenor   = None
 
            for vertice in distancias:
                if vertice not in visitados and distancias[vertice] < distanciaMenor:
                    distanciaMenor = distancias[vertice]
                    verticeMenor   = vertice
 
            verticeActual = verticeMenor
 
        # --- Reconstruir el camino ---
        if distancias[verticeFinal] == float('inf'):
            return (float('inf'), [], "No existe ruta disponible entre los vértices dados.")
 
        camino     = []
        pasoActual = verticeFinal
        while pasoActual is not None:
            camino.insert(0, pasoActual)
            pasoActual = predecesores[pasoActual]
 
        # --- Generar explicación según el criterio ---
        costo = distancias[verticeFinal]
        if criterio == "distancia":
            explicacion = (f"Ruta más corta por distancia: {costo:.0f} metros. "
                           f"Se eligió minimizando el total de metros recorridos, "
                           f"ignorando caminos bloqueados o en mantenimiento.")
        elif criterio == "tiempo":
            explicacion = (f"Ruta más rápida: {costo:.1f} minutos. "
                           f"Se eligió minimizando el tiempo de recorrido, "
                           f"ignorando caminos bloqueados o en mantenimiento.")
        elif criterio == "congestion":
            explicacion = (f"Ruta con menor congestión: nivel acumulado {costo}. "
                           f"Se eligió la ruta con menos tráfico en cada tramo, "
                           f"ignorando caminos bloqueados o en mantenimiento.")
        elif criterio == "accesible":
            explicacion = (f"Ruta accesible más rápida: {costo:.1f} minutos. "
                           f"Solo se consideraron caminos accesibles para personas con "
                           f"movilidad reducida, ignorando los demás.")
 
        return (costo, camino, explicacion)
 
 
# =============================================================================
# MODELADO DEL CAMPUS UdeM
# 15 vértices = lugares del campus
# Cada conexión tiene: distancia(m), tiempo(min), congestión(1-5),
#                      accesible(bool), estado
# =============================================================================
 
campus = GrafoLista()
 
#  Nodos:
#  BloqueA, BloqueB, BloqueC, BloqueD  → bloques académicos
#  Lab1, Lab2                           → laboratorios
#  Biblioteca                           → biblioteca central
#  Cafeteria                            → cafetería
#  Parqueadero1, Parqueadero2           → parqueaderos
#  Teatro                               → teatro universitario
#  Enfermeria                           → enfermería
#  Deportes                             → zona deportiva
#  Admisiones                           → oficinas administrativas
#  Entrada                              → entrada principal
 
campus.agregarConexionCampus("Entrada",      "BloqueA",      distancia=120, tiempo=2,   congestion=3, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Entrada",      "Parqueadero1", distancia=80,  tiempo=1,   congestion=4, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Entrada",      "Admisiones",   distancia=150, tiempo=2.5, congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueA",      "BloqueB",      distancia=90,  tiempo=1.5, congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueA",      "Cafeteria",    distancia=110, tiempo=2,   congestion=5, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueA",      "Lab1",         distancia=60,  tiempo=1,   congestion=1, accesible=False, estado="disponible")
campus.agregarConexionCampus("BloqueB",      "BloqueC",      distancia=70,  tiempo=1,   congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueB",      "Biblioteca",   distancia=100, tiempo=1.5, congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueB",      "Lab2",         distancia=55,  tiempo=1,   congestion=1, accesible=False, estado="mantenimiento")
campus.agregarConexionCampus("BloqueC",      "BloqueD",      distancia=80,  tiempo=1.5, congestion=3, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueC",      "Teatro",       distancia=130, tiempo=2,   congestion=1, accesible=True,  estado="disponible")
campus.agregarConexionCampus("BloqueD",      "Deportes",     distancia=200, tiempo=3,   congestion=2, accesible=False, estado="disponible")
campus.agregarConexionCampus("BloqueD",      "Enfermeria",   distancia=95,  tiempo=1.5, congestion=1, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Lab1",         "Lab2",         distancia=40,  tiempo=0.5, congestion=1, accesible=False, estado="disponible")
campus.agregarConexionCampus("Lab1",         "Biblioteca",   distancia=140, tiempo=2,   congestion=2, accesible=False, estado="bloqueado")
campus.agregarConexionCampus("Biblioteca",   "Cafeteria",    distancia=85,  tiempo=1.5, congestion=3, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Cafeteria",    "Teatro",       distancia=160, tiempo=2.5, congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Cafeteria",    "Parqueadero2", distancia=120, tiempo=2,   congestion=3, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Parqueadero1", "Admisiones",   distancia=100, tiempo=1.5, congestion=1, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Parqueadero2", "Deportes",     distancia=180, tiempo=2.5, congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Teatro",       "Enfermeria",   distancia=110, tiempo=2,   congestion=1, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Admisiones",   "BloqueA",      distancia=130, tiempo=2,   congestion=2, accesible=True,  estado="disponible")
campus.agregarConexionCampus("Enfermeria",   "Deportes",     distancia=150, tiempo=2.5, congestion=1, accesible=True,  estado="disponible")
 
 
# =============================================================================
# PRUEBAS
# =============================================================================
 
print("=" * 60)
print("SISTEMA DE RUTAS - CAMPUS UdeM")
print("=" * 60)
 
origen  = "Entrada"
destino = "Deportes"
 
for criterio in ["distancia", "tiempo", "congestion", "accesible"]:
    costo, camino, explicacion = campus.dijkstraCampus(origen, destino, criterio)
    print(f"\nCriterio: {criterio.upper()}")
    print(f"  Ruta   : {' → '.join(camino)}")
    print(f"  Costo  : {costo}")
    print(f"  Detalle: {explicacion}")
