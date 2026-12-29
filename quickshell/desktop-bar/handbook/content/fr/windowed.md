# Mode fenêtré

![Mode fenêtré](assets/windowed.png)

**Paramètres > Bureau > Fenêtres > Disposition des fenêtres > Mode fenêtré**

Sélectionnez les numéros des espaces à garder en mosaïque. Choisir Mosaïque ou Défilement désactive le mode fenêtré partout. Si seuls certains espaces l’utilisent, leurs numéros apparaissent sous le sélecteur. Dans Walker, ouvrez Options du mode fenêtré pour retrouver les mêmes réglages.

SUPER + Ctrl + Shift + W bascule l’espace numéroté actuel. Focus est temporairement prioritaire.

Faites glisser la barre de titre pour déplacer la fenêtre. Avec SUPER, faites glisser le bouton gauche pour déplacer ou le droit pour redimensionner, même sans barre. Choisissez Mac à gauche ou Windows à droite. Depuis ce bord, les boutons ferment, réduisent et agrandissent. Double-cliquez pour agrandir ou restaurer. Une fenêtre agrandie occupe l’écran, et un clic sur une autre fenêtre la fait toujours passer devant. Les applications ayant leur propre cadre, comme Chrome, n’ont pas de barre supplémentaire et affichent les mêmes boutons du même côté dans leur cadre. En Mosaïque et Défilement, elles n’affichent aucun bouton.

SUPER + Ctrl + M réduit la fenêtre. Cliquez sur son icône du dock ou choisissez son aperçu pour revenir à l’espace initial. Le dock reste actif tant qu’un espace utilise le mode fenêtré. Il se masque indépendamment de la barre.

Si le greffon ne correspond pas à la version active de Hyprland, les barres reviendront à la prochaine mise à jour d’Eitr. Les préférences restent dans `$XDG_CONFIG_HOME/eitr/windowed.json`. Ces commandes activent l’espace 2, vérifient son état, activent tout le bureau ou rétablissent la mosaïque.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
