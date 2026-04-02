import ctypes
ctypes.windll.user32.SetProcessDPIAware()
import pyautogui
import cv2
import numpy as np
import pytesseract
import random
import time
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

def zone_screen():
    print("Placez la souris sur le coin SUPÉRIEUR GAUCHE de la zone et appuyez sur Entrée")
    input()
    x1, y1 = pyautogui.position()
    print(f"Côté supérieur gauche enregistré : ({x1}, {y1})")

    print("Placez la souris sur le coin INFÉRIEUR DROIT de la zone et appuyez sur Entrée")
    input()
    x2, y2 = pyautogui.position()
    print(f"Côté inférieur droit enregistré : ({x2}, {y2})")

    # Calculer largeur et hauteur
    width = x2 - x1
    height = y2 - y1

    print(f"Zone de capture définie : x={x1}, y={y1}, w={width}, h={height}")
    return x1, y1, width, height

def recherche_image(image : str, x1, y1, width, height) :
    # Capture écran entière ou une zone
    screenshot = pyautogui.screenshot(region=(x1, y1, width, height))

    # Convertir en format OpenCV
    screen = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # Recherche d'une image
    template = cv2.imread(image)
    template_h, template_w = template.shape[:2]
    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    if image == "Chasse/Images/Bouton_recherche.png" :
        threshold = 0.6
    else : 
        threshold = 0.8
    if max_val >= threshold:
        #print(f"Bouton {image} trouvé en :", max_loc)
        return max_loc[0], max_loc[1], template_w, template_h

def attendre_image(image, x1, y1, width, height, timeout=30):

    start = time.time()

    while time.time() - start < timeout:

        result = recherche_image(image, x1, y1, width, height)

        if result:
            return result
        
    return None

def click(ximage, yimage, template_w, template_h, x1, y1):

    screen_x = x1 + ximage
    screen_y = y1 + yimage

    #Centre du bouton
    #center_x = screen_x + template_w // 2
    #center_y = screen_y + template_h // 2

    # Décalage aléatoire pour paraître humain
    x = screen_x + random.randint(5, template_w - 5)
    y = screen_y + random.randint(5, template_h - 5)
    # déplacement progressif
    pyautogui.moveTo(x, y, duration=random.uniform(0.15, 0.35))
    pyautogui.click()
    # pause aléatoire après le clic
    if random.random() < 0.1:  # 10% du temps
        time.sleep(random.uniform(2,4))
    else : 
        time.sleep(random.uniform(0.3, 1.2))

def lire_compteur(image_icone, x1, y1, width, height, offset_x=2, text_w=80):

    # Cherche l'icône en boucle
    while True:
        result = recherche_image(image_icone, x1, y1, width, height)
        if result is not None:
            break

    xi, yi, wi, hi = result

    # Zone du texte à droite de l'icône
    text_x = x1 + xi + wi + offset_x
    text_y = y1 + yi
    text_h = hi + 15  # on augmente un peu la hauteur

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

    # Nettoyage texte
    text = text.strip()
    text = text.replace("O", "0")
    text = text.replace(" ", "")

    if not text:
        print("Horloge introuvable")
        return None

    print("OCR détecté :", text)

    try:
        # Si le texte contient ":", on split normalement
        if ":" in text:
            parts = text.split(":")
            if len(parts) == 3:
                h, m, s = map(int, parts)
            elif len(parts) == 2:
                h = 0
                m, s = map(int, parts)
            else:
                print("Format inattendu :", text)
                return None
        # Sinon, texte du type "000146" = HHMMSS
        else:
            if len(text) == 6:
                h = int(text[:2])
                m = int(text[2:4])
                s = int(text[4:6])
            elif len(text) == 4:  # MMSS
                h = 0
                m = int(text[:2])
                s = int(text[2:4])
            else:
                print("Format inattendu :", text)
                return None

        # Limitation à 4 minutes
        if h > 0:
            h, m, s = 0, 4, 0
        elif m > 4:
            m, s = 4, 0

        return (h, m, s)

    except ValueError:
        print("Erreur conversion texte :", text)
        return None

def envoie_marche_bete(i) :
    #Recherche bouton recherche/loupe
    print(f"\033[34mEnvoie de la marche n°{i}\033[0m")
    result = attendre_image("Chasse/Images/Bouton_recherche.png", x1, y1, width, height, timeout=5)
    if result != None :
        xi, yi, wi, hi = result
        click(xi, yi, wi, hi, x1, y1)
        print(f"Marche n°{i} : Bouton recherche trouvé")
    else :
        print(f"Marche n°{i} : Impossible de trouver le bouton recherche")
        return envoie_marche_bete(i)
    time.sleep(random.uniform(0.3, 1.2))

    #Recherche bouton rechercher bleu
    result = attendre_image("Chasse/Images/Bouton_rechercher.png", x1, y1, width, height, timeout=5)
    if result != None :
        xi, yi, wi, hi = result
        click(xi, yi, wi, hi, x1, y1)
        print(f"Marche n°{i} : Bouton rechercher trouvé")
    else :
        print(f"Marche n°{i} : Impossible de trouver le bouton recherche")
        pyautogui.press("esc")
        return envoie_marche_bete(i)
    time.sleep(random.uniform(0.3, 1.2))

    #Recherche bouton attaque rouge
    time.sleep(random.uniform(1, 2))
    result = attendre_image("Chasse/Images/Bouton_attaque.png", x1, y1, width, height, timeout=5)
    if result != None :
        xi, yi, wi, hi = result
        click(xi, yi, wi, hi, x1, y1)
        print(f"Marche n°{i} : Bouton attaque trouvé")
    else :
        print(f"Marche n°{i} : Impossible de trouver le bouton attaque")
        pyautogui.press("esc")
        return envoie_marche_bete(i)
    time.sleep(random.uniform(0.3, 1.2))

    #Recherche bouton deployer bleu
    h, m, s = lire_compteur("Chasse/Images/Icone_horloge.png",x1, y1, width, height)
    result = attendre_image("Chasse/Images/Bouton_deployer.png", x1, y1, width, height, timeout=5)
    if result != None :
        xi, yi, wi, hi = result
        click(xi, yi, wi, hi, x1, y1)
        print(f"Marche n°{i} : Bouton deployer trouvé")
        print(f"Marche {i} : Temps de marche de {h}h, {m}m et {s}s")
        delta = timedelta(hours = h, minutes=m, seconds=s + 5) 
        temps_marches[f"Marche{i}"] = utc_now + delta * 2 #Temps lancé + temps aller-retour
        print(f"Marche {i} à un temps de marche de {delta-timedelta(seconds=5)}. Retour prévu à {temps_marches[f"Marche{i}"]}")
        time.sleep(1)
    else : 
        print(f"Marche n°{i} : Impossible de trouver le bouton deployer")
        pyautogui.press("esc")
        return envoie_marche_bete(i)
    time.sleep(random.uniform(0.3, 1.2))
    
    #Si manque d'endurance
    result = attendre_image("Chasse/Images/Bouton_utiliser.png", x1, y1, width, height, timeout=5)
    if result is not None:
        print(f"Marche n°{i} : Manque d'endurance")
        xi, yi, wi, hi = result
        click(xi, yi, wi, hi, x1, y1)
        print(f"Marche n°{i} : Bouton utiliser trouvé")
        time.sleep(random.uniform(0.3, 1.2))
        result = attendre_image("Chasse/Images/Bouton_19.png", x1, y1, width, height, timeout=5)
        if result is not None : 
            xi, yi, wi, hi = result
            click(xi, yi, wi, hi, x1, y1)
            print(f"Marche n°{i} : Bouton x19 trouvé")
            time.sleep(random.uniform(0.3, 1.2))
            pyautogui.press("esc")
            time.sleep(random.uniform(0.3, 1.2))
            h, m, s = lire_compteur("Chasse/Images/Icone_horloge.png",x1, y1, width, height)
            result = attendre_image("Chasse/Images/Bouton_deployer.png", x1, y1, width, height, timeout=5)
            if result != None :
                xi, yi, wi, hi = result
                click(xi, yi, wi, hi, x1, y1)
                print(f"Marche n°{i} : Bouton deployer trouvé")
                #Calcule temps marche et retour
                print(f"Marche {i} : Temps de marche de {h}h, {m}m et {s}s")
                delta = timedelta(hours = h, minutes=m, seconds=s + 5) 
                temps_marches[f"Marche{i}"] = utc_now + delta * 2 #Temps lancé + temps aller-retour
                print(f"Marche {i} à un temps de marche de {delta-timedelta(seconds=5)}. Retour prévu à {temps_marches[f"Marche{i}"]}")
                time.sleep(1)
                time.sleep(random.uniform(0.3, 1.2))
            else : 
                print(f"Marche n°{i} : Impossible de trouver le bouton deployer")
                pyautogui.press("esc")
                time.sleep(random.uniform(0.3, 1.2))
                return envoie_marche_bete(i)
        else : 
            print(f"\033[31mMarche n°{i} : Impossible de trouver le bouton x19\033[0m")
            pyautogui.press("esc")
            pyautogui.press("esc")
            time.sleep(random.uniform(0.3, 1.2))
            return envoie_marche_bete(i)

####################################
############ CODE Main #############
####################################

#Selection de la zone du jeu
x1, y1, width, height = zone_screen()

# Heure UTC actuelle
# utc_now = datetime.now(timezone.utc)
# print("Heure UTC :", utc_now)          # affiche date + heure UTC
# print("Timestamp UTC :", utc_now.timestamp())  # en secondes depuis 1970-01-01

#Création de n marche(s)
temps_marches = {}
n = 0
while 0 >= n or  n > 6 :
    try:
        n = int(input("Combien de variables voulez-vous créer (1-6) ? "))
        if n < 1 or n > 6:
            print("Valeur invalide !")
    except ValueError:
        print("Merci de saisir un nombre entier.")
        continue

for i in range(1, n+1):
    # Stocker dans le dictionnaire
    temps_marches[f"Marche{i}"] = None

while True : 
    for i in range(1, n+1) :
        # Heure UTC actuelle
        utc_now = datetime.now(timezone.utc)
        if temps_marches[f"Marche{i}"] is None or temps_marches[f"Marche{i}"] <= utc_now :
            envoie_marche_bete(i)
            # Création d'un timedelta à partir du compteur
            # print(f"Marche {i} : Temps de marche de {h}h, {m}m et {s}s")
            # delta = timedelta(hours = h, minutes=m, seconds=s + 15) #Plus 15 le temps que le programme s'exécute
            # temps_marches[f"Marche{i}"] = utc_now + delta * 2 #Temps lancé + temps aller-retour
            # print(f"Marche {i} à un temps de marche de {delta}. Retour prévu à {temps_marches[f"Marche{i}"]}")
            # time.sleep(1)
        else :
            print(f"Marche {i} déjà envoyée, retour à {temps_marches[f"Marche{i}"]}")
            time.sleep(1)
            if i == n :
                print("")