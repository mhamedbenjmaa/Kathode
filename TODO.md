# À faire

## Remarques à traiter à la fin
- [ ] Terminal sur la famille Ubuntu : compiler qmltermwidget en Qt 6 (dépôt de neon en panne le 30/12/2026).

## Fait
- [x] Bouton dans la barre pour couper les sons du clavier
- [x] Pointeurs de souris, 4 palettes (`~/.icons`, seul dossier personnel lu par Plasma)
- [x] Konsole : 4 jeux de couleurs opaques et teintés comme le widget (l'invite zsh reste propre au widget)
- [x] Style d'applis Kvantum, 4 palettes, suit la palette (option `apps/install.sh`)
- [x] Boutons de fenêtre hexagonaux, halo et focus qui suivent les coins coupés
- [x] Nom : Kathode
- [x] Désinstallation des sons du clavier, du thème et de l'écran de connexion
- [x] Animation après connexion en deux actes (validé)
- [x] Icônes KDE et ~200 noms d'applis courantes, polices (validées), sons système (avis attendu)
- [x] Globe : arcs des connexions réseau, toutes les 10 s (validé)
- [x] Icônes du bureau : on n'y touche pas, c'est à l'utilisateur de ranger
- [x] Écran de connexion : thème SDDM complet ; fond et couleurs pour Plasma Login Manager (validé en vrai)
- [x] Terminal : le texte tapé partait dans KRunner (pas de focus au clic), validé
- [x] Fichiers : double-clic (validé)
- [x] Plasma 6.8 minimum
- [x] Bordures de fenêtres, splash, widget terminal à onglets

## Pas encore testé
- [x] Vraie machine : agiter la souris doit montrer un seul pointeur géant (deux vus dans la VM)
- [ ] Icônes de batterie sur un vrai portable (pas de batterie dans la VM)
- [ ] SDDM en vrai : connexion, mot de passe refusé, choix de session, boutons d'alimentation, plusieurs écrans
- [ ] Pages de réglages des widgets
- [x] CachyOS (Plasma 6.8.4) : installation, widgets, palettes, désinstallation
- [ ] CachyOS : vraie connexion et sons du clavier à l'oreille
- [x] KDE neon (Plasma 6.8.1) : tout sauf le terminal

## Publication
- [x] Nom Kathode libre sur le KDE Store (vérifié le 30/12/2026), GitHub, AUR et paquets
- [x] Captures d'écran et aperçus des 4 thèmes (nouveau look)
- [x] 21 paquets prêts : `python3 tools/store.py`, guide dans `store/README.md`
- [x] 01 à 17 en ligne (numéros dans `store/ids.json`)
- [x] Remplacer sur le Store les fichiers des icônes et du terminal par la 1.0.1
- [x] Kvantum et les 4 thèmes globaux en ligne
- [ ] Envoyer 23 (sons) et 24 (connexion), puis leurs liens dans les 4 globaux
