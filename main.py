import pygame
import sys
import time
import heapq
import random
import math
from collections import deque

pygame.init()

ANCHO = 1000
ALTO = 700

pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Robot Resuelve laberintos")

BLANCO = (245, 245, 245)
NEGRO = (25, 30, 38)
PARED = (38, 45, 56)
CAMINO = (238, 241, 245)
VERDE = (46, 204, 113)
ROJO = (231, 76, 60)
AZUL = (52, 152, 219)
AZUL_EXPLORADO = (174, 214, 241)
AMARILLO_CAMINO = (255, 220, 120)
GRIS = (170, 180, 190)
GRIS_OSCURO = (90, 100, 110)

fuente = pygame.font.SysFont("Arial", 24)
fuente_pequena = pygame.font.SysFont("Arial", 14)
fuente_titulo = pygame.font.SysFont("Arial", 30, bold=True)

laberinto = [
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3]
]

FILAS = len(laberinto)
COLUMNAS = len(laberinto[0])

TAMANO_CELDA = 40
ORIGEN_X = 60
ORIGEN_Y = 150

posicion_robot = (0, 0)
inicio = (0, 0)
meta = (11, 11)
estado_robot = "Esperando"

movimiento_automatico = False
esperando_recorrido = False
mostrar_exploracion = False

indice_camino = 0
ultimo_movimiento = 0

INTERVALO_MOVIMIENTO = 350
ESPERA_EXPLORACION = 1500

camino_encontrado = None
casillas_exploradas = []
nodos_explorados = 0
nodos_expandidos = 0
longitud_camino = 0
algoritmo_actual = "Ninguno"

resultados = {
    "BFS": None,
    "DFS": None,
    "GREEDY": None,
    "A*": None,
    "HILL CLIMBING": None,
    "SIMULATED ANNEALING": None
}


LABERINTO_LINEAL = [fila[:] for fila in laberinto]

NIVELES = {
    "Facil": 0.15,
    "Medio": 0.30,
    "Dificil": 0.40
}

MAX_INTENTOS_GENERACION = 500

nivel_actual = "Lineal"
semilla_actual = None
intentos_generacion = 0


def existe_camino(mapa, origen, destino):

    cola = deque([origen])
    visitados = {origen}

    while cola:
        fila, columna = cola.popleft()

        if (fila, columna) == destino:
            return True

        for movimiento_fila, movimiento_columna in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if mapa[nueva_fila][nueva_columna] != 1 and nueva_posicion not in visitados:
                    visitados.add(nueva_posicion)
                    cola.append(nueva_posicion)

    return False


def generar_laberinto_aleatorio(densidad, semilla=None):

    if semilla is None:
        semilla = random.randrange(1_000_000)

    generador = random.Random(semilla)

    for intento in range(1, MAX_INTENTOS_GENERACION + 1):
        mapa = []

        for _ in range(FILAS):
            fila = []
            for _ in range(COLUMNAS):
                if generador.random() < densidad:
                    fila.append(1)
                else:
                    fila.append(0)
            mapa.append(fila)

        mapa[inicio[0]][inicio[1]] = 2
        mapa[meta[0]][meta[1]] = 3

        if existe_camino(mapa, inicio, meta):
            return mapa, semilla, intento

    return None, semilla, MAX_INTENTOS_GENERACION


def cargar_laberinto(nivel, semilla=None):

    global laberinto, nivel_actual, semilla_actual, intentos_generacion
    global posicion_robot, estado_robot
    global movimiento_automatico, esperando_recorrido, mostrar_exploracion
    global indice_camino
    global camino_encontrado, casillas_exploradas
    global nodos_explorados, nodos_expandidos, longitud_camino
    global algoritmo_actual

    if nivel == "Lineal":
        nuevo_mapa = [fila[:] for fila in LABERINTO_LINEAL]
        nueva_semilla = None
        intentos = 0
    else:
        nuevo_mapa, nueva_semilla, intentos = generar_laberinto_aleatorio(
            NIVELES[nivel], semilla
        )

        if nuevo_mapa is None:
            print(f"No se pudo generar un laberinto valido en nivel {nivel}.")
            return

    laberinto = nuevo_mapa
    nivel_actual = nivel
    semilla_actual = nueva_semilla
    intentos_generacion = intentos


    posicion_robot = inicio
    estado_robot = "Esperando"
    movimiento_automatico = False
    esperando_recorrido = False
    mostrar_exploracion = False
    indice_camino = 0

    camino_encontrado = None
    casillas_exploradas = []
    nodos_explorados = 0
    nodos_expandidos = 0
    longitud_camino = 0
    algoritmo_actual = "Ninguno"

    for algoritmo in resultados:
        resultados[algoritmo] = None

    print(f"\nLaberinto cargado -> Nivel: {nivel} | Semilla: {nueva_semilla} | Intentos: {intentos}")


# ---------------------------------------------------------------


def dibujar_texto(texto, tipo_fuente, color, x, y):
    imagen = tipo_fuente.render(texto, True, color)
    pantalla.blit(imagen, (x, y))


def mover_robot(fila_nueva, columna_nueva):
    global posicion_robot, estado_robot

    if 0 <= fila_nueva < FILAS and 0 <= columna_nueva < COLUMNAS:
        if laberinto[fila_nueva][columna_nueva] != 1:
            posicion_robot = (fila_nueva, columna_nueva)

            if posicion_robot == meta:
                estado_robot = "Meta alcanzada"
            else:
                estado_robot = "Moviendose"


def reconstruir_camino(actual, padres):
    camino = []

    while actual is not None:
        camino.append(actual)
        actual = padres[actual]

    camino.reverse()
    return camino


def heuristica(posicion, meta):
    fila, columna = posicion
    fila_meta, columna_meta = meta

    return abs(fila_meta - fila) + abs(columna_meta - columna)


def buscar_camino_hill_climbing(inicio, meta):
    """Busca avanzar siempre hacia un vecino con menor distancia Manhattan."""

    actual = inicio
    visitados = {inicio}
    padres = {inicio: None}
    orden_exploracion = [inicio]
    nodos_expandidos = 0

    movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while actual != meta:
        fila, columna = actual
        mejores_vecinos = []
        nodos_expandidos += 1


        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if (laberinto[nueva_fila][nueva_columna] != 1
                        and nueva_posicion not in visitados):
                    valor = heuristica(nueva_posicion, meta)
                    mejores_vecinos.append((valor, nueva_posicion))


        if not mejores_vecinos:
            return None, orden_exploracion, len(visitados), nodos_expandidos


        mejores_vecinos.sort(key=lambda elemento: elemento[0])
        mejor_valor, mejor_posicion = mejores_vecinos[0]


        if mejor_valor >= heuristica(actual, meta):
            return None, orden_exploracion, len(visitados), nodos_expandidos

        padres[mejor_posicion] = actual
        actual = mejor_posicion
        visitados.add(actual)
        orden_exploracion.append(actual)

    camino = reconstruir_camino(actual, padres)
    return camino, orden_exploracion, len(visitados), nodos_expandidos


def buscar_camino_simulated_annealing(inicio, meta):
    """Busca la meta aceptando ocasionalmente movimientos que empeoran la heuristica."""

    actual = inicio
    temperatura = 10.0
    temperatura_minima = 0.01
    factor_enfriamiento = 0.9995
    max_iteraciones = 20000

    movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    orden_exploracion = [inicio]
    explorados = {inicio}
    camino = [inicio]
    nodos_expandidos = 0

    for _ in range(max_iteraciones):
        if actual == meta:
            return camino, orden_exploracion, len(explorados), nodos_expandidos

        fila, columna = actual
        vecinos = []
        nodos_expandidos += 1

        for df, dc in movimientos:
            nueva_fila = fila + df
            nueva_columna = columna + dc

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)
                if laberinto[nueva_fila][nueva_columna] != 1:
                    vecinos.append(nueva_posicion)
                    if nueva_posicion not in explorados:
                        explorados.add(nueva_posicion)
                        orden_exploracion.append(nueva_posicion)

        if not vecinos:
            break


        candidato = random.choice(vecinos)
        h_actual = heuristica(actual, meta)
        h_candidato = heuristica(candidato, meta)
        diferencia = h_candidato - h_actual


        if diferencia <= 0:
            aceptar = True
        else:
            probabilidad = math.exp(-diferencia / temperatura)
            aceptar = random.random() < probabilidad

        if aceptar:
            actual = candidato

            if actual in camino:
                indice_anterior = camino.index(actual)
                camino = camino[:indice_anterior + 1]
            else:
                camino.append(actual)


        temperatura *= factor_enfriamiento
        if temperatura < temperatura_minima:
            break

    if actual == meta:
        return camino, orden_exploracion, len(explorados), nodos_expandidos

    return None, orden_exploracion, len(explorados), nodos_expandidos


def buscar_camino_bfs(inicio, meta):
    cola = deque([inicio])

    visitados = {inicio}
    padres = {inicio: None}
    orden_exploracion = [inicio]
    nodos_expandidos = 0

    while cola:
        actual = cola.popleft()

        if actual == meta:
            camino = reconstruir_camino(actual, padres)
            return camino, orden_exploracion, len(visitados), nodos_expandidos

        nodos_expandidos += 1

        fila, columna = actual
        movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if laberinto[nueva_fila][nueva_columna] != 1 and nueva_posicion not in visitados:
                    visitados.add(nueva_posicion)
                    padres[nueva_posicion] = actual
                    cola.append(nueva_posicion)
                    orden_exploracion.append(nueva_posicion)

    return None, orden_exploracion, len(visitados), nodos_expandidos


def buscar_camino_dfs(inicio, meta):
    pila = [inicio]

    visitados = {inicio}
    padres = {inicio: None}
    orden_exploracion = [inicio]
    nodos_expandidos = 0

    while pila:
        actual = pila.pop()

        if actual == meta:
            camino = reconstruir_camino(actual, padres)
            return camino, orden_exploracion, len(visitados), nodos_expandidos

        nodos_expandidos += 1

        fila, columna = actual
        movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if laberinto[nueva_fila][nueva_columna] != 1 and nueva_posicion not in visitados:
                    visitados.add(nueva_posicion)
                    padres[nueva_posicion] = actual
                    pila.append(nueva_posicion)
                    orden_exploracion.append(nueva_posicion)

    return None, orden_exploracion, len(visitados), nodos_expandidos


def buscar_camino_greedy(inicio, meta):
    frontera = []

    heapq.heappush(
        frontera,
        (heuristica(inicio, meta), inicio)
    )

    visitados = {inicio}
    padres = {inicio: None}
    orden_exploracion = [inicio]
    nodos_expandidos = 0

    while frontera:
        valor_heuristica, actual = heapq.heappop(frontera)

        if actual == meta:
            camino = reconstruir_camino(actual, padres)
            return camino, orden_exploracion, len(visitados), nodos_expandidos

        nodos_expandidos += 1

        fila, columna = actual
        movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if laberinto[nueva_fila][nueva_columna] != 1 and nueva_posicion not in visitados:
                    visitados.add(nueva_posicion)
                    padres[nueva_posicion] = actual
                    orden_exploracion.append(nueva_posicion)

                    prioridad = heuristica(nueva_posicion, meta)

                    heapq.heappush(
                        frontera,
                        (prioridad, nueva_posicion)
                    )

    return None, orden_exploracion, len(visitados), nodos_expandidos


def buscar_camino_astar(inicio, meta):
    frontera = []

    heapq.heappush(
        frontera,
        (heuristica(inicio, meta), 0, inicio)
    )

    costos = {inicio: 0}
    padres = {inicio: None}

    visitados = {inicio}
    cerrados = set()
    orden_exploracion = [inicio]
    nodos_expandidos = 0

    while frontera:
        valor_f, costo_actual, actual = heapq.heappop(frontera)

        if costo_actual != costos[actual]:
            continue

        if actual in cerrados:
            continue

        cerrados.add(actual)

        if actual == meta:
            camino = reconstruir_camino(actual, padres)
            return camino, orden_exploracion, len(visitados), nodos_expandidos

        nodos_expandidos += 1

        fila, columna = actual
        movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = fila + movimiento_fila
            nueva_columna = columna + movimiento_columna

            if 0 <= nueva_fila < FILAS and 0 <= nueva_columna < COLUMNAS:
                nueva_posicion = (nueva_fila, nueva_columna)

                if laberinto[nueva_fila][nueva_columna] == 1:
                    continue

                nuevo_costo = costo_actual + 1

                if nuevo_costo < costos.get(nueva_posicion, float("inf")):
                    costos[nueva_posicion] = nuevo_costo
                    padres[nueva_posicion] = actual

                    if nueva_posicion not in visitados:
                        visitados.add(nueva_posicion)
                        orden_exploracion.append(nueva_posicion)

                    if nueva_posicion in cerrados:
                        cerrados.remove(nueva_posicion)

                    nuevo_f = nuevo_costo + heuristica(nueva_posicion, meta)

                    heapq.heappush(
                        frontera,
                        (nuevo_f, nuevo_costo, nueva_posicion)
                    )

    return None, orden_exploracion, len(visitados), nodos_expandidos


def dibujar_laberinto():
    conjunto_explorado = set(casillas_exploradas)
    conjunto_camino = set(camino_encontrado) if mostrar_exploracion and camino_encontrado is not None else set()

    for fila in range(FILAS):
        for columna in range(COLUMNAS):

            x = ORIGEN_X + columna * TAMANO_CELDA
            y = ORIGEN_Y + fila * TAMANO_CELDA

            celda = laberinto[fila][columna]
            posicion = (fila, columna)

            if celda == 1:
                color = PARED
            else:
                color = CAMINO

            if mostrar_exploracion and celda not in (2, 3):
                if posicion in conjunto_explorado:
                    color = AZUL_EXPLORADO

                if posicion in conjunto_camino:
                    color = AMARILLO_CAMINO

            pygame.draw.rect(
                pantalla,
                color,
                (x, y, TAMANO_CELDA, TAMANO_CELDA)
            )

            pygame.draw.rect(
                pantalla,
                GRIS,
                (x, y, TAMANO_CELDA, TAMANO_CELDA),
                1
            )

            if celda == 2:
                pygame.draw.rect(
                    pantalla,
                    VERDE,
                    (x + 4, y + 4, TAMANO_CELDA - 8, TAMANO_CELDA - 8),
                    border_radius=7
                )

            elif celda == 3:
                pygame.draw.rect(
                    pantalla,
                    ROJO,
                    (x + 4, y + 4, TAMANO_CELDA - 8, TAMANO_CELDA - 8),
                    border_radius=7
                )

    dibujar_robot()


def dibujar_robot():
    fila_robot, columna_robot = posicion_robot

    x = ORIGEN_X + columna_robot * TAMANO_CELDA
    y = ORIGEN_Y + fila_robot * TAMANO_CELDA

    centro_x = x + TAMANO_CELDA // 2
    centro_y = y + TAMANO_CELDA // 2

    pygame.draw.circle(
        pantalla,
        AZUL,
        (centro_x, centro_y),
        13
    )


def dibujar_resultado(algoritmo, y):
    resultado = resultados[algoritmo]

    if resultado is None:
        dibujar_texto(
            f"{algoritmo}: Sin ejecutar",
            fuente_pequena,
            GRIS_OSCURO,
            600,
            y
        )
    else:
        dibujar_texto(
            f"{algoritmo}: Camino {resultado['longitud']} | Desc: {resultado['descubiertos']}",
            fuente_pequena,
            NEGRO,
            600,
            y
        )

        dibujar_texto(
            f"Exp: {resultado['expandidos']} | Tiempo: {resultado['tiempo_ms']:.4f} ms",
            fuente_pequena,
            NEGRO,
            600,
            y + 20
        )


def dibujar_interfaz():
    pantalla.fill(BLANCO)

    dibujar_texto(
        "ROBOT RESUELVE LABERINTOS",
        fuente_titulo,
        NEGRO,
        60,
        35
    )

    dibujar_texto(
        "Navegacion autonoma mediante busquedas",
        fuente_pequena,
        GRIS_OSCURO,
        62,
        85
    )


    texto_semilla = "-" if semilla_actual is None else str(semilla_actual)

    dibujar_texto(
        f"Nivel: {nivel_actual}",
        fuente_pequena,
        NEGRO,
        600,
        40
    )

    dibujar_texto(
        f"Semilla: {texto_semilla} | Intentos: {intentos_generacion}",
        fuente_pequena,
        GRIS_OSCURO,
        600,
        62
    )

    dibujar_laberinto()

    panel_x = 600

    dibujar_texto(
        "ESTADO DEL ROBOT",
        fuente,
        NEGRO,
        panel_x,
        140
    )

    dibujar_texto(
        f"Fila: {posicion_robot[0]}",
        fuente_pequena,
        AZUL,
        panel_x,
        180
    )

    dibujar_texto(
        f"Columna: {posicion_robot[1]}",
        fuente_pequena,
        AZUL,
        panel_x,
        200
    )

    dibujar_texto(
        f"Algoritmo: {algoritmo_actual}",
        fuente_pequena,
        NEGRO,
        panel_x,
        225
    )

    dibujar_texto(
        f"Estado: {estado_robot}",
        fuente_pequena,
        VERDE,
        panel_x,
        245
    )

    dibujar_texto(
        "COMPARACION DE ALGORITMOS",
        fuente,
        NEGRO,
        panel_x,
        290
    )

    dibujar_resultado("BFS", 320)
    dibujar_resultado("DFS", 360)
    dibujar_resultado("GREEDY", 400)
    dibujar_resultado("A*", 440)
    dibujar_resultado("HILL CLIMBING", 480)
    dibujar_resultado("SIMULATED ANNEALING", 520)

    dibujar_texto("CONTROLES", fuente_pequena, GRIS_OSCURO, 600, 565)
    dibujar_texto("A: BFS", fuente_pequena, NEGRO, 600, 585)
    dibujar_texto("D: DFS", fuente_pequena, NEGRO, 700, 585)
    dibujar_texto("G: Greedy", fuente_pequena, NEGRO, 800, 585)
    dibujar_texto("S: A*", fuente_pequena, NEGRO, 600, 605)
    dibujar_texto("H: Hill Climbing", fuente_pequena, NEGRO, 700, 605)
    dibujar_texto("M: Simulated Annealing", fuente_pequena, NEGRO, 600, 625)

    dibujar_texto("1/2/3: Facil / Medio / Dificil", fuente_pequena, NEGRO, 600, 650)
    dibujar_texto("R: Nuevo mismo nivel | 0: Lineal", fuente_pequena, NEGRO, 600, 670)


def iniciar_busqueda(algoritmo):
    global movimiento_automatico
    global esperando_recorrido
    global mostrar_exploracion
    global indice_camino, ultimo_movimiento
    global posicion_robot, estado_robot
    global camino_encontrado, casillas_exploradas
    global nodos_explorados, nodos_expandidos, longitud_camino
    global algoritmo_actual

    tiempo_inicio = time.perf_counter()

    if algoritmo == "BFS":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_bfs(inicio, meta)

    elif algoritmo == "DFS":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_dfs(inicio, meta)

    elif algoritmo == "GREEDY":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_greedy(inicio, meta)

    elif algoritmo == "A*":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_astar(inicio, meta)

    elif algoritmo == "HILL CLIMBING":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_hill_climbing(inicio, meta)

    elif algoritmo == "SIMULATED ANNEALING":
        camino_encontrado, casillas_exploradas, nodos_explorados, nodos_expandidos = buscar_camino_simulated_annealing(inicio, meta)

    tiempo_final = time.perf_counter()
    tiempo_ms = (tiempo_final - tiempo_inicio) * 1000

    algoritmo_actual = algoritmo
    posicion_robot = inicio
    indice_camino = 0

    movimiento_automatico = False
    esperando_recorrido = False
    mostrar_exploracion = True

    if camino_encontrado is not None:
        longitud_camino = len(camino_encontrado) - 1
        esperando_recorrido = True
        estado_robot = "Mostrando exploracion"
        ultimo_movimiento = pygame.time.get_ticks()

        resultados[algoritmo] = {
            "descubiertos": nodos_explorados,
            "expandidos": nodos_expandidos,
            "longitud": longitud_camino,
            "tiempo_ms": tiempo_ms
        }

        print("\nAlgoritmo:", algoritmo)
        print("Camino encontrado:", longitud_camino, "movimientos")
        print("Nodos descubiertos:", nodos_explorados)
        print("Nodos expandidos:", nodos_expandidos)
        print(f"Tiempo de busqueda: {tiempo_ms:.4f} ms")

    else:
        longitud_camino = 0
        estado_robot = "No existe camino"
        print("No se encontro un camino hasta la meta.")


def actualizar_movimiento_automatico():
    global movimiento_automatico
    global esperando_recorrido
    global indice_camino, ultimo_movimiento
    global posicion_robot, estado_robot

    tiempo_actual = pygame.time.get_ticks()

    if esperando_recorrido:
        if tiempo_actual - ultimo_movimiento >= ESPERA_EXPLORACION:
            esperando_recorrido = False
            movimiento_automatico = True
            estado_robot = "Recorrido automatico"
            ultimo_movimiento = tiempo_actual

    elif movimiento_automatico:
        if tiempo_actual - ultimo_movimiento >= INTERVALO_MOVIMIENTO:

            indice_camino += 1

            if indice_camino < len(camino_encontrado):
                posicion_robot = camino_encontrado[indice_camino]
                ultimo_movimiento = tiempo_actual

                if posicion_robot == meta:
                    estado_robot = "Meta alcanzada"
                    movimiento_automatico = False

            else:
                movimiento_automatico = False


reloj = pygame.time.Clock()

ejecutando = True

while ejecutando:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_a:
                iniciar_busqueda("BFS")

            elif evento.key == pygame.K_d:
                iniciar_busqueda("DFS")

            elif evento.key == pygame.K_g:
                iniciar_busqueda("GREEDY")

            elif evento.key == pygame.K_s:
                iniciar_busqueda("A*")

            elif evento.key == pygame.K_h:
                iniciar_busqueda("HILL CLIMBING")

            elif evento.key == pygame.K_m:
                iniciar_busqueda("SIMULATED ANNEALING")


            elif evento.key == pygame.K_0:
                cargar_laberinto("Lineal")

            elif evento.key == pygame.K_1:
                cargar_laberinto("Facil")

            elif evento.key == pygame.K_2:
                cargar_laberinto("Medio")

            elif evento.key == pygame.K_3:
                cargar_laberinto("Dificil")

            elif evento.key == pygame.K_r:
                if nivel_actual in NIVELES:
                    cargar_laberinto(nivel_actual)

            elif not movimiento_automatico and not esperando_recorrido:

                fila, columna = posicion_robot

                if evento.key == pygame.K_UP:
                    mover_robot(fila - 1, columna)

                elif evento.key == pygame.K_DOWN:
                    mover_robot(fila + 1, columna)

                elif evento.key == pygame.K_LEFT:
                    mover_robot(fila, columna - 1)

                elif evento.key == pygame.K_RIGHT:
                    mover_robot(fila, columna + 1)

    actualizar_movimiento_automatico()

    dibujar_interfaz()

    pygame.display.flip()

    reloj.tick(60)

pygame.quit()
sys.exit()