# Mode fenêtré

![Mode fenêtré](assets/windowed.png)

La mosaïque est le mode par défaut. Dans les paramètres ou Walker, ouvrez Paramètres > Bureau > Mode fenêtré. Choisissez tout le bureau ou des espaces numérotés. SUPER + Ctrl + Shift + W bascule l’espace numéroté actuel. Focus est temporairement prioritaire.

Faites glisser la barre de titre pour déplacer la fenêtre. Avec SUPER, faites glisser le bouton gauche pour déplacer ou le droit pour redimensionner, même sans barre. Choisissez Mac à gauche ou Windows à droite. Depuis ce bord, les boutons ferment, réduisent, agrandissent et placent en mosaïque. Double-cliquez pour agrandir ou restaurer. La mosaïque retire la barre et maintient cette fenêtre en mosaïque jusqu’à la sortie du mode fenêtré. Les applications ayant leur propre cadre peuvent ne pas afficher de barre supplémentaire.

SUPER + Ctrl + M réduit la fenêtre. Cliquez sur son icône du dock ou choisissez son aperçu pour revenir à l’espace initial. Le dock reste actif tant qu’un espace utilise le mode fenêtré. Il se masque indépendamment de la barre.

Si le greffon ne correspond pas à la version active de Hyprland, les barres reviendront à la prochaine mise à jour d’Eitr. Les préférences restent dans `$XDG_CONFIG_HOME/eitr/windowed.json`. Ces commandes activent l’espace 2, vérifient son état, activent tout le bureau ou rétablissent la mosaïque.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
