import ctypes
ctypes.windll.user32.SetProcessDPIAware()
import pyautogui
import cv2
import numpy as np
import pytesseract
import random
import time
import re
from datetime import datetime, timezone, timedelta

####################################
############# Fonction #############
####################################

def debug_visuel(screen, max_loc, template_w, template_h):
    """
    Affiche une fenêtre de debug permettant de visualiser la zone détectée
    lors d'un processus de détection d'image (par exemple avec cv2.matchTemplate).
    La fonction dessine un rectangle vert autour de la position détectée
    dans l'image fournie, affiche cette image pendant quelques secondes,
    puis ferme automatiquement la fenêtre OpenCV.

    Paramètres
    ----------
    screen : numpy.ndarray
        Image sur laquelle la détection a été effectuée.
    max_loc : tuple(int, int)
        Coordonnées (x, y) du coin supérieur gauche de la zone détectée.
    template_w : int
        Largeur du template utilisé pour la détection.
    template_h : int
        Hauteur du template utilisé pour la détection.
    """
    # Dessine un rectangle sur l'image pour visualiser la zone détectée
    cv2.rectangle(
        screen,                         # Image sur laquelle on dessine
        max_loc,                        # Coin supérieur gauche de la détection
        (max_loc[0] + template_w,       # Coin inférieur droit (x)
         max_loc[1] + template_h),      # Coin inférieur droit (y)
        (0, 255, 0),                    # Couleur du rectangle (vert en BGR)
        2                               # Épaisseur du trait
    )

    # Affiche l'image avec le rectangle dans une fenêtre nommée "DEBUG DETECTION"
    cv2.imshow("DEBUG DETECTION", screen)

    # Attend 5000 ms (5 secondes) pour permettre de voir le résultat
    cv2.waitKey(5000)

    # Ferme toutes les fenêtres OpenCV ouvertes
    cv2.destroyAllWindows()

def demander_entier(message : str, val_min : int, val_max : int) :
    """
    Demande à l'utilisateur de saisir un entier compris dans un intervalle donné.

    Paramètres
    ----------
    message : str
        Texte affiché à l'utilisateur pour demander la saisie.
    val_min : int
        Valeur minimale acceptée (incluse).
    val_max : int
        Valeur maximale acceptée (incluse).

    Retour
    ------
    int
        L'entier valide saisi par l'utilisateur.
    """

    # Sécurité : vérifier que l'intervalle est cohérent
    if val_min > val_max:
        raise ValueError(f"La valeur minimal ne peut pas être supérieur à valeur maximal")
    
    while True:
        try:
            # Lecture et nettoyage de l'entrée utilisateur
            entree = input(message).strip()

            # Conversion en entier
            valeur = int(entree)

            # Vérification de l'intervalle
            if valeur < val_min or valeur > val_max:
                print(f"Valeur invalide : entrez un nombre entre {val_min} et {val_max}.")
                continue

            # Valeur correcte → on la retourne
            return valeur

        except ValueError:
            # L'utilisateur n'a pas saisi un entier
            print("Erreur : merci de saisir un nombre entier.")

def zone_screen():
    """
    Permet à l'utilisateur de définir une zone de capture écran en utilisant la position de la souris.

    Retour
    ------
    tuple (x, y, width, height)
        x, y : coordonnées du coin supérieur gauche
        width : largeur de la zone
        height : hauteur de la zone
    """

    # Demande à l'utilisateur de positionner la souris sur le coin supérieur gauche
    print("Placez la souris sur le coin SUPÉRIEUR GAUCHE de la zone puis appuyez sur Entrée")
    input().strip()

    # Récupère la position actuelle de la souris
    x1, y1 = pyautogui.position()

    print(f"Coin supérieur gauche enregistré : ({x1}, {y1})")

    # Demande à l'utilisateur de positionner la souris sur le coin inférieur droit
    print("Placez la souris sur le coin INFÉRIEUR DROIT de la zone puis appuyez sur Entrée")
    input().strip()

    # Récupère la nouvelle position de la souris
    x2, y2 = pyautogui.position()

    print(f"Coin inférieur droit enregistré : ({x2}, {y2})")

    # Calcul de la largeur et de la hauteur de la zone
    width = x2 - x1
    height = y2 - y1

    # Sécurité : vérifier que la zone est valide
    if width <= 0 or height <= 0:
        raise ValueError(
            "Zone invalide : le coin inférieur droit doit être en bas à droite du coin supérieur gauche."
        )

    print(f"Zone de capture définie : x={x1}, y={y1}, largeur={width}, hauteur={height}")

    # Retourne les coordonnées et dimensions de la zone
    return x1, y1, width, height

def recherche_image(image: str, x1, y1, width, height):
    """
    Recherche une image dans une zone spécifique de l'écran.

    Paramètres
    ----------
    image : str
        Chemin vers l'image modèle à rechercher.
    x1, y1 : int
        Coordonnées du coin supérieur gauche de la zone de capture.
    width : int
        Largeur de la zone de capture.
    height : int
        Hauteur de la zone de capture.

    Retour
    ------
    tuple (x, y, w, h) | None
        - (x, y) : position du coin supérieur gauche de l'image trouvée
        - w, h : dimensions du template
        - None si l'image n'est pas détectée.
    """

    # Sécurité : vérifier que la zone demandée est valide
    if width <= 0 or height <= 0:
        raise ValueError("Zone de capture invalide (width ou height <= 0).")

    # Capture d'écran de la zone demandée
    screenshot = pyautogui.screenshot(region=(x1, y1, width, height))

    # Conversion de l'image PIL vers un format utilisable par OpenCV
    screen = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # Chargement de l'image template
    template = cv2.imread(image)

    # Sécurité : vérifier que l'image existe
    if template is None:
        raise FileNotFoundError(f"Image introuvable : {image}")

    # Récupération des dimensions du template
    template_h, template_w = template.shape[:2]

    # Recherche du template dans la capture d'écran
    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)

    # Extraction du meilleur match
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    #Pour un debug visuel
    #debug_visuel(screen, max_loc, template_w, template_h)

    # Seuil de détection (plus faible pour certains boutons)
    if image == "Ours/Images/Indicateur_marches.png" :
        threshold = 0.6
    else : 
        threshold = 0.8

    # Si la correspondance dépasse le seuil → image trouvée
    if max_val >= threshold:
        return max_loc[0], max_loc[1], template_w, template_h

    # Sinon on ne retourne rien
    return None

def attendre_image(image: str, x1, y1, width, height, timeout=30):
    """
    Attend qu'une image apparaisse dans une zone donnée de l'écran.

    Paramètres
    ----------
    image : str
        Chemin vers l'image à rechercher.
    x1, y1 : int
        Coordonnées du coin supérieur gauche de la zone de recherche.
    width : int
        Largeur de la zone de recherche.
    height : int
        Hauteur de la zone de recherche.
    timeout : int | float
        Temps maximum d'attente en secondes.

    Retour
    ------
    tuple (x, y, w, h) | None
        - (x, y) : position de l'image trouvée dans la zone
        - w, h : dimensions du template
        - None si l'image n'est pas trouvée avant la fin du timeout
    """

    # Enregistre l'heure de début pour mesurer le temps écoulé
    start = time.time()

    # Boucle jusqu'à ce que le temps maximum soit atteint
    while time.time() - start < timeout:

        # Recherche l'image dans la zone définie
        result = recherche_image(image, x1, y1, width, height)

        # Si l'image est trouvée, on retourne sa position
        if result is not None:
            return result

        # Petite pause pour éviter d'utiliser 100% du CPU
        time.sleep(0.1)

    # Si le timeout est atteint sans résultat
    return None

def click(ximage, yimage, template_w, template_h, x1, y1):
    """
    Clique sur une image détectée à l'écran.

    Paramètres
    ----------
    ximage, yimage : int
        Position de l'image trouvée dans la zone de recherche.
    template_w, template_h : int
        Largeur et hauteur de l'image détectée (template).
    x1, y1 : int
        Coordonnées du coin supérieur gauche de la zone de recherche.
    """

    # Conversion des coordonnées de la zone vers les coordonnées écran
    screen_x = x1 + ximage
    screen_y = y1 + yimage

    # Sécurité : éviter les erreurs si le template est trop petit
    if template_w < 10 or template_h < 10:
        raise ValueError("Le template est trop petit pour générer un clic aléatoire.")

    # Choix d'une position aléatoire à l'intérieur du bouton
    # (évite de cliquer toujours exactement au centre)
    x = screen_x + random.randint(5, template_w - 5)
    y = screen_y + random.randint(5, template_h - 5)

    # Déplacement progressif de la souris pour paraître humain
    pyautogui.moveTo(x, y, duration=random.uniform(0.15, 0.35))

    # Clic souris
    pyautogui.click()

    # Pause aléatoire après le clic
    # 10% du temps on simule une "pause humaine" plus longue
    if random.random() < 0.1:
        time.sleep(random.uniform(2, 4))
    else:
        time.sleep(random.uniform(0.3, 1.2))

def lire_compteur(image_icone, x1, y1, width, height, offset_x=2, text_w=80):
    """
    Lit un compteur HH:MM:SS ou MM:SS affiché à côté d'une icône.

    Retour
    ------
    tuple (h, m, s) ou None
    """

    # Recherche de l'icône (avec sécurité)
    result = attendre_image(image_icone, x1, y1, width, height, timeout=5)

    if result is None:
        print("Icône horloge introuvable")
        return None

    xi, yi, wi, hi = result

    # Zone du texte à droite de l'icône
    text_x = x1 + xi + wi + offset_x
    text_y = y1 + yi
    text_h = hi + 15

    # Capture écran
    screenshot = pyautogui.screenshot(region=(text_x, text_y, text_w, text_h))
    screen = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # Prétraitement OCR
    gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)

    thresh = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY_INV,
        11,
        2
    )

    thresh = cv2.resize(thresh, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

    # OCR
    config = '--psm 7 -c tessedit_char_whitelist=0123456789:'
    text = pytesseract.image_to_string(thresh, config=config)

    # Nettoyage
    text = text.strip()
    text = text.replace("O", "0")
    text = text.replace(" ", "")
    text = text.replace("\n", "")

    if not text:
        print("OCR vide")
        return None

    print("OCR détecté :", text)

    try:

        # Format avec :
        if ":" in text:

            parts = text.split(":")

            if len(parts) == 3:
                h, m, s = map(int, parts)

            elif len(parts) == 2:
                h = 0
                m, s = map(int, parts)

            else:
                return None

        # Format brut (000146)
        else:

            if len(text) == 6:  # HHMMSS
                h = int(text[:2])
                m = int(text[2:4])
                s = int(text[4:6])

            elif len(text) == 4:  # MMSS
                h = 0
                m = int(text[:2])
                s = int(text[2:4])

            else:
                return None

        # Sécurisation valeurs
        if s >= 60:
            s = 59

        if m >= 60:
            m = 59

        # Limitation à 1 minutes
        if h > 0:
            h, m, s = 0, 1, 0

        elif m > 1:
            m, s = 1, 0

        return (h, m, s)

    except ValueError:
        print("Erreur conversion OCR :", text)
        return None
    
def info() :
    ##Information sur le début de l'ours##
    utc_now = datetime.now(timezone.utc)

    #Heure
    h = demander_entier("Donner l'heure UTC à laquelle l'ours commence (ex : 20) : ",0, 23)

    #Minute
    m = demander_entier("Donner la minute à laquelle l'ours commence (ex : 15) : ",0, 59)

    set_time = datetime(
    year=utc_now.year,
    month=utc_now.month,
    day=utc_now.day,
    hour=h,
    minute= m,
    second=0,
    tzinfo=timezone.utc
    )

    tps_marche_perso = int(input("Combien de temps de marche jusqu'à l'ours avez vous (secondes) ? "))
    tps_decalage = int(input("De combien de temps le premier ralliement sera-t-il décalé par rapport au début de l'ours (seconde) ? "))
    nb_marches = int(input("Combien avez-vous de marche utilisant des héros pour rejoindre les autres ? "))
    nb_marches_tot = int(input("Combien avez-vous de marche au total pour rejoindre les autres ? "))

    return set_time, tps_marche_perso, tps_decalage, nb_marches, nb_marches_tot

##########################################################################################
def detecter_chiffre(screen):

    screen_gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)

    meilleur_score = 0
    meilleur_chiffre = None

    for i in range(1, 7):  # 1 à 6 seulement

        template = cv2.imread(f"Ours/Images/Chiffres/{i}.png")

        if template is None:
            continue

        template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

        result = cv2.matchTemplate(screen_gray, template_gray, cv2.TM_CCOEFF_NORMED)

        _, max_val, _, _ = cv2.minMaxLoc(result)

        print(f"score chiffre {i} :", max_val)

        if max_val > meilleur_score:
            meilleur_score = max_val
            meilleur_chiffre = i

    if meilleur_score > 0.6:
        return meilleur_chiffre

    return None

def lire_marches(x1, y1, width, height):

    result = recherche_image("Ours/Images/Indicateur_marches.png", x1, y1, width, height)

    # aucune marche active
    if result is None:
        return 0

    xi, yi, wi, hi = result

    # zone du chiffre
    text_x = x1 + xi + wi + 40
    text_y = y1 + yi
    text_w = 50
    text_h = hi

    screenshot = pyautogui.screenshot(region=(text_x, text_y, text_w, text_h))
    screen = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    #Debug
    #cv2.imshow("zone chiffre", screen)
    #cv2.waitKey(0)
    #cv2.destroyAllWindows()

    chiffre = detecter_chiffre(screen)

    if chiffre is None:
        print("Impossible de lire le chiffre")
        return None

    return chiffre
##########################################################################################

####################################
#############CODE Main##############
####################################

#Selection de la zone du jeu
x1, y1, width, height = zone_screen()

set_time, tps_marche_perso, tps_decalage,nb_marches, nb_marches_tot = info()

# Heure du premier ralliement perso lancé 
h_rallie_perso = set_time + timedelta(seconds=tps_decalage)
# Heure prevu de retour du 1er ralliement
h_retour_rallie_perso = h_rallie_perso + timedelta(seconds=tps_marche_perso * 2) + timedelta(minutes=5)

# Heure UTC actuelle
utc_now = datetime.now(timezone.utc)
print("Heure UTC :", utc_now)          # affiche date + heure UTC
print("Timestamp UTC :", utc_now.timestamp())  # en secondes depuis 1970-01-01

print("rallie lancé à ", h_rallie_perso)
print("rallie retour du ralliement à ", h_retour_rallie_perso)

xi, yi, wi, hi = recherche_image("Images/Bouton_Ralliement_ours.png", x1, y1, width, height)
click(xi, yi, wi, hi, x1, y1)

recherche_image("Ours/Images/Indicateur_marches.png", x1, y1, width, height)

recherche_image("Ours/Images/Indicateur_marches.png", x1, y1, width, height)

# marches_disponibles = lire_marches(x1, y1, width, height)

# if marches_disponibles == 0:
#     print("Plus de marches disponibles")
# else:
#     print("Marches disponibles :", marches_disponibles)