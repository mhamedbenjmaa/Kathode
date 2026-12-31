# À faire

## Remarques à traiter à la fin
- [ ] **Style d'applis Kathode** (version 2) : Kvantum, un thème SVG par palette généré par build.py. En option : demande le paquet kvantum. (Union essayé : trop jeune, pas de coins coupés.)
- [ ] **Konsole comme le widget** (en dernier) : même fond teinté et opaque, notre invite zsh (couleurs de la palette au lieu des gris 244-255), onglets par feuille de style (`TabBarUserStyleSheetFile`), script optionnel avec retour arrière.
- [ ] Terminal sur la famille Ubuntu : compiler qmltermwidget en Qt 6 (dépôt de neon en panne le 30/12/2026).

## Fait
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
- [ ] Icônes de batterie sur un vrai portable (pas de batterie dans la VM)
- [ ] SDDM en vrai : connexion, mot de passe refusé, choix de session, boutons d'alimentation, plusieurs écrans
- [ ] Pages de réglages des widgets
- [x] CachyOS (Plasma 6.8.4) : installation, widgets, palettes, désinstallation
- [ ] CachyOS : vraie connexion et sons du clavier à l'oreille
- [x] KDE neon (Plasma 6.8.1) : tout sauf le terminal

## Publication
- [ ] Vérifier le nom Kathode sur le KDE Store (GitHub, AUR et paquets : fait)
- [ ] Captures d'écran et aperçus des 4 thèmes
- [ ] Dépôt git et mise en ligne
