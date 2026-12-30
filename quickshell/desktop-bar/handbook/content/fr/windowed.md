# Mode fenêtré

![Mode fenêtré](assets/windowed.png)

**Paramètres > Bureau > Fenêtres > Disposition des fenêtres > Mode fenêtré**

Sélectionnez les numéros des espaces à garder en mosaïque. Choisir Mosaïque ou Défilement désactive le mode fenêtré partout. Si seuls certains espaces l’utilisent, leurs numéros apparaissent sous le sélecteur. Dans Walker, ouvrez Options du mode fenêtré pour retrouver les mêmes réglages.

SUPER + Ctrl + Shift + W bascule l’espace numéroté actuel. Focus est temporairement prioritaire.

Faites glisser un bord pour redimensionner une fenêtre flottante ou en mosaïque. Faites glisser la barre de titre pour déplacer la fenêtre. Avec SUPER, faites glisser le bouton gauche pour déplacer ou le droit pour redimensionner, même sans barre. Choisissez Mac à gauche ou Windows à droite. Depuis ce bord, les boutons ferment, réduisent et agrandissent. Double-cliquez pour agrandir ou restaurer. Une fenêtre agrandie occupe l’écran, et un clic sur une autre fenêtre la fait toujours passer devant. Les applications ayant leur propre cadre, comme Chrome, reçoivent la même barre de titre, et leurs propres boutons restent masqués dans toutes les dispositions.

Faites glisser la fenêtre vers le bord gauche, droit ou inférieur pour occuper la moitié de l’écran ou vers un coin pour en occuper le quart. Relâchez sur l’aperçu. En haut, relâchez dans une zone de la barre des dispositions. Ailleurs, la fenêtre reste libre. Déplacez-la à nouveau pour retrouver sa taille. Si une fenêtre ancrée occupe déjà cette moitié, ce côté se divise : la nouvelle fenêtre prend le quart supérieur ou inférieur, selon l’endroit où vous la relâchez, et l’autre passe dans le quart restant.

L’assistant d’ancrage propose les autres fenêtres de cet espace de travail pour chaque zone libre. Cliquez sur une fenêtre ou utilisez les flèches et Entrée. Appuyez sur Échap ou cliquez en dehors pour arrêter. Échap annule aussi l’ancrage pendant le déplacement.

SUPER + Gauche / Droite / Bas remplit la moitié correspondante. SUPER + Haut agrandit ou restaure la fenêtre. Les trois options d’ancrage par glissement, de barre supérieure et de suggestions sont activées par défaut. L’ancrage nécessite le module de barre de titre compatible.

SUPER + Ctrl + M réduit la fenêtre. Cliquez sur son icône du dock ou choisissez son aperçu pour revenir à l’espace initial. Le dock reste actif tant qu’un espace utilise le mode fenêtré. Il se masque indépendamment de la barre.

Si le greffon ne correspond pas à la version active de Hyprland, les barres reviendront à la prochaine mise à jour d’Eitr. Les préférences restent dans `$XDG_CONFIG_HOME/eitr/windowed.json`. Ces commandes activent l’espace 2, vérifient son état, activent tout le bureau ou rétablissent la mosaïque.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
