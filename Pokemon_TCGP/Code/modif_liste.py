# Exemple de texte brut (chaque ligne correspond à un Pokémon)
texte = """
Chlorobule 001/069
Fragilady 002/069
Brindibou 003/069
Efflèche 004/069
Archéduc 005/069
Mouscoto EX 006/069
Cancrelove 007/069
Katagami 008/069
Pierroteknik 009/069
Démanta 010/069
Carvanha 011/069
Sharpedo 012/069
Lixy 013/069
Luxio 014/069
Luxray 015/069
Zébibron 016/069
Zéblitz 017/069
Emolga 018/069
Tokorico EX 019/069
Câblifère 020/069
Zeraora 021/069
Mélofée 022/069
Mélodelfe 023/069
Brocélôme 024/069
Desséliande 025/069
Spododo 026/069
Lampignon 027/069
Méditikka 028/069
Charmina 029/069
Balbuto 030/069
Kaorine 031/069
Rocabot 032/069
Lougaroc EX 033/069
Quartermac 034/069
Bacabouh 035/069
Trépassable 036/069
Miaouss d’Alola 037/069
Persian d’Alola 038/069
Mascaïman 039/069
Escroco 040/069
Crocorible 041/069
Zéroïd 042/069
Engloutyran EX 043/069
Vémini 044/069
Mandrillon 045/069
Taupiqueur d’Alola 046/069
Triopikeur d’Alola EX 047/069
Galekid 048/069
Galegon 049/069
Galeking 050/069
Grindur 051/069
Noacier 052/069
Ama-Ama 053/069
Ponchiot 054/069	
Ponchien 055/069
Mastouffe 056/069
Nounourson 057/069
Chelours 058/069
Gouroutan 059/069
Type:0 060/069
Silvallié 061/069
Bamboiselle 062/069
Barrière Chimère 063/069
Repousse 064/069
Câble Electrique 065/069
Chimère 066/069
Gladio 067/069
Beladonis 068/069
Esa-Mina 069/069
Brindibou 070/069
Cancrelove 071/069
Pierroteknik 072/069
Miaouss d’Alola 073/069
Silvallié 074/069
Bamboiselle 075/069
Mouscoto EX 076/069
Tokotoro EX 077/069
Lougaroc EX 078/069
Engloutyran EX 079/069
Triopikeur d’Alola EX 080/069
Gladio 081/069
Beladonis 082/069
Elsa-Mina 083/069
Tokorico EX 084/069
Lougaroc EX 085/069
Engloutyran EX 086/069
Triopikeur d’Alola EX 087/069
Mouscoto EX 088/069
Caninos 089/069
Arcanin 090/069
Grenousse 091/069
Croâporal 092/069
Amphinobi 093/069
Lippoutou 094/069 	
Roucool 095/069	
Roucoups 096/069
Roucarnage 097/069
Ptéra 098/069
Celebi EX 099/069
Arcanin EX 100/069
Ptéra EX 101/069
Roucarnage EX 102/069
Zéroïd 103/069
"""
#A Modifier
nombre_extension = "/069"   ###################################################################################

# Fonction qui transforme le texte brut en une liste de dictionnaires avec le format souhaité
def transformer_texte(texte):
    result = []
    # Séparation du texte en lignes
    lignes = texte.strip().split("\n")
    
    for ligne in lignes:
        # Séparer la ligne par un espace
        parts = ligne.rsplit(" ", 1)  # rsplit avec un maximum de 1 division, pour capturer le numéro
        
        nom = parts[0]  # Tout sauf le dernier élément est le nom
        numero = parts[1]  # Le dernier élément est le numéro
        
        # Extraction du numéro sans "/155"
        numero_formate = numero.split("/")[0].zfill(3)
        
        # Création du dictionnaire avec le format souhaité
        pokemon = {
            "nom": nom,
            "numero": numero_formate + nombre_extension,  # Le nombre total de cartes est supposé être 072
            "image": f"Image/Crise_Interdimensionnelle/Crise_Interdimensionnelle{numero_formate}.jpg"
        }
        result.append(pokemon)
    
    return result

# Transformation du texte en liste de dictionnaires
pokemon_format = transformer_texte(texte)

# Affichage du résultat avec une virgule après chaque dictionnaire sauf le dernier
for i, pokemon in enumerate(pokemon_format):
    # Si ce n'est pas le dernier élément, ajoute une virgule à la fin
    if i < len(pokemon_format) - 1:
        print(pokemon, end=",\n")
    else:
        print(pokemon)