# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Florent Â« fls Â» Sautour et SÃ©bastien Â« sebthar Â» Tharaud
#
#   ____ _____ ____
#  / ___|_   _|  _ \
# | |     | | | | | |
# | |___  | | | |_| |
#  \____| |_| |____/    Cyber Tower Defense
#
# Des paquets malveillants arrivent d'Internet et veulent atteindre ton serveur.
# Pose des dÃ©fenses le long du cÃ¢ble pour les bloquer.
#
# C'est TOI qui Ã©cris les rÃ¨gles du jeu : tout se passe dans ce fichier.
# Pour jouer : lance ce fichier (F5 dans Thonny).
#   1 Ã  6 (ou clic sur un bouton en bas) : choisir une dÃ©fense, puis clic sur une case pour la poser
#   clic droit : annuler le choix
#   clic sur une dÃ©fense posÃ©e : l'amÃ©liorer (A ou B) ou la vendre (V)
#   Espace : lancer la premiÃ¨re vague (les suivantes s'enchaÃ®nent seules)
#   F : accÃ©lÃ©rer     R : rejouer     Ã‰chap : quitter
#   F11 : plein Ã©cran ou fenÃªtre

from engine import envoyer, pause, afficher, creer_paquet, creer_defense, creer_amelioration, lancer   # ne touche pas Ã  cette ligne


# =============================================================================
#  ZONE 1 : LES RÃ‰GLAGES (des variables)
# =============================================================================

# --- La partie ---
plein_ecran = True          # True : le jeu s'ouvre en plein Ã©cran ; False : dans une fenÃªtre
credits_depart = 200        # crÃ©dits pour acheter tes premiÃ¨res dÃ©fenses
vie_serveur = 30            # si elle tombe Ã  0, le serveur est compromis
nombre_vagues = 20          # vagues Ã  tenir pour gagner (0 = mode survie : vagues sans fin, record Ã  battre)
difficulte = "normal"       # "facile", "normal", "difficile" ou "tres difficile" (un record pour chaque niveau)
survie_renfort = 15         # mode survie : % de vie gagnÃ© par les paquets Ã  chaque vague
delai_entre_paquets = 0.8   # secondes entre deux paquets d'une vague

# --- Les paquets malveillants ---
# vie : points de vie     vitesse : pixels par seconde
# attaque : vie retirÃ©e au serveur s'il passe     recompense : crÃ©dits s'il est bloquÃ©
# couleurs possibles : "rouge" "orange" "jaune" "vert" "cyan" "bleu" "violet" "rose" "blanc" "gris"

spam_vie = 30
spam_vitesse = 130
spam_attaque = 1
spam_recompense = 4
spam_couleur = "jaune"

ver_vie = 45
ver_vitesse = 150
ver_attaque = 2
ver_recompense = 5
ver_couleur = "vert"

virus_vie = 120
virus_vitesse = 70
virus_attaque = 3
virus_recompense = 10
virus_couleur = "rouge"

rancongiciel_vie = 600
rancongiciel_vitesse = 45
rancongiciel_attaque = 10
rancongiciel_recompense = 60
rancongiciel_couleur = "violet"

# --- Les dÃ©fenses ---
# prix : en crÃ©dits     degats : par tir     portee : en pixels (une case = 64)
# cadence : tirs par seconde     ralentissement : 0.5 = le paquet touchÃ© va 2 fois moins vite
# firewall : filtre les paquets     antivirus : analyse et dÃ©truit
# honeypot : un leurre qui attire les paquets et les retient (il les ralentit)

firewall_prix = 55
firewall_degats = 10
firewall_portee = 140
firewall_cadence = 1.5
firewall_couleur = "orange"

antivirus_prix = 90
antivirus_degats = 50
antivirus_portee = 170
antivirus_cadence = 0.6
antivirus_couleur = "cyan"

honeypot_prix = 45
honeypot_degats = 2
honeypot_portee = 120
honeypot_cadence = 2
honeypot_ralentissement = 0.5
honeypot_couleur = "bleu"


# =============================================================================
#  ZONE 2 : LES Ã‰VÃ‰NEMENTS (des conditions : if, elif, else)
# =============================================================================
# Le jeu appelle ces blocs tout seul quand il se passe quelque chose.
# Tu modifies ce qu'il y a DANS chaque bloc. Garde la ligne return Ã  la fin.
# afficher("texte") : Ã©crit un message en haut de l'Ã©cran ; afficher("texte", "danger") : en rouge,
#                     afficher("texte", "info") : en bleu
# envoyer("ver")    : dans quand_paquet_touche et quand_paquet_bloque, le paquet
#                     apparaÃ®t lÃ  oÃ¹ se trouvait le paquet touchÃ© ou bloquÃ©

# Une dÃ©fense touche un paquet.
#   defense : "firewall", "antivirus", "honeypot", ou l'identifiant d'une dÃ©fense que tu as crÃ©Ã©e
#   paquet  : "spam", "ver", "virus", "rancongiciel", ou l'identifiant d'un paquet que tu as crÃ©Ã©
#   degats  : les dÃ©gÃ¢ts prÃ©vus dans les rÃ©glages
def quand_paquet_touche(defense, paquet, degats):
    if defense == "antivirus" and paquet == "virus":
        degats = degats * 2
    elif defense == "firewall" and paquet == "virus":
        degats = degats / 2
    return degats


# Un paquet est bloquÃ© (sa vie tombe Ã  0).
#   recompense : les crÃ©dits prÃ©vus dans les rÃ©glages
def quand_paquet_bloque(paquet, recompense):
    return recompense


# Une vague commence.
#   numero : le numÃ©ro de la vague
#   on renvoie les crÃ©dits donnÃ©s au dÃ©but de la vague (0 = rien)
def quand_vague_commence(numero):
    credits = 0
    return credits


# Une vague est terminÃ©e.
#   numero : le numÃ©ro de la vague     vie : la vie qui reste au serveur
#   on renvoie les crÃ©dits de bonus (0 = pas de bonus)
def quand_vague_finie(numero, vie):
    bonus = 0
    return bonus


# =============================================================================
#  ZONE 3 : LES VAGUES (des boucles : for, while)
# =============================================================================
# envoyer("spam") : envoie un paquet     pause(2) : attend 2 secondes
# afficher("Attention !") : affiche un message Ã  ce moment de la vague
#   numero : le numÃ©ro de la vague (1, 2, 3...)

def vague(numero):
    for i in range(4 + numero):
        envoyer("spam")
    if numero >= 3:
        pause(2)
        for i in range(numero - 1):
            envoyer("ver")
    if numero >= 5:
        pause(2)
        for i in range(numero - 3):
            envoyer("virus")
    if numero == nombre_vagues:
        pause(3)
        afficher("Alerte : ranÃ§ongiciel dÃ©tectÃ© !")
        envoyer("rancongiciel")


# =============================================================================
#  ZONE 4 : TES CRÃ‰ATIONS (des appels de fonction)
# =============================================================================
# CrÃ©e autant de paquets (6 au plus) et de dÃ©fenses (3 au plus) que tu veux.
#
# Un paquet malveillant : envoie-le ensuite dans vague() avec envoyer("identifiant")
#   creer_paquet("identifiant", nom="...", vie=..., vitesse=..., attaque=..., recompense=...,
#                couleur="...", forme="...")
#   formes : "enveloppe" "ver" "virus" "cadenas" "bombe"
#
# Une dÃ©fense : elle apparaÃ®t en bas de l'Ã©cran, sur la touche suivante (4, 5, 6)
#   creer_defense("identifiant", nom="...", prix=..., degats=..., portee=..., cadence=...,
#                 ralentissement=..., couleur="...", forme="...")
#   formes : "bouclier" "viseur" "pot" "sablier" "antenne" "tourelle"
#   ralentissement est facultatif (0 = ne ralentit pas)
#
# Les amÃ©liorations de ta dÃ©fense : deux voies, "A" et "B" ; le joueur en choisit une, sur 2 niveaux
#   creer_amelioration("identifiant de ta dÃ©fense", "A", nom="...", prix=..., degats=...)
#   les nombres sont des BONUS, ajoutÃ©s aux rÃ©glages de ta dÃ©fense Ã  chaque niveau :
#   degats, portee, cadence, ralentissement, cibles (nombre de paquets touchÃ©s Ã  chaque tir)
#   le niveau 2 coÃ»te deux fois le prix et ajoute encore le mÃªme bonus
#   Ã©cris-les aprÃ¨s creer_defense ; les dÃ©fenses de dÃ©part ont dÃ©jÃ  les leurs
#
# L'identifiant s'Ã©crit en minuscules, sans espace ni accent : c'est le nom que le jeu utilise
# dans envoyer() et dans les Ã©vÃ©nements. Le nom, lui, est celui affichÃ© Ã  l'Ã©cran.
#
# Exemple : enlÃ¨ve le # au dÃ©but de la ligne pour l'essayer.
# creer_paquet("cheval", nom="Cheval de Troie", vie=80, vitesse=90, attaque=4, recompense=12, couleur="rose", forme="bombe")


lancer(globals())   # ne touche pas Ã  cette ligne : elle lance le jeu

`ncreer_defense("parefeu_ng", nom="Pare-feu NG", prix=70, degats=10, portee=150, cadence=2, couleur="cyan", forme="bouclier")
creer_amelioration("parefeu_ng", "A", nom="Cadence accrue", prix=50, cadence=1)`ncreer_amelioration("parefeu_ng", "B", nom="Portee etendue", prix=45, portee=30)
