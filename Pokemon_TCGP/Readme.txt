Codes réalisés pour le jeu Pokémon TCGP, ayant pour but d'aider l'utilisateur en donnant le meilleur choix pour l'ouverture d'un booster. Une partie "Code" pour un fonctionnement brut sur terminal., et une version "Application" avec interface graphique réalisée avec Kivy.
1. Dossier Application

	Contenu :
	main.py : script principal gérant la logique de l’application et les interactions utilisateur.
	boosters.py : module regroupant les données des extensions et la logique de traitement/comparaison des cartes.
	pokemonapp.kv : fichier définissant l’interface graphique avec Kivy.
	Image/ : ressources visuelles (cartes, éléments d’interface).
Statut : ⚠️ Non terminé et non maintenu.

2. Dossier Booster

	Contenu : fichiers de données des différentes extensions, définissant le contenu des boosters (cartes disponibles).

3. Dossier Code

	Contenu :
	Pokemon_TCGP.py : script principal pour la logique d’analyse des cartes.
	boosters.py : module de données regroupant les boosters et leurs cartes associées.
	cartes_extension.py : liste complète des cartes par extension.
	modif_liste.py : outil pour traiter et formater les listes de cartes.
	Image/ : visuels des cartes, organisés par extension.
Statut : Fonctionnel uniquement sur mon PC.  Tous les chemins (Tesseract, images, venv, etc.) sont spécifiques à mon environnement Windows et devront être adaptés pour fonctionner sur un autre ordinateur. Non maintenu.
