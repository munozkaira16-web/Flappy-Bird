#pgzero
import random

WIDTH = 800
HEIGHT = 450
TITLE = "Flappy Bird"
FPS = 60

# ====================================================================
#  IMÁGENES (ACTORES)
# ====================================================================

# Menú y fondos
fondo_menu = Actor("flappy_menu", (400, 225))
fondo_juego = Actor("cielo", (400, 225))      # fondo del nivel 1
fondo_tarde = Actor("tarde", (400, 225))      # fondo del nivel 2

# Nivel 1
pajaro = Actor("pajaro", (160, 220))
tubo_arriba = Actor("tubo_superior", (700, 0))
tubo_abajo = Actor("tubo_inferior", (700, 0))

# Nivel 2
pollito = Actor("pajaro_patas", (100, 300))   # el pollito con patas
imagen_plataforma = Actor("plataforma")       # se repite para cada plataforma
bandera = Actor("meta")                       # la meta del nivel 2

# Botones (imágenes)
boton_nivel1 = Actor("boton_nivel_1", (220, 345))
boton_nivel2 = Actor("boton_nivel_2", (580, 345))
boton_nivel2_bloqueado = Actor("boton_nivel_2_bloqueado", (580, 345))
boton_menu = Actor("boton_menu", (400, 340))   # "volver al menú" en las pantallas finales

# Compartido
corazon = Actor("vida", (100, 50))
diamante = Actor("diamante")                  # checkpoint (nivel 1 y nivel 2)

# ====================================================================
#  AJUSTES GENERALES
# ====================================================================

# Pon True para probar el nivel 2 sin tener que pasar el nivel 1
NIVEL2_SIEMPRE_ABIERTO = False

# Pon True para ver arriba a la izquierda dónde detecta tus clics (para revisar problemas)
MOSTRAR_DEPURACION = False

# ====================================================================
#  AJUSTES DEL NIVEL 1  (cambia estos números para probar)
# ====================================================================

GRAVEDAD = 0.35
SALTO = -6.5
VELOCIDAD_TUBOS = 3
HUECO = 190            # tamaño del espacio entre tubos
TUBOS_PARA_PASAR = 5   # tubos que hay que pasar para terminar el nivel
CHECKPOINTS = [2, 4]   # en qué tubos aparece un diamante de checkpoint
SUELO = 370

# ====================================================================
#  AJUSTES DEL NIVEL 2  (cambia estos números para probar)
# ====================================================================

SUELO2 = 370           # altura del suelo en tarde.png (súbelo o bájalo si no coincide)
VELOCIDAD_2 = 4        # velocidad al caminar
GRAVEDAD_2 = 0.6
SALTO_2 = -12
LARGO_MUNDO = 3000     # largo total del nivel (la pantalla sigue al pollito)
VELOCIDAD_ENEMIGO = 2
META_X = 2900          # dónde está la bandera final

# Diamantes de checkpoint (posición X en el mundo)
DIAMANTES2_X = [1050, 2175]

# Plataformas: (x, y, ancho aproximado). Se arman repitiendo plataforma.png
DATOS_PLATAFORMAS = [
    (500, 300, 160),
    (700, 240, 140),
    (1100, 300, 180),
    (1350, 240, 160),
    (1900, 300, 200),
    (2250, 260, 160),
]

# Enemigos: (x inicial, límite izquierdo, límite derecho)
DATOS_ENEMIGOS = [
    (880, 760, 1000),
    (1450, 1300, 1580),
    (1800, 1680, 1880),
    (2000, 1950, 2100),
    (2650, 2500, 2800),
]

# ====================================================================
#  BOTÓN PEQUEÑO MIENTRAS JUEGAS (rectángulo)
# ====================================================================

boton_atras = Rect(690, 405, 100, 36)      # "MENÚ" mientras juegas

# ====================================================================
#  VARIABLES DEL JUEGO
# ====================================================================

# pantallas: menu / jugando / nivel1_completo / nivel2 / nivel2_completo / fin
pantalla = "menu"
nivel = 1
vidas = 3
puntos = 0
tiempo = 0             # contador para las animaciones
mensaje_checkpoint = 0
mensaje_bloqueado = 0  # aviso "primero completa el nivel 1"
nivel1_superado = False
ultimo_clic = "ninguno"  # para la depuración
traza = "-"            # qué pasó en el último paso importante (depuración)
paso = "-"             # en qué parte del código estaba cuando algo falló
error_texto = ""       # si el juego falla, aquí se guarda el mensaje para mostrarlo

# --- Nivel 1 ---
velocidad_pajaro = 0
tubo_contado = False
esperando = True       # True = el pollito espera el primer toque
checkpoint = 0         # número de tubo guardado (0 = ninguno)
tubo_numero = 1        # número del tubo que está en pantalla
diamante_activo = False
diamante_y = 225

# --- Nivel 2 ---
vy = 0
en_suelo = True
camara_x = 0
checkpoint2_x = 100
diamantes2_tomados = [False, False]
invulnerable = 0

# Las plataformas y los enemigos se crean UNA sola vez al abrir el juego
plataformas = []       # cada una: (x, y, ancho, alto) en coordenadas del mundo
for x_p, y_p, ancho_p in DATOS_PLATAFORMAS:
    ancho_img = imagen_plataforma.width
    bloques = max(1, (ancho_p + ancho_img // 2) // ancho_img)
    plataformas.append((x_p, y_p, bloques * ancho_img, imagen_plataforma.height))

todos_enemigos = []
for datos_enemigo in DATOS_ENEMIGOS:
    nuevo_enemigo = Actor("enemy")
    nuevo_enemigo.datos = datos_enemigo
    todos_enemigos.append(nuevo_enemigo)
enemigos = []          # los que siguen vivos en el nivel 2


# ====================================================================
#  FUNCIONES AUXILIARES
# ====================================================================

def rect_de(actor, margen):
    # Rectángulo un poco más pequeño que la imagen (hitbox más justa)
    return Rect(actor.left + margen, actor.top + margen,
                actor.width - 2 * margen, actor.height - 2 * margen)


def flotar():
    # Sube y baja suavemente: va de -6 a +6
    return int(abs(tiempo % 40 - 20) * 0.6 - 6)


def es_tecla(key, nombre):
    # Compara la tecla sin fallar si el hub no conoce ese nombre
    try:
        return key == getattr(keys, nombre)
    except Exception:
        return False


def esta_pulsada(nombre):
    # ¿La tecla está apretada ahora? Sin fallar si el hub no la conoce
    try:
        return getattr(keyboard, nombre)
    except Exception:
        return False


def nivel2_desbloqueado():
    return nivel1_superado or NIVEL2_SIEMPRE_ABIERTO


def ir_al_menu():
    global pantalla
    pantalla = "menu"


# ====================================================================
#  NIVEL 1 (LA MAÑANA): LÓGICA
# ====================================================================

def colocar_tubos():
    global diamante_activo, diamante_y, tubo_numero
    centro = random.randint(150, 270)
    tubo_arriba.x = 800
    tubo_arriba.bottom = centro - HUECO // 2
    tubo_abajo.x = 800
    tubo_abajo.top = centro + HUECO // 2

    # ¿Este tubo lleva un diamante? Solo si es de checkpoint y aún no se tomó
    tubo_numero = puntos + 1
    diamante_activo = (tubo_numero in CHECKPOINTS) and (tubo_numero > checkpoint)
    diamante_y = centro


def reiniciar_pajaro():
    global velocidad_pajaro, tubo_contado, esperando, mensaje_checkpoint
    pajaro.pos = (160, 220)
    velocidad_pajaro = 0
    tubo_contado = False
    esperando = True
    mensaje_checkpoint = 0
    colocar_tubos()


def saltar():
    global velocidad_pajaro, esperando
    esperando = False
    velocidad_pajaro = SALTO


def empezar_juego():
    # Empieza el nivel 1
    global pantalla, nivel, vidas, puntos, checkpoint
    pantalla = "jugando"
    nivel = 1
    vidas = 3
    puntos = 0
    checkpoint = 0
    reiniciar_pajaro()


def perder_vida():
    global vidas, pantalla, puntos
    vidas = vidas - 1
    puntos = checkpoint    # vuelves al último checkpoint
    reiniciar_pajaro()
    if vidas <= 0:
        pantalla = "fin"


def actualizar_nivel1():
    global velocidad_pajaro, puntos, tubo_contado, pantalla
    global checkpoint, diamante_activo, mensaje_checkpoint, nivel1_superado

    # Mientras espera el primer toque, nada se mueve
    if esperando:
        return

    if mensaje_checkpoint > 0:
        mensaje_checkpoint = mensaje_checkpoint - 1

    velocidad_pajaro = velocidad_pajaro + GRAVEDAD
    pajaro.y = pajaro.y + velocidad_pajaro

    tubo_arriba.x = tubo_arriba.x - VELOCIDAD_TUBOS
    tubo_abajo.x = tubo_abajo.x - VELOCIDAD_TUBOS

    if tubo_arriba.right < 0:
        colocar_tubos()
        tubo_contado = False

    if tubo_arriba.right < pajaro.left and tubo_contado == False:
        puntos = puntos + 1
        tubo_contado = True
        if puntos >= TUBOS_PARA_PASAR:
            nivel1_superado = True          # ¡se desbloquea el nivel 2!
            pantalla = "nivel1_completo"
            return

    caja_pajaro = rect_de(pajaro, 10)

    # Suelo, techo y tubos
    if pajaro.top < 0 or pajaro.bottom > SUELO:
        perder_vida()
        return
    if caja_pajaro.colliderect(rect_de(tubo_arriba, 0)) or \
       caja_pajaro.colliderect(rect_de(tubo_abajo, 0)):
        perder_vida()
        return

    # Diamante de checkpoint
    if diamante_activo:
        caja_diamante = Rect(tubo_arriba.x - 22, diamante_y - 45, 44, 90)
        if caja_pajaro.colliderect(caja_diamante):
            checkpoint = tubo_numero
            diamante_activo = False
            mensaje_checkpoint = 90


# ====================================================================
#  NIVEL 2 (LA TARDE): LÓGICA
# ====================================================================

def posicionar_pollito(x):
    global vy, en_suelo, camara_x
    pollito.x = x
    pollito.bottom = SUELO2
    vy = 0
    en_suelo = True
    camara_x = max(0, min(pollito.x - 250, LARGO_MUNDO - WIDTH))


def crear_enemigos():
    while len(enemigos) > 0:      # vaciar la lista (sin usar .clear())
        enemigos.pop()
    for e in todos_enemigos:
        x, minimo, maximo = e.datos
        e.x = x
        e.bottom = SUELO2
        e.minimo = minimo
        e.maximo = maximo
        e.direccion = 1
        enemigos.append(e)


def empezar_nivel2():
    # Empieza el nivel 2 (siempre se llama desde el menú)
    global pantalla, nivel, vidas, puntos, checkpoint2_x
    global invulnerable, mensaje_checkpoint, paso
    paso = "empezar_nivel2: preparando"
    pantalla = "nivel2"
    nivel = 2
    vidas = 3
    puntos = 0
    checkpoint2_x = 100
    for i in range(len(diamantes2_tomados)):
        diamantes2_tomados[i] = False
    invulnerable = 0
    mensaje_checkpoint = 0
    paso = "empezar_nivel2: creando enemigos"
    crear_enemigos()
    paso = "empezar_nivel2: colocando al pollito"
    posicionar_pollito(100)
    paso = "empezar_nivel2: listo"


def saltar2():
    global vy, en_suelo
    if en_suelo:
        vy = SALTO_2
        en_suelo = False


def perder_vida2():
    global vidas, pantalla, invulnerable
    vidas = vidas - 1
    if vidas <= 0:
        pantalla = "fin"
        return
    posicionar_pollito(checkpoint2_x)   # vuelves al último diamante
    invulnerable = 90                   # 1.5 segundos sin que te hagan daño


def actualizar_nivel2():
    global vy, en_suelo, camara_x, puntos, checkpoint2_x
    global mensaje_checkpoint, invulnerable, pantalla, paso

    if mensaje_checkpoint > 0:
        mensaje_checkpoint = mensaje_checkpoint - 1
    if invulnerable > 0:
        invulnerable = invulnerable - 1

    # Caminar a los lados (flechas o A / D)
    paso = "N2: teclado"
    if esta_pulsada("left") or esta_pulsada("a"):
        pollito.x = pollito.x - VELOCIDAD_2
    if esta_pulsada("right") or esta_pulsada("d"):
        pollito.x = pollito.x + VELOCIDAD_2
    if pollito.left < 0:
        pollito.x = pollito.width // 2
    if pollito.right > LARGO_MUNDO:
        pollito.x = LARGO_MUNDO - pollito.width // 2

    # Gravedad, suelo y plataformas (solo se aterriza desde arriba)
    paso = "N2: gravedad y plataformas"
    bottom_anterior = pollito.bottom
    vy = vy + GRAVEDAD_2
    pollito.y = pollito.y + vy
    en_suelo = False

    if pollito.bottom >= SUELO2:
        pollito.bottom = SUELO2
        vy = 0
        en_suelo = True
    elif vy >= 0:
        for p in plataformas:
            p_izq = p[0]
            p_der = p[0] + p[2]
            p_arriba = p[1]
            sobre_plataforma = (pollito.right - 10 > p_izq and
                                pollito.left + 10 < p_der)
            if sobre_plataforma and bottom_anterior <= p_arriba and pollito.bottom >= p_arriba:
                pollito.bottom = p_arriba
                vy = 0
                en_suelo = True
                break

    paso = "N2: enemigos"
    caja_pollito = rect_de(pollito, 10)

    # Enemigos: caminan de un lado a otro, como los de Mario
    for e in enemigos:
        e.x = e.x + VELOCIDAD_ENEMIGO * e.direccion
        if e.x > e.maximo:
            e.direccion = -1
        if e.x < e.minimo:
            e.direccion = 1

    for e in enemigos[:]:
        if caja_pollito.colliderect(rect_de(e, 6)):
            if vy > 0 and bottom_anterior <= e.top + 20:
                # Saltaste encima: ¡lo vences!
                enemigos.remove(e)
                vy = -9
                puntos = puntos + 1
            elif invulnerable == 0:
                perder_vida2()      # el enemigo te toca: pierdes una vida
                return

    # Diamantes de checkpoint
    paso = "N2: diamantes"
    for i in range(len(DIAMANTES2_X)):
        if diamantes2_tomados[i] == False:
            caja_diamante = Rect(DIAMANTES2_X[i] - 25, SUELO2 - 60 - 45, 50, 90)
            if caja_pollito.colliderect(caja_diamante):
                diamantes2_tomados[i] = True
                checkpoint2_x = DIAMANTES2_X[i]
                mensaje_checkpoint = 90

    # Meta: la bandera
    paso = "N2: bandera"
    bandera.x = META_X
    bandera.bottom = SUELO2
    if caja_pollito.colliderect(rect_de(bandera, 0)):
        pantalla = "nivel2_completo"
        return

    # La cámara sigue al pollito
    camara_x = max(0, min(pollito.x - 250, LARGO_MUNDO - WIDTH))


# ====================================================================
#  CONTROLES
# ====================================================================

def manejar_mouse(pos, button):
    global mensaje_bloqueado, traza

    if pantalla == "menu":
        if button == mouse.LEFT:
            if boton_nivel1.collidepoint(pos):
                empezar_juego()
            elif boton_nivel2.collidepoint(pos):
                if nivel2_desbloqueado():
                    traza = "clic en NIVEL 2: abriendo..."
                    empezar_nivel2()
                    traza = "NIVEL 2 abierto (pantalla: " + pantalla + ")"
                else:
                    traza = "clic en NIVEL 2: sigue BLOQUEADO"
                    mensaje_bloqueado = 120
    elif pantalla == "jugando":
        if boton_atras.collidepoint(pos):
            ir_al_menu()
        else:
            saltar()
    elif pantalla == "nivel2":
        if boton_atras.collidepoint(pos):
            ir_al_menu()
    else:
        # nivel1_completo, nivel2_completo y fin
        if boton_menu.collidepoint(pos):
            ir_al_menu()


def manejar_tecla(key):
    global mensaje_bloqueado

    if pantalla == "menu":
        if es_tecla(key, "K_1") or es_tecla(key, "RETURN"):
            empezar_juego()
        elif es_tecla(key, "K_2"):
            if nivel2_desbloqueado():
                empezar_nivel2()
            else:
                mensaje_bloqueado = 120
    elif pantalla == "jugando":
        if es_tecla(key, "SPACE"):
            saltar()
    elif pantalla == "nivel2":
        if es_tecla(key, "SPACE") or es_tecla(key, "UP"):
            saltar2()
    else:
        # nivel1_completo, nivel2_completo y fin
        if es_tecla(key, "RETURN"):
            ir_al_menu()


# ====================================================================
#  DIBUJO
# ====================================================================

def dibujar_vidas():
    screen.draw.text("Vidas:", (20, 18), color="white", fontsize=22,
                     ocolor="black", owidth=1)
    for numero in range(vidas):
        corazon.pos = (110 + numero * 42, 31)
        corazon.draw()


def dibujar_diamante(x, y):
    diamante.pos = (int(x), int(y))
    diamante.draw()


def dibujar_menu():
    fondo_menu.draw()
    screen.draw.text("Elige un nivel", center=(400, 268), color="white",
                     fontsize=26, ocolor="black", owidth=1)

    boton_nivel1.draw()

    if nivel2_desbloqueado():
        boton_nivel2.draw()
    else:
        boton_nivel2_bloqueado.draw()      # versión gris con candado

    if mensaje_bloqueado > 0:
        screen.draw.text("¡Primero completa el nivel 1!", center=(400, 425),
                         color="yellow", fontsize=26, ocolor="black", owidth=1)
    else:
        screen.draw.text("Haz clic en un nivel (o pulsa 1 / 2)", center=(400, 425),
                         color="white", fontsize=20, ocolor="black", owidth=1)

    if MOSTRAR_DEPURACION:
        screen.draw.text("clic: " + ultimo_clic, (8, 6), color=(40, 40, 40),
                         fontsize=16)
        screen.draw.text("nivel 1 superado: " + str(nivel1_superado) +
                         " | nivel 2 desbloqueado: " + str(nivel2_desbloqueado()),
                         (8, 24), color=(40, 40, 40), fontsize=16)
        screen.draw.text("último paso: " + traza, (8, 42), color=(40, 40, 40),
                         fontsize=16)


def dibujar_boton_atras():
    screen.draw.filled_rect(boton_atras, (70, 70, 70))
    screen.draw.rect(boton_atras, "white")
    screen.draw.text("MENÚ", center=boton_atras.center, color="white", fontsize=20)


def dibujar_con_camara(actor):
    # Dibuja un actor del mundo moviéndolo según la cámara
    actor.x = actor.x - camara_x
    actor.draw()
    actor.x = actor.x + camara_x


def dibujar_plataforma(p):
    izquierda = p[0] - camara_x
    if izquierda + p[2] < 0 or izquierda > WIDTH:
        return    # fuera de la pantalla
    ancho_bloque = imagen_plataforma.width
    alto_bloque = imagen_plataforma.height
    for i in range(p[2] // ancho_bloque):
        imagen_plataforma.x = izquierda + i * ancho_bloque + ancho_bloque // 2
        imagen_plataforma.y = p[1] + alto_bloque // 2
        imagen_plataforma.draw()


def dibujar_nivel1():
    fondo_juego.draw()
    tubo_arriba.draw()
    tubo_abajo.draw()
    if diamante_activo:
        dibujar_diamante(tubo_arriba.x, diamante_y + flotar())
    pajaro.draw()

    screen.draw.text("Puntos: " + str(puntos) + "/" + str(TUBOS_PARA_PASAR),
                     (20, 62), color="white", fontsize=22)
    if checkpoint > 0:
        screen.draw.text("Checkpoint: tubo " + str(checkpoint),
                         (20, 88), color=(0, 230, 255), fontsize=20,
                         ocolor="black", owidth=1)
    screen.draw.text("Nivel 1 - La mañana", (330, 18), color="white", fontsize=22)
    dibujar_vidas()

    if mensaje_checkpoint > 0:
        screen.draw.text("¡CHECKPOINT!", (300, 120), color="yellow",
                         fontsize=40, ocolor="black", owidth=1)
    if esperando:
        screen.draw.text("¡Pulsa ESPACIO o haz clic para empezar!",
                         (200, 300), color="white", fontsize=26)
    else:
        screen.draw.text("ESPACIO o clic para volar", (535, 18),
                         color="white", fontsize=18)
    dibujar_boton_atras()


def dibujar_nivel2():
    global paso
    paso = "dibujo N2: fondo y plataformas"
    fondo_tarde.draw()

    for p in plataformas:
        dibujar_plataforma(p)

    paso = "dibujo N2: diamantes, bandera y enemigos"

    for i in range(len(DIAMANTES2_X)):
        if diamantes2_tomados[i] == False:
            dibujar_diamante(DIAMANTES2_X[i] - camara_x,
                             SUELO2 - 60 + flotar())

    bandera.x = META_X
    bandera.bottom = SUELO2
    dibujar_con_camara(bandera)

    for e in enemigos:
        dibujar_con_camara(e)

    # Parpadea mientras es invulnerable
    paso = "dibujo N2: pollito y textos"
    if invulnerable == 0 or (tiempo // 5) % 2 == 0:
        dibujar_con_camara(pollito)

    screen.draw.text("Puntos: " + str(puntos), (20, 62), color="white",
                     fontsize=22, ocolor="black", owidth=1)
    screen.draw.text("Nivel 2 - La tarde", (330, 18), color="white",
                     fontsize=22, ocolor="black", owidth=1)
    screen.draw.text("FLECHAS para moverte, ESPACIO para saltar", (440, 50),
                     color="white", fontsize=16, ocolor="black", owidth=1)
    screen.draw.text("Salta sobre los enemigos para vencerlos", (440, 70),
                     color="white", fontsize=16, ocolor="black", owidth=1)
    dibujar_vidas()
    if mensaje_checkpoint > 0:
        screen.draw.text("¡CHECKPOINT!", (300, 120), color="yellow",
                         fontsize=40, ocolor="black", owidth=1)
    if MOSTRAR_DEPURACION:
        screen.draw.text("N2 corriendo | x=" + str(int(pollito.x)) +
                         " | enemigos=" + str(len(enemigos)),
                         (8, 100), color="white", fontsize=16,
                         ocolor="black", owidth=1)
    dibujar_boton_atras()


def dibujar_nivel1_completo():
    fondo_juego.draw()
    screen.draw.text("¡NIVEL 1 COMPLETADO!", center=(400, 130), color="white",
                     fontsize=40, ocolor="black", owidth=1)
    screen.draw.text("¡Nivel 2 desbloqueado!", center=(400, 200), color="yellow",
                     fontsize=30, ocolor="black", owidth=1)
    boton_menu.draw()
    screen.draw.text("o pulsa ENTER", center=(400, 420), color="white",
                     fontsize=20, ocolor="black", owidth=1)


def dibujar_nivel2_completo():
    fondo_tarde.draw()
    screen.draw.text("¡NIVEL 2 COMPLETADO!", center=(400, 120), color="white",
                     fontsize=40, ocolor="black", owidth=1)
    screen.draw.text("Nivel 3 - La noche: ¡el tesoro te espera!",
                     center=(400, 185), color="white", fontsize=26,
                     ocolor="black", owidth=1)
    screen.draw.text("(próximamente)", center=(400, 225), color="white",
                     fontsize=22, ocolor="black", owidth=1)
    boton_menu.draw()
    screen.draw.text("o pulsa ENTER", center=(400, 420), color="white",
                     fontsize=20, ocolor="black", owidth=1)


def dibujar_fin():
    if nivel == 2:
        fondo_tarde.draw()
    else:
        fondo_juego.draw()
    screen.draw.text("FIN DEL JUEGO", center=(400, 140), color="white",
                     fontsize=40, ocolor="black", owidth=1)
    screen.draw.text("Puntuacion: " + str(puntos), center=(400, 205),
                     color="white", fontsize=26, ocolor="black", owidth=1)
    boton_menu.draw()
    screen.draw.text("o pulsa ENTER", center=(400, 420), color="white",
                     fontsize=20, ocolor="black", owidth=1)


def dibujar_todo():
    if pantalla == "menu":
        dibujar_menu()
    elif pantalla == "jugando":
        dibujar_nivel1()
    elif pantalla == "nivel2":
        dibujar_nivel2()
    elif pantalla == "nivel1_completo":
        dibujar_nivel1_completo()
    elif pantalla == "nivel2_completo":
        dibujar_nivel2_completo()
    else:
        dibujar_fin()


# ====================================================================
#  ACTUALIZAR
# ====================================================================

def actualizar_todo():
    global tiempo, mensaje_bloqueado
    tiempo = tiempo + 1

    if mensaje_bloqueado > 0:
        mensaje_bloqueado = mensaje_bloqueado - 1

    if pantalla == "jugando":
        actualizar_nivel1()
    elif pantalla == "nivel2":
        actualizar_nivel2()


# ====================================================================
#  AVISO DE ERRORES (muestra en pantalla qué falló y en qué línea)
# ====================================================================

def describir_error(e):
    try:
        texto = str(e)
    except Exception:
        texto = "error desconocido"
    return texto + "   [pantalla: " + pantalla + " | paso: " + paso + "]"


def update(dt):
    global error_texto
    if error_texto != "":
        return
    try:
        actualizar_todo()
    except Exception as e:
        error_texto = describir_error(e)
        print("ERROR REAL: " + error_texto)


def draw():
    global error_texto
    if error_texto != "":
        # Pantalla de error muy simple: solo color blanco y líneas cortas
        screen.fill((20, 20, 20))
        screen.draw.text("EL JUEGO TUVO UN ERROR", (40, 40), color="white", fontsize=36)
        y = 110
        for inicio in range(0, len(error_texto), 60):
            screen.draw.text(error_texto[inicio:inicio + 60], (40, y),
                             color="white", fontsize=24)
            y = y + 30
        screen.draw.text("Pulsa una tecla para volver al menu", (40, 390),
                         color="white", fontsize=22)
        return
    try:
        dibujar_todo()
    except Exception as e:
        error_texto = describir_error(e)
        print("ERROR REAL: " + error_texto)


def on_mouse_down(button, pos):
    global error_texto, ultimo_clic
    # Por si el sistema entrega los datos en el otro orden (pos, button)
    if hasattr(button, "__len__") and not hasattr(pos, "__len__"):
        button, pos = pos, button
    ultimo_clic = str(pos) + "  botón " + str(button)
    if error_texto != "":
        return
    try:
        manejar_mouse(pos, button)
    except Exception as e:
        error_texto = describir_error(e)
        print("ERROR REAL: " + error_texto)


def on_key_down(key):
    global error_texto, pantalla
    if error_texto != "":
        error_texto = ""
        pantalla = "menu"
        return
    try:
        manejar_tecla(key)
    except Exception as e:
        error_texto = describir_error(e)
        print("ERROR REAL: " + error_texto)