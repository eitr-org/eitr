# Thèmes, fonds d’écran et style

Ces commandes sont également disponibles directement dans les paramètres.

Les paramètres (**SUPER + ,**) incluent les réglages d’apparence ; **Plus de thèmes** ouvre le catalogue séparé des Eitr Store (**SUPER + Alt + S**).

Avec Goutte en haut ou en bas, les carrousels de thèmes et de fonds d’écran se déploient depuis la pastille en une bande compacte avec les filtres dans l’en-tête, une rangée d’aperçus et le nom sélectionné en dessous. Avec le masquage automatique, la pastille apparaît d’abord puis se rétracte à la fermeture. Les autres dispositions, les barres latérales et les écrans sans barre utilisent la superposition du bureau.

## Disposition des fenêtres

Choisis **Mosaïque** (par défaut, dwindle de Hyprland) ou **Défilement** dans **Paramètres > Fenêtres > Disposition des fenêtres** ou **Walker > Paramètres > Bureau > Fenêtres > Disposition des fenêtres**. Défilement place les fenêtres en colonnes sur un ruban mobile. Le choix est enregistré localement et persiste après les changements de thème, rechargements et redémarrages ; il recharge la configuration du compositeur sans redémarrer la session.

Défilement affiche Direction (Droite, Gauche, Bas, Haut), Largeur de colonne par défaut (Un tiers, Moitié, Deux tiers, Pleine) et Ajustement du focus. Centrer centre la colonne active ; Ajuster la rend visible avec un déplacement minimal. Suivre le focus autorise le ruban à suivre les changements de focus, y compris les clics. Plein écran avec une seule colonne permet à une colonne unique de remplir l’écran sans activer le plein écran de l’application. Valeurs par défaut : Droite, Moitié, Ajuster et les deux interrupteurs activés. Les options restent enregistrées en revenant à Mosaïque. Le menu Disposition des fenêtres de Walker propose chacune en sous-menu.

Uniquement en Défilement : **SUPER + ALT + flèches** change le focus ; **SUPER + ALT + SHIFT + Gauche/Droite** échange les colonnes ; **SUPER + ALT + Equal/Minus** alterne entre un tiers, la moitié, deux tiers et la pleine largeur. Le cycle redimensionne la colonne active ; la largeur par défaut s’applique aux nouvelles colonnes. Voir la [référence clavier](handbook:shortcuts).


## Eitr Store

Eitr et Eitr Light sont intégrés. Changez de thème avant de supprimer le thème actuel de la boutique.

Vous pouvez parcourir Découvrir et Installés pendant la recherche de mises à jour.

Ouvrez Eitr Store depuis le lanceur, SUPER + Alt + S, le menu Bureau de Walker ou Plus de thèmes dans Paramètres. Cette fenêtre indépendante, déplaçable et redimensionnable utilise la palette des Paramètres et l’en-tête EITR / STORE. Fermer ou Échap abandonne les sélections et examens temporaires.

Choisissez Découvrir ou Installé dans la barre latérale, puis Thèmes, Plugins, Écrans de verrouillage ou Fonds d’écran dans les onglets. Ctrl+1–4 change de catégorie. La dernière section et catégorie sont mémorisées sur ce PC. Dans la barre latérale, Mises à jour indique l’état de la vérification. Eitr Store vérifie toutes les catégories prises en charge avant d’afficher le résultat et signale les erreurs. Ouvrez une ligne avec son chevron pour voir les changements et les nouvelles autorisations. Utilisez Mettre à jour la sélection pour appliquer les mises à jour cochées. Chaque mise à jour de plugin nécessite son propre examen. Le filtre regroupe Trier (Nom A–Z (par défaut) / Nom Z–A / Date de création), Source (Tous / Officiel / Communauté) et les options propres à la catégorie : Apparence pour les thèmes et Ajoute pour les plugins. Tous les éléments sélectionnés sont requis : élément de barre, widget, tuile du Centre de contrôle, panneau, lignes Walker, service en arrière-plan ou installation de paquets. Les métadonnées inconnues ne correspondent pas. Un point indique les filtres actifs. Échap ou Effacer vide la recherche. Haut/Bas choisit une section ; Droite ou Tab entre dans la grille ; Gauche dans la première colonne revient. Ctrl+F active la recherche. Trier, Source et Apparence sont des menus déroulants. Ajoute est une liste de cases à cocher. Le tri par date de création place les éléments les plus récents en premier, puis les éléments sans date par ordre alphabétique.

Découvrir et Installé chargent d’abord la catégorie sélectionnée. Commencez à saisir du texte pour rechercher dans toutes les catégories. Si l’aperçu d’une carte ne s’est pas chargé, revenez sur la carte pour réessayer.

Cliquez sur une carte de la boutique, dans Découvrir ou Installés, pour ouvrir détails, images, sources et note ; les articles installés s’appliquent depuis ce volet avec Appliquer. Vos propres images et les fonds des thèmes s’utilisent d’un clic. Sélectionnez les thèmes ou packs d’images puis examinez et confirmez avant toute installation. La suppression demande confirmation ; le thème et le verrouillage actuels sont protégés.

Les plugins ont tous les droits de votre compte. Chaque installation et mise à jour présente source, commit fixé, auteur, fichiers, commandes, paquets et avertissements. Examinez le code et éventuellement l’avis de l’IA. Les commits communautaires sont fixés dans l’index. L’examen expire après 15 minutes ou à la fermeture. Installé > Ajouter accepte les adresses Git HTTPS ou SSH des thèmes et plugins. Les cartes installées ouvrent réglages, activation, mises à jour et suppression ; les paquets inutilisés du plugin peuvent être retirés.

Les verrouillages restent des paquets officiels signés. Installation et suppression exigent le mot de passe administrateur. Eitr est intégré ; les modèles utilisés par la session ou la connexion sont protégés. Vos propres verrouillages restent sur disque et reviennent après réinstallation du modèle.

Fonds d’écran montre les images fournies, personnelles et les cartes de packs. Cliquer sur un pack utilise sa première image ; les images individuelles sont aussi disponibles. Les packs communautaires contiennent uniquement des images JPEG, PNG ou WebP vérifiées. Elles rejoignent le sélecteur et le carrousel existants ; supprimer un pack ne retire que ses fichiers. Les économiseurs d’écran ne sont pas inclus.


Dépôt de thèmes: `eitr-org/eitr-themes`.

Choisissez un autre fond avant de supprimer un pack utilisé par une sélection enregistrée.

### Notes dans la boutique

Ouvrez les détails d’un article pour voir sa note. Pour les plugins installés, utilisez le bouton de détails de la carte. La moyenne apparaît à partir de trois votes. Pour noter un article installé ou modifier votre vote, choisissez une à cinq étoiles. Pour retirer votre vote, choisissez Supprimer la note. La moyenne publique est mise à jour périodiquement.

Le vote envoie l’article, le nombre d’étoiles et un identifiant aléatoire créé lors du premier vote. Le serveur conserve la note et un hachage avec clé de cet identifiant. L’adresse IP brute n’est pas conservée. Un hachage avec clé distinct, calculé à partir de l’IP et du jour UTC, sert à appliquer les limites quotidiennes. Ces compteurs expirent après deux jours UTC. Votre ordinateur conserve l’identifiant et vos notes localement. Pour réinitialiser l’identifiant, supprimez `$XDG_STATE_HOME/eitr/store-voter-id` (généralement `~/.local/state/eitr/store-voter-id`). Retirez au préalable les votes que vous souhaitez supprimer. Les votes précédents restent comptabilisés.

## Choisir thème et fond d’écran

Choisissez thème et fond dans Paramètres > Apparence > Thème et fond d’écran. Pour les menus Sombre/Clair de Walker, utilisez **Walker > Paramètres > Bureau > Apparence > Thème** ou **SUPER + Ctrl + Shift + N**. Un double clic droit sur le bureau vide ouvre le carrousel. Le Soleil filtre les thèmes clairs, la Lune les sombres ; recliquez le filtre actif pour tout afficher.

Le + ouvre le catalogue séparé avec le même filtre. Ctrl+Tab parcourt les filtres, taper cherche, flèches/Tab déplacent et Entrée applique. Backspace corrige la recherche, jusqu’à la vider ; Échap l’efface avant de fermer.

**SUPER + Ctrl + N** ouvre les fonds et **SUPER + Shift + N** passe au suivant. Une coche indique le choix actif dans Walker. Les changements n’affichent aucune notification de réussite. Les écrans ultrawide, au moins deux fois plus larges que hauts, utilisent la version 21:9 pour réduire le recadrage ; les autres utilisent la version 4K 16:9.

Eitr propose quatre fonds : Fjord des aurores (par défaut), Fjord au crépuscule, Rune Seal et Runestone. Utilisez les mêmes commandes de sélection ; la palette reste identique. Le quatrième fond, Runestone, est animé : les aurores se déplacent lentement derrière l’anneau de runes, se mettent à jour moins souvent derrière les fenêtres ordinaires, s’arrêtent derrière les applications plein écran et restent fixes sur le verrouillage.

Le rendu logiciel (par exemple, une VM sans accélération 3D) utilise le fond fixe sélectionné ; il en va de même si le moteur de rendu ne peut pas être détecté. Graphite a été retiré ; les sélections Graphite enregistrées passent à Eitr et à son fond par défaut.

Eitr et Eitr Light sont intégrés et restent disponibles hors ligne. Installez Afterglow, les thèmes des royaumes et les autres thèmes officiels depuis Découvrir. La mise à niveau conserve les anciens thèmes intégrés auxquels vos réglages font référence, même hors ligne.

La boutique officielle propose dix palettes sombres des royaumes: Alfheim, Asgard, Helheim, Jotunheim, Midgard, Muspelheim, Niflheim, Ragnarök, Svartalfheim et Vanaheim. Chaque thème des royaumes comprend de deux à cinq fonds originaux, dans des styles variés : encre, gouache, cel-shading et peinture, dans les deux formats. Les aperçus des thèmes fournis, officiels du Store et personnalisés affichent le fond d’écran par défaut au-dessus d’une bande de couleurs.

Eitr Light est la variante claire de Primordial Venom, avec des surfaces vert pâle, du texte vert foncé, des accents jaune-vert de venin et des touches de jade/émeraude. Ses quatre fonds fixes sont Fjord au crépuscule (par défaut), The Gates of Yggdrasil, Rune Seal et Primordial Drop, chacun avec une composition panoramique distincte. Choisissez-le dans la catégorie Claire ; Eitr reste le thème par défaut. Fond du thème utilise l’image fixe sélectionnée sur l’écran de verrouillage.

Si Hyprpaper ne peut pas afficher le fond choisi, la barre dessine la même image fixe sur chaque écran concerné, y compris les variantes ultralarges. Les choix de fond et de thème restent appliqués en mode Focus ; cet affichage de secours change sans animation de dévoilement.

## Vos propres fonds d’écran, thèmes et écrans de verrouillage

Vos images, thèmes et écrans de verrouillage restent sur cet ordinateur, dans `~/.local/share/eitr/` (`wallpapers`, `themes` et `lockscreens`). Eitr ne les envoie ni ne les partage jamais, et les mises à jour ne les modifient jamais. Ils apparaissent à côté de ceux distribués, marqués **Le vôtre**, et eux seuls peuvent être supprimés : sélectionnez-en un, appuyez sur **Suppr**, puis Entrée pour confirmer ou Échap pour le garder.

- **Walker > Paramètres > Bureau > Apparence > Fond d’écran > Ajouter mon fond d’écran** accepte un fichier image ou une adresse https. Les téléchargements s’arrêtent à 50 Mo, et Eitr n’en garde une copie qu’après avoir vérifié qu’il s’agit d’une image JPEG, PNG ou WebP. L’adresse d’une page web fonctionne si la page propose une image principale ; sinon, copiez l’adresse de l’image elle-même. L’image s’applique aussitôt et apparaît dans la liste des fonds d’écran, le carrousel et avec SUPER + Maj + N. Supprimer le fond d’écran utilisé passe d’abord au premier fond d’écran du thème. Choisissez si votre fond apparaît avec tous les thèmes ou seulement le thème actuel.
- **Walker > Paramètres > Bureau > Apparence > Thème > Créer un thème** demande une image (le fond d’écran actuel, l’un des vôtres, l’un du thème, ou un autre fichier ou une adresse https), clair ou sombre (Automatique suit la luminosité de l’image) et un nom. Après le récapitulatif, Eitr crée une palette complète à partir de l’image, en gardant le texte bien lisible sur l’arrière-plan, et applique le thème à la barre, au terminal, au lanceur, aux applications et aux icônes. Une liste de couleurs suit : choisissez Accent, Arrière-plan, Texte ou l’une des six couleurs du terminal, saisissez six chiffres hexadécimaux, et la modification s’applique aussitôt ; Échap termine. **Ctrl + E** sur l’un de vos thèmes rouvre la liste. Supprimer le thème utilisé revient d’abord au thème utilisé avant sa création.
- **Walker > Paramètres > Bureau > Écran de verrouillage > Créer un écran de verrouillage** utilise le modèle Theme Wallpaper ou Material avec votre image, une couleur d’accent facultative et un message facultatif sous l’horloge, puis affiche un aperçu. Il se choisit comme n’importe quel modèle. L’écran de connexion ne peut pas lire votre dossier personnel : il affiche le même modèle, avec votre image pour Theme Wallpaper et l’image du modèle pour Material. Supprimer l’écran de verrouillage utilisé choisit d’abord son modèle.

## Changer la disposition de la barre

**Paramètres > Barre de bureau** choisit disposition, position et apparence ; voir [Barre de bureau](handbook:desktop-bar). **Paramètres > Fenêtres > Coins** choisit Carrés, Arrondis ou Très arrondis. Espacement des fenêtres et Réduire les animations figurent sur la même page Fenêtres. Les applications tierces peuvent garder leur style interne.

<!-- eitr-figure: window-style -->

Espacement des fenêtres et Coins tels que **Paramètres > Fenêtres** les montre, avec vos choix actuels cochés. Par défaut, 6 px séparent les fenêtres et 12 px les bords de l’écran.

Dans **Paramètres > Fenêtres > Espacement des fenêtres** ou **Walker > Paramètres > Bureau > Fenêtres > Espacement des fenêtres**, choisissez Aucun, Petit, Moyen (par défaut) ou Grand. Le choix local résiste aux changements de thème et aux rechargements.

## Changer les polices

Choisissez une police installée dans Paramètres > Apparence > Polices et curseur. JetBrainsMono Nerd Font est la valeur par défaut. Le choix actualise les applications compatibles ; certaines conservent leurs propres réglages. Pour supprimer une famille, utilisez Walker > Paramètres > Bureau > Apparence > Polices et vérifiez ses paquets. La dernière famille utilisable ne peut pas être supprimée.

## Changer le pointeur

Ouvrez Paramètres > Apparence > Polices et curseur. Famille du pointeur choisit Bibata Modern, Breeze ou Vanilla DMZ. Couleur du pointeur propose Automatique, Sombre ou Clair ; Automatique suit le thème sans changer la famille. Taille du pointeur ajuste sa taille. Les choix explicites de couleur et de taille résistent aux changements de thème. La page montre le pointeur sélectionné si ses fichiers sont disponibles.

## Choisir un écran de verrouillage

**Paramètres > Écran de verrouillage** définit le verrouillage et l’écran de connexion. Les changements de thème conservent vos préférences. Le bouton en forme d’œil d’une carte affiche le modèle en plein écran sans le choisir ; Échap ferme l’aperçu.

Les modèles disponibles sont Clockwork Neo Orbital, Clockwork Tape, Eitr, Girl Coffee, Girl Pillow, Material Dark, Material Light, Nothing et Theme Wallpaper. Vos propres écrans de verrouillage suivent ; les aperçus ne verrouillent pas la session. Un modèle retiré est remplacé par Clockwork Tape. Les nouvelles installations commencent avec Eitr.

Eitr affiche le mot-symbole EITR dans la couleur d’accent de votre thème, au centre de l’anneau de runes doré de l’écran de démarrage, qui avance chaque seconde, sur un ciel étoilé avec la Voie lactée, parfois une étoile filante, et l’aurore du bureau sur un noir pur (sur un écran OLED, ces pixels restent éteints).

L’horloge affiche les heures et les minutes avec les chiffres nordiques propres à Eitr et suit le format 12 ou 24 heures. Chaque caractère saisi grave une rune dans le champ du mot de passe (toujours les mêmes runes, dans l’ordre, donc seule la longueur se voit) ; les flèches, Début et Fin déplacent le curseur bloc, et Retour arrière ou Suppr font s’effriter la rune voisine.

Une authentification réussie déverrouille immédiatement la session. L’envoi du mot de passe, un échec de connexion et le changement de compte effacent les runes instantanément, sans les effriter. Réduire les animations fige tout et supprime les effets de gravure et d’effritement. Dans un aperçu, Entrée et Échap le ferment immédiatement sans rien déverrouiller.

Les images visent 4K (3840×2160, 16:9). Coffee et Pillow gardent leur style anime paisible avec des vêtements nordiques ; Material et Clockwork utilisent des ornements runiques discrets. Nothing garde son modèle. QML et SVG restent redimensionnables.

Comparez les neuf modèles avec `bash quickshell/lockscreen/scripts/gallery.sh`. Cela ne change pas le choix actuel ; l’authentification et les actions d’alimentation sont désactivées dans la galerie. Clockwork utilise du QML procédural ; Coffee, Pillow, Material et Nothing gardent leurs dispositions sous licence avec de nouvelles images et JetBrainsMono Nerd Font installée. Aucune vidéo ni police fournie séparément n’est nécessaire.

**Fond d’écran du thème** utilise le fond actuel, avec l’horloge en haut à gauche et la saisie du mot de passe en bas à droite. L’aperçu Walker montre l’image actuelle. Les changements suivants apparaissent au prochain verrouillage ou aperçu ; Ctrl+P montre l’ensemble sans verrouiller. L’écran de connexion ne peut pas lire votre dossier personnel. Il montre une copie qu’Eitr enregistre au choix de ce modèle puis à chaque changement de fond. Si elle manque, un autre fond du thème actuel ou le fond Eitr par défaut est utilisé.

Sur les PC avec plusieurs comptes, l’écran de connexion affiche l’utilisateur sélectionné. Cliquez sur la moitié gauche ou droite du sélecteur, ou utilisez Ctrl+Left / Ctrl+Right, pour choisir un autre compte ; Entrée envoie toujours le mot de passe et Échap conserve son comportement. Avec un seul compte, la présentation ne change pas.

Avec plusieurs écrans, l’écran de connexion n’apparaît que sur le plus grand ; les autres restent noirs.

L’écran verrouillé affiche le nom réel de la session si disponible et accepte uniquement le mot de passe de ce compte. Changer d’utilisateur (Ctrl+Alt+U) ouvre la connexion SDDM en gardant la session initiale verrouillée. De retour dans la session verrouillée, cliquez une fois dans le champ du mot de passe avant de taper.

Chaque design propose Redémarrer et Éteindre sur l’écran de verrouillage comme sur l’écran de connexion ; sur l’écran de verrouillage, le premier clic arme seulement le bouton et un second clic agit. Chaque design affiche l’image du compte quand elle existe et, sur l’écran de connexion avec plusieurs comptes, son sélecteur d’utilisateur passe de l’un à l’autre (Ctrl+Left / Ctrl+Right). Le design Eitr affiche l’image et le nom en haut de sa carte de mot de passe ; pendant la vérification le champ l’indique, un mauvais mot de passe secoue le champ et compte les tentatives, et quand trop de tentatives verrouillent le compte il affiche plutôt la raison donnée par le système.

Cette action apparaît seulement avec plusieurs comptes admissibles et si SDDM autorise le changement. Les aperçus et la galerie utilisent trois comptes fictifs sans authentification.

Chaque modèle de verrouillage et de connexion inclut un bouton œil dans le champ du mot de passe pour afficher ou masquer la saisie (qui redevient masquée à l’envoi, en cas d’échec ou au changement de compte), Ctrl+Backspace pour supprimer le mot précédent et Ctrl+U pour vider le champ. Lorsqu’au moins deux dispositions de clavier sont configurées, la disposition active s’affiche à côté du champ du mot de passe ; cliquez dessus ou appuyez sur Ctrl+Alt+Space pour changer de disposition.

## Notes techniques

Le menu de démarrage Limine utilise les couleurs du thème actuel, un titre EITR et une police plus grande. Les nouvelles installations le configurent ; après un changement de thème, il suit au prochain arrêt. Si votre thème est illisible, les couleurs par défaut sont utilisées. Les entrées de démarrage restent intactes et `limine.conf` est sauvegardé avant chaque modification. Le style n’est pas appliqué avec Secure Boot actif : modifier une configuration Limine dont l’empreinte est inscrite empêcherait le démarrage.

## Aperçus et affectations des fonds

Dans Paramètres > Apparence > Thème et fond, cliquez sur une image pour afficher son image fixe sur le bureau. Appliquer l’enregistre ; Annuler l’aperçu, changer de page ou fermer rétablit le choix enregistré. La palette reste inchangée. Walker > Paramètres > Bureau > Apparence > Fond ouvre le carrousel sur l’image choisie. Les flèches prévisualisent, Entrée applique, Échap ou un clic à l’extérieur annule.

Au-dessus des fonds du carrousel, **Ce thème** et **Tous les thèmes** basculent entre les fonds du thème actuel et ceux de tous les thèmes installés (Ctrl+Tab aussi). Le nom de chaque fond s’affiche dessous (avec tous les thèmes, aussi son thème d’origine), et la saisie cherche dans les noms et les thèmes ; vos propres images viennent en dernier. En choisir un change seulement le fond ; les couleurs du thème restent.

Fond par écran dans Paramètres > Apparence > Thème et fond (ou Walker > Paramètres > Bureau > Apparence > Fond par écran) est désactivé par défaut : choisir ou prévisualiser un fond change tous les écrans. Activez-le pour ne changer que l’écran utilisé au moment du choix. Un écran sans choix propre utilise le fond global.

Les affectations et l’interrupteur restent locaux. Le désactiver rétablit immédiatement le fond global partout tout en conservant les choix par écran ; le réactiver les restaure. La connexion et la reconnexion restaurent chaque sortie séparément. Changer de thème efface tous les choix par écran, conserve l’interrupteur et utilise le fond du nouveau thème. Choisir seulement un fond conserve les choix par écran. Les fichiers indisponibles sont retirés des affectations. L’animation Runestone reprend après l’aperçu ; le rendu logiciel utilise la même image fixe.


Hyprpaper affiche les fonds enregistrés pour chaque écran dès la première image à l’ouverture de session. Les aperçus temporaires laissent le cache de démarrage intact.