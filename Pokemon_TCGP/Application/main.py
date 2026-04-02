# Importation des modules Kivy nécessaires
from kivy.app import App  # Classe de base pour toute application Kivy
from kivy.uix.screenmanager import ScreenManager, Screen  # Pour gérer plusieurs écrans
from kivy.uix.boxlayout import BoxLayout  # Layout en boîte (vertical ou horizontal)
from kivy.properties import ObjectProperty, StringProperty  # Propriétés pour le binding
from kivy.uix.image import Image  # Affichage d'images
from kivy.uix.behaviors import ButtonBehavior  # Comportement bouton à appliquer à d'autres widgets
from kivy.uix.label import Label  # Affichage de texte
from kivy.uix.checkbox import CheckBox  # Case à cocher (non utilisée ici mais importée)
from kivy.uix.button import Button  # Boutons classiques
from kivy.uix.gridlayout import GridLayout  # Layout en grille
from boosters import boosters  # Dictionnaire contenant les données de cartes par extension
import re  # Pour la gestion de tri alphanumérique

# ----------- ÉCRAN DE SÉLECTION D'EXTENSION ----------- #
class ExtensionScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical')  # Layout principal vertical

        # Titre affiché en haut
        titre = Label(text="Choisissez une extension :", size_hint=(1, 0.1), font_size='20sp')
        layout.add_widget(titre)

        # Grille pour les boutons d’extensions
        boutons_layout = GridLayout(cols=2, spacing=10, padding=10, size_hint=(1, 0.9))
        for extension in boosters.keys():  # Pour chaque extension présente dans le dictionnaire
            btn = Button(text=extension)
            btn.bind(on_release=self.on_extension_selected)  # Quand on clique, on appelle la méthode
            boutons_layout.add_widget(btn)

        layout.add_widget(boutons_layout)
        self.add_widget(layout)

    def on_extension_selected(self, instance):
        # Méthode appelée lorsqu'une extension est sélectionnée
        extension_choisie = instance.text
        self.manager.get_screen('cartes').charger_cartes(extension_choisie)
        self.manager.current = 'cartes'  # On passe à l'écran des cartes

# ----------- ÉCRAN DE SÉLECTION DES CARTES ----------- #
class CartesSelectionScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_cartes = []          # Liste des cartes sélectionnées par l’utilisateur
        self.selected_extension = None     # Extension en cours de visualisation

    @staticmethod
    def extraire_num(carte):
        """
        Trie les cartes par leur numéro.
        Gère les cas comme "12a", "12b" via regex.
        """
        num_str = carte["numero"].split("/")[0]
        return [int(part) if part.isdigit() else part for part in re.split(r'(\d+)', num_str)]

    def charger_cartes(self, extension_choisie):
        """Sauvegarde l'extension choisie et passe à l'écran pour affichage."""
        self.selected_extension = extension_choisie
        self.manager.current = "cartes"

    def on_pre_enter(self):
        # Nettoie l’ancien contenu
        self.ids.layout_cartes.clear_widgets()

        # Récupère toutes les cartes uniques par numéro
        cartes_set = {}
        for booster_nom, cartes in boosters[self.selected_extension].items():
            for carte in cartes:
                numero = carte["numero"]
                if numero not in cartes_set:
                    cartes_set[numero] = carte

        # Trie les cartes par numéro
        cartes_triees = sorted(cartes_set.values(), key=self.extraire_num)

        # Crée un nouveau GridLayout adaptatif
        cartes_grid = GridLayout(cols=1, spacing=10, size_hint_y=None, size_hint_x=None)
        cartes_grid.bind(minimum_height=cartes_grid.setter('height'))
        cartes_grid.bind(minimum_width=cartes_grid.setter('width'))

        # Ajoute les cartes dans le layout
        for carte in cartes_triees:
            cartes_grid.add_widget(CarteItem(carte=carte, screen=self))

        # Calcule dynamiquement le nombre de colonnes selon la taille de la fenêtre
        def update_cols(*args):
            largeur = self.width
            carte_largeur = 120 + 10  # largeur de carte + spacing
            cartes_grid.cols = max(1, int(largeur / carte_largeur))

        # Liaison automatique au redimensionnement
        self.bind(size=update_cols)
        update_cols()

        # Ajoute le layout contenant les cartes au layout principal
        self.ids.layout_cartes.add_widget(cartes_grid)

# ----------- WIDGET POUR AFFICHER UNE CARTE ----------- #
class CarteItem(ButtonBehavior, BoxLayout):
    carte = ObjectProperty()  # Propriété contenant les données de la carte

    def __init__(self, carte, screen, **kwargs):
        # Box verticale avec taille fixe
        super().__init__(orientation='vertical', size_hint=(None, None), width=120, height=160, **kwargs)
        self.screen = screen
        self.selected = False  # État sélectionné ou non
        self.image = Image(source=carte["image"], size_hint=(1, 0.75))  # Image de la carte
        self.label = Label(text=f"{carte['nom']}\n({carte['numero']})", halign="center", size_hint=(1, 0.25))
        self.label.text_size = (self.width, None)
        self.label.valign = "top"

        self.add_widget(self.image)
        self.add_widget(self.label)

        self.carte = carte
        self.update_background()  # Mise à jour visuelle

    def on_press(self):
        """Gère la sélection/désélection de la carte."""
        numero = self.carte["numero"]
        if self.selected:
            self.screen.selected_cartes.remove(numero)
        else:
            self.screen.selected_cartes.append(numero)
        self.selected = not self.selected
        self.update_background()

    def update_background(self):
        """Change la couleur de fond pour indiquer la sélection."""
        if self.selected:
            self.canvas.before.clear()
            with self.canvas.before:
                from kivy.graphics import Color, Rectangle
                Color(0, 1, 0, 0.3)  # Vert transparent
                Rectangle(pos=self.pos, size=self.size)
        else:
            self.canvas.before.clear()

# ----------- ÉCRAN DE RÉSULTAT ----------- #
class ResultScreen(Screen):
    result_text = StringProperty()

    def on_pre_enter(self):
        # Récupère les données depuis l’écran précédent
        extension = self.manager.get_screen("cartes").selected_extension
        cartes = self.manager.get_screen("cartes").selected_cartes
        self.result_text = self.comparer_boosters(extension, cartes)

    def comparer_boosters(self, extension_choisie, input_utilisateur):
        """Compare les cartes cochées avec celles présentes dans chaque booster."""
        resultats = {booster: 0 for booster in boosters[extension_choisie].keys()}
        boosters_extension = boosters[extension_choisie]

        # Comptage des cartes trouvées dans chaque booster
        for booster, cartes in boosters_extension.items():
            for carte in cartes:
                if carte["numero"] in input_utilisateur:
                    resultats[booster] += 1

        # Création du texte affiché
        resultat_final = ""
        for booster, nombre in resultats.items():
            resultat_final += f"{booster} contient {nombre} de vos cartes manquantes.\n"

        # Proposition d'un booster optimal à ouvrir
        cartes_max = max(resultats.values())
        boosters_max = [booster for booster, nombre in resultats.items() if nombre == cartes_max]

        if len(boosters_max) == 1:
            resultat_final += f"\n💡 Ouvrez en priorité : {boosters_max[0]} ({cartes_max} cartes manquantes)"
        else:
            resultat_final += f"\n💡 Ouvrez en priorité : {', '.join(boosters_max)} ({cartes_max} cartes manquantes)"
        return resultat_final

# ----------- APP PRINCIPALE ----------- #
class PokemonApp(App):
    def build(self):
        # Création du gestionnaire d’écrans
        sm = ScreenManager()
        sm.add_widget(ExtensionScreen(name="extensions"))
        sm.add_widget(CartesSelectionScreen(name="cartes"))
        sm.add_widget(ResultScreen(name="resultat"))
        return sm

# Point d’entrée de l’application
if __name__ == "__main__":
    PokemonApp().run()