# Import les boosters et la liste des cartes disponibles dans chaque booster, avec cartes nom + numéro
from boosters import *  # Assure-toi que boosters.py existe et contient les données

def comparer_boosters(extension_choisie, input_utilisateur):
    # Initialise un dictionnaire de résultats avec les noms des boosters comme clés, et 0 comme valeur
    resultats = {booster: 0 for booster in boosters[extension_choisie].keys()}

    # Vérifier si l'extension choisie existe dans le dictionnaire 'boosters'
    if extension_choisie in boosters:
        # Récupérer les boosters pour l'extension choisie
        boosters_extension = boosters[extension_choisie]
        
        # Parcourir chaque booster et les cartes associées dans l'extension
        for booster, cartes in boosters_extension.items():
            for carte in cartes:
                # Vérifier si le numéro de la carte est présent dans la liste de cartes de l'utilisateur
                if carte["numero"] in input_utilisateur:
                    resultats[booster] += 1  # Ajouter 1 au compteur pour ce booster s'il y a une carte manquante
    else:
        print("Extension non valide.")  # Afficher un message si l'extension choisie n'est pas dans le dictionnaire

    # Afficher le nombre de cartes manquantes pour chaque booster
    for booster, nombre in resultats.items():
        print(f"{booster} contient {nombre} de vos cartes manquantes .")  # Afficher les résultats

    # Trouver le nombre maximal de cartes manquantes
    cartes_max = max(resultats.values())
    # Trouver tous les boosters ayant ce nombre maximal de cartes manquantes
    boosters_max = [booster for booster, nombre in resultats.items() if nombre == cartes_max]

    # Afficher les boosters ayant le plus grand nombre de cartes manquantes
    if len(boosters_max) == 1:
        print(f"Le booster avec le plus de cartes manquantes ({cartes_max} carte(s)) est '{boosters_max[0]}'. Il est conseillé d'ouvrir ce booster.")
    else:
        print(f"Les boosters avec le plus de cartes manquantes ({cartes_max} carte(s)) sont donc : {', '.join(boosters_max)}. Il est conseillé d'ouvrir ces boosters.")

##########################################################################################
####################----------------------------------------------#######################
####################                     MAIN                     #######################
####################----------------------------------------------#######################
##########################################################################################
while True :
#########################
# Sélection de l'extension
#########################
    while True:
        extension_choisie = input("\nChoisissez une extension : \n1 : Puissance Génétique\n2 : L'île Fabuleuse\n3 : Choc Spatio-Temporel\n4 : Lumière Triomphale\n" \
        "5 : Réjouissances Rayonnantes\n6 : Gardiens Astraux\nVotre choix ? : ")
        if extension_choisie == "1":
            extension_choisie = "Puissance Génétique"
            nb_carte_extension = "/226"
            nb_carte_extension_totale = 286
            break
        elif extension_choisie == "2":
            extension_choisie = "L'île Fabuleuse"
            nb_carte_extension = "/068"
            nb_carte_extension_totale = 86
            break
        elif extension_choisie == "3":
            extension_choisie = "Choc Spatio-Temporel"
            nb_carte_extension = "/155"
            nb_carte_extension_totale = 207
            break
        elif extension_choisie == "4":
            extension_choisie = "Lumière Triomphale"
            nb_carte_extension = "/075"
            nb_carte_extension_totale = 96
            break
        elif extension_choisie == "5":
            extension_choisie = "Réjouissances Rayonnantes"
            nb_carte_extension = "/072"
            nb_carte_extension_totale = 111
            break
        elif extension_choisie == "6":
            extension_choisie = "Gardiens Astraux"
            nb_carte_extension = "/155"
            nb_carte_extension_totale = 239
            break
        else:
            print("L'extension indiquée n'existe pas. Essayez à nouveau.")
    print(f"Vous avez choisi l'extension {extension_choisie}\n")

    #####################
    # Sélection des cartes
    #####################
    input_utilisateur = [int(x) for x in input("Entrez les numéros de carte à vérifier (séparés par des espaces ex : 069 087 150): ").split(" ")]
    input_utilisateur = list(set(input_utilisateur))  # Supprimer les doublons
    print(f"La liste des cartes que vous souhaitez vérifier est : {input_utilisateur}")

    # Vérification des cartes existantes
    input_utilisateur_valide = []
    for numero_carte in input_utilisateur:
        if numero_carte == 0 :
            print(f"La carte n°{numero_carte} n'existe pas pour cette extension et a été supprimée de votre liste.")
        elif numero_carte <= nb_carte_extension_totale:
            input_utilisateur_valide.append(str(numero_carte).zfill(3))
        else:
            print(f"La carte n°{numero_carte} n'existe pas pour cette extension et a été supprimée de votre liste.")

    input_utilisateur = sorted(set(input_utilisateur_valide))  # Trie et évite les doublons
    input_utilisateur = [f"{numero}{nb_carte_extension}" for numero in input_utilisateur]
    print(f"Après vérification de l'existence des cartes, la liste des cartes que vous souhaitez vérifier est : {input_utilisateur}")

    #####################
    # Compare les cartes
    #####################
    comparer_boosters(extension_choisie, input_utilisateur)

    #####################
    # Reset du programme
    #####################
    reponse = input("Souhaitez-vous recommencer pour une autre extension ? (o/n) : \n").lower()
    if reponse != "o":
        print("Merci d'avoir utilisé le programme. À bientôt !\n")
        break