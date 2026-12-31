# Barre et espaces de travail

Ces commandes sont également disponibles directement dans les paramètres.

<!-- eitr-figure: bar-anatomy -->

La barre complète. Le logo Eitr ouvre le Centre de contrôle ; viennent ensuite par défaut Vue d’ensemble, les marqueurs d’espaces de travail, Utilisation IA, Matériel et Verrouillage automatique. La date et l’heure restent centrées, le multimédia avant elles et la météo après. **Afficher les icônes** affiche ou masque les icônes d’état à droite ; les notifications viennent en dernier par défaut.

Les éléments de plugins peuvent apparaître après le verrouillage automatique, avant ou après l’horloge, ou dans le groupe d’état. Choisissez leur position dans Paramètres > Plugins > le plugin > Dans la barre, ou organisez ensemble toutes les icônes intégrées et de plugins sous **Paramètres > Barre de bureau > Icônes**. Un aperçu en direct reflète aussitôt les changements : faites glisser n’importe quelle icône (ou donnez le focus à une puce, appuyez sur Espace ou Entrée pour la saisir, déplacez-la avec les flèches dans ou entre **Côté gauche**, **Avant l'horloge**, **Après l'horloge** et **Côté droit**, puis appuyez sur Entrée ou Espace pour la déposer ou sur Échap pour annuler) et cliquez sur **Rétablir par défaut** pour effacer le réglage `iconOrder` enregistré dans `bar-settings.json`. Les éléments fixes de la barre (logo Eitr, Vue d’ensemble, espaces de travail, bande multimédia, épingle centrée, indicateur de capture et horloge) restent ancrés, les panneaux s’ouvrent du côté correspondant à la zone actuelle de l’icône dans chaque disposition et sur chaque bord, et les nouvelles icônes apparaissent dans leur zone par défaut sans perdre la personnalisation existante. Sans ordre personnalisé, les limites sont de quatre après le verrouillage automatique, deux de chaque côté de l’horloge et huit dans l’état, selon l’ordre de placement ; les éléments supplémentaires restent masqués à leur position choisie. Centered et Dynamic les révèlent une fois développés ; Tabs et Islands les incluent ; Drop affiche les éléments de plugins placés dans le rail du tableau de bord. L’horloge reste centrée sur l’écran. World clock est un plugin officiel facultatif qui suit le format 12/24 heures de la barre.

Weather est un plugin officiel intégré, installé par défaut après l’horloge. Supprimez-le dans Eitr Store > Installés > Plugins pour masquer la météo partout, y compris sur l’accueil de Drop. Il reste supprimé après les mises à jour ; réinstallez-le depuis Découvrir avec la copie du paquet, sans téléchargement. La recherche de villes reste temporaire pour la session.

Utilisation IA et Matériel sont également des plugins intégrés préinstallés. Supprimer Utilisation IA masque son icône, sa page dans Drop et l’onglet Utilisation des paramètres de l’assistant IA, tout en conservant les autres fonctions de l’assistant. Matériel réunit son icône de barre (et la page Performances de Drop) ainsi que son widget de bureau (compact ou détaillé) ; sa suppression retire les deux, tandis que désactiver **Afficher dans la barre** dans les détails du plugin masque uniquement l’icône de la barre et laisse les widgets placés sur le bureau actifs. Le Store permet de les réinstaller hors ligne.

Les flèches ↗, → et ↘ comparent la consommation à un rythme régulier. Si elle est plus rapide, le panneau estime quand la limite sera atteinte. Le rythme apparaît si la durée et la réinitialisation de la période sont connues et qu’au moins 5 % du temps s’est écoulé.

Îlots présente des surfaces séparées pour le logo, la vue d’ensemble et les espaces de travail, Utilisation IA/Matériel/Verrouillage d’inactivité, l’horloge, la météo et les icônes d’état. Les indicateurs multimédias et de capture apparaissent uniquement lorsqu’ils sont actifs. L’horloge reste exactement centrée à l’écran ; la météo possède sa propre surface à côté.

Les surfaces sont toujours entièrement arrondies, quel que soit le réglage des coins, et suivent la couleur/transparence et le flou. Elles se placent à la moitié de l’espacement extérieur actuel de Hyprland du bord, avec l’espacement complet entre surfaces voisines, sur les quatre côtés. La zone réservée aux fenêtres inclut l’épaisseur et cette moitié ; le masquage automatique ne réserve rien.

Les intervalles laissent passer les clics. Les zones vides acceptent les gestes habituels de double clic et de glissement. Ouvrir un panneau fait grandir une carte depuis son îlot (vers le côté libre : la météo à droite, le multimédia et la capture à gauche, l’état vers le centre, l’horloge des deux côtés) et écarte les îlots voisins ; l’îlot reste caché sous la carte jusqu’à ce qu’elle ait rétréci.

Les icônes d’état gardent leur bouton manuel d’affichage/masquage.

**Paramètres > Bureau > Fenêtres > Disposition des fenêtres** — Mosaïque · Défilement · [Mode fenêtré](handbook:windowed)

Moniteurs propose deux options. Le nombre d’espaces et Toujours afficher utilisent des listes déroulantes ; Toujours afficher propose de 2 au nombre actuel d’espaces. Les descriptions expliquent chaque réglage, y compris la disposition choisie et les options de défilement.

## Mises à jour

L’icône des mises à jour, avant Notifications, vérifie peu après la connexion et toutes les six heures. Cliquez pour mettre à jour le système ; un clic droit relance la vérification. Une mise à jour réussie indique un système à jour jusqu’à la prochaine vérification, sans en lancer une aussitôt. Hors ligne ou en cas d’échec, l’état est indisponible, jamais faussement « à jour ». La vérification utilise une base privée et ne met aucun paquet à jour.

## Changer la disposition de la barre

- Double-cliquez à gauche sur un **espace vide de la barre** pour passer de Couleur du thème à Flou, puis à Transparente et à Site web ; les nouvelles installations démarrent avec Couleur du thème. Site web utilise les couleurs du site d’Eitr, claires ou sombres selon le thème. Transparente ne laisse que le fond d’écran derrière la barre. Flou et Transparente regardent le fond d’écran derrière la barre et, là où le texte du thème serait difficile à lire (un fond clair avec un thème sombre), passent le texte et les icônes de la barre à la couleur opposée du thème. Les panneaux gardent les couleurs du thème.
- Double-cliquez à droite sur un espace vide pour faire défiler Complète → Centrée → Onglets → Îlots → Dynamique → Goutte → Complète.
- Faites glisser un espace vide vers le haut, le bas, la gauche ou la droite pour déplacer la barre. À gauche et à droite, la barre est aussi fine qu’en haut et en bas : l’horloge affiche l’heure au-dessus des minutes avec une icône de calendrier, et la météo seulement son icône ; survolez-les pour la date et la température.
- **Horloge** dans Paramètres > Barre de bureau affiche l’heure sur 12 heures avec AM/PM (par défaut) ou sur 24 heures, sur chaque bord.
- Les mêmes réglages figurent dans **Paramètres > Barre de bureau**, dans ses onglets Disposition, Aspect, Icônes et Comportement.
- **Écrans** (Afficher sur) place la barre uniquement sur l’écran principal, par défaut, ou sur tous. Avec plusieurs barres, chacune indique l’espace de travail de son écran ; les raccourcis comme SUPER + I s’ouvrent sur l’écran utilisé et les notifications apparaissent uniquement sur le principal. Choisissez celui-ci dans le panneau Écran.

<!-- eitr-figure: bar-layouts -->

Les six dispositions dans l’ordre où le double clic droit les fait défiler. Au repos, Centrée n’affiche que l’horloge, Dynamique trois petits îlots et Goutte une seule capsule avec l’heure ; Centrée et Dynamique se déplient au survol.

Choisissez une disposition dans Paramètres > Barre de bureau. Les six fonctionnent sur chaque bord.

| Disposition | Comportement |
| :--- | :--- |
| Complète | Complète garde toute la barre au bord. Les panneaux s’y rattachent. |
| Centrée | Centrée montre seulement l’horloge avant le survol. L’épingle, ou Garder déployé dans Paramètres > Barre de bureau (aussi dans Walker), la garde ouverte ; les panneaux flottent à côté. |
| Onglets | Onglets relie trois onglets par une fine bande. La météo reste visible. |
| Îlots | Îlots donne une capsule à chaque groupe. Ouvrir un panneau agrandit son îlot et écarte les groupes voisins. |
| Dynamique | Dynamique commence par trois îlots : logo, horloge et réseau/batterie, plus un îlot multimédia entre le logo et l’horloge pendant une lecture. Survolez-en un pour le déplier ; le panneau grandit depuis ce même îlot. |
| Goutte | Goutte n’affiche que l’heure dans une capsule au centre du bord. Cliquez dessus pour faire grandir son tableau de bord ; un clic droit ouvre directement les réglages rapides. Avec le masquage automatique, rien ne reste à l’écran jusqu’à ce qu’une goutte tombe du bord et devienne la capsule. |

Dans Paramètres > Barre de bureau > Comportement et dans le menu de la barre de bureau de Walker, **Replier les icônes** est activé par défaut. En modes Complète, Centrée déployée, Onglets et Îlots, les icônes de droite sont initialement repliées. Le chevron permet de les afficher ou de les masquer. La cloche de notification et la batterie restent visibles si elles sont disponibles. Désactivez l’option pour garder toutes les icônes d’état disponibles visibles et retirer le chevron.

Survolez l’horloge de Dynamique pour afficher le long de la barre la date complète, AM/PM au format 12 heures et la météo disponible. L’heure reste centrée.

Survolez la pastille visible de Goutte pour ouvrir une carte avec l’heure, la date complète, la semaine locale, des points pour les événements et la météo disponible. La carte se referme après un court délai quand le pointeur la quitte. Cliquez sur la pastille ou la carte pour le tableau de bord, faites un clic droit pour les commandes rapides ou cliquez sur la météo pour voir les prévisions dans le tableau de bord.

Avec Goutte en haut ou en bas, les carrousels de thèmes et de fonds d’écran se déploient depuis la pastille en une bande compacte avec les filtres dans l’en-tête, une rangée d’aperçus et le nom sélectionné en dessous. Avec le masquage automatique, la pastille apparaît d’abord puis se rétracte à la fermeture. Les autres dispositions, les barres latérales et les écrans sans barre utilisent la superposition du bureau.

**Instants de la barre** est activé par défaut dans Paramètres > Barre de bureau > Comportement et Walker > Paramètres > Bureau > Barre de bureau. Toutes les dispositions affichent brièvement les aperçus de notifications et captures, les changements de volume, de micro et de luminosité (par les touches ou les curseurs des panneaux), les changements de titre, les changements de sortie audio, les connexions et déconnexions Bluetooth et les changements de clavier. Ces instants remplacent le texte de l’horloge au centre de l’écran ; Pleine et Onglets gardent leurs voisins fixes et tronquent les longs textes. Centrée repliée agrandit seulement son horloge, Îlots la capsule de l’horloge et Goutte sa capsule centrée. Les titres remplacent la bande multimédia visible, sinon l’horloge ; Dynamique conserve son îlot multimédia et son comportement. Les aperçus critiques restent jusqu’à la fermeture de leur notification et ne cèdent la place que pendant l’affichage d’un niveau que vous venez de changer ; un clic ouvre les notifications. Le survol retient l’instant actuel jusqu’au départ du pointeur. Les nouveaux attendent pendant le survol ou l’ouverture d’un panneau, sauf les niveaux, affichés à côté du panneau ouvert (dans Goutte ils attendent, car la capsule devient le panneau). Ceux en file expirent après six secondes. Focus n’affiche aucun instant. Les barres latérales n’affichent que des icônes et niveaux. Désactiver cette option rétablit les fenêtres de volume, de micro et de luminosité séparées, également utilisées avec Focus.

**Style des îlots** (Paramètres > Barre de bureau > Disposition, ou Walker > Paramètres > Bureau > Barre de bureau > Style des îlots) choisit comment Îlots, Dynamique et Goutte rejoignent le bord de l’écran : Flottant garde les pilules à un demi-espacement extérieur du bord ; Attaché les colle au bord, droites côté bord et avec des côtés droits, et leurs panneaux s’ouvrent aussi depuis le bord. **Style des côtés** choisit comment Onglets et Centrée rejoignent le bord : pentes à 45° ou côtés droits (avec des côtés droits, Onglets perd aussi la fine bande entre les onglets).

## Le tableau de bord de Goutte

Cliquez sur la capsule de l’heure de Goutte et la capsule elle-même grandit en tableau de bord. Faites glisser une page sur le côté (vers la droite pour avancer, vers la gauche pour revenir, en boucle) ou utilisez les flèches ou le défilement horizontal. Échap ou un clic à côté le ferme. Rien n’y ouvre un autre panneau : les détails s’ouvrent sur place avec une flèche de retour.

Le rail à l’intérieur de la carte permet de rejoindre directement chaque page disponible ; la capsule sélectionnée utilise la couleur d’accent. Sous les pages, le même rail affiche les éléments de plugins placés (selon l’ordre organisé des zones lorsqu’il est personnalisé, ou l’ordre de placement par défaut), sauf la météo, déjà sur la première page, avec leurs propres icônes et infobulles. Cliquez sur un élément doté d’un panneau pour l’ouvrir ici, puis utilisez Retour. Les rails se trouvent à gauche/droite pour une barre en haut ou en bas, et au-dessus/en dessous pour une barre latérale ; les espaces laissent passer les clics. Les longs rails défilent ; les capsules sortent après l’ouverture et se rétractent à la fermeture, instantanément avec Réduire les animations.

| Page | Contenu |
| :--- | :--- |
| Calendrier et météo | La météo à côté du mois. Cliquez sur la météo pour les prévisions complètes et la recherche d’une ville ; cliquez sur un jour pour ses rendez-vous et ajouter un rappel à une heure de ce jour. |
| Médias | La pochette entourée de barres qui suivent la musique, le morceau, ses paroles, les commandes et une barre de progression. Seulement pendant la lecture. Un flux en direct, comme une radio, affiche En direct à la place de la barre de progression, Arrêter au lieu de pause, sans paroles. |
| OBS | L’état de l’enregistrement et de la diffusion avec pause, arrêt et passage en direct, un repère de chapitre, le dossier des enregistrements et OBS. Tant qu’OBS est ouvert. |
| Réglages rapides | La page Général du Centre de contrôle : WiFi, Bluetooth, Son et Microphone s’ouvrent sur place, actions rapides, volume et luminosité. |
| Écran | Le panneau Écran de la barre : luminosité, vos écrans, Éclairage nocturne et le profil d’énergie. |
| Streaming | Le panneau Streaming de la barre, pour partager ce PC avec des appareils Moonlight. Affiché une fois le partage configuré. |
| Assistant | La discussion avec l’assistant du Centre de contrôle, quand un assistant est configuré. |
| Plugins | La page Plugins du Centre de contrôle : les plugins installés et leurs réglages. |
| Performances, Utilisation de l’IA et Notifications | Les panneaux Matériel et Utilisation de l’IA de la barre, affichés ici ; la liste des notifications. |

Dans chaque disposition, l’horloge montre à côté d’elle ce qui se passe, à l’emplacement du point d’enregistrement : un repère de calendrier quand un événement commence dans moins de dix minutes (cliquez pour les projets de ce jour) et un anneau pendant un minuteur, une phase de concentration ou le chronomètre (cliquez pour ouvrir Horloge sur cette page). Une nouvelle notification fait sonner deux fois la cloche de la barre ; là où la cloche est masquée (Centrée repliée, Dynamique au repos), une cloche glisse à la place à côté de l’horloge. La batterie d’un portable remplace un instant l’heure par son pourcentage en rouge aux niveaux d’avertissement faible et critique (par défaut 10 % et 5 %) ; là où les espaces de travail sont masqués, le numéro de l’espace de travail choisi s’affiche aussi.

Autour de l’heure, la capsule de Goutte montre ce qui se passe et ne fait de la place que là où il faut. Avant l’heure : un point rouge pendant un enregistrement, un repère de calendrier quand un événement commence dans moins de dix minutes, un anneau pendant un minuteur, une phase de concentration ou le chronomètre (cliquez pour Horloge), une flèche qui tourne pendant que la barre cherche des mises à jour et le repère des mises à jour tant que leur notification est affichée (cliquez pour la mise à jour du système), et une note pendant la musique (cliquez pour Médias). Après : une cloche qui sonne deux fois pour une nouvelle notification (cliquez pour la liste). Changer d’espace de travail remplace un instant l’heure par son numéro ; la batterie d’un portable fait de même en rouge aux niveaux d’avertissement faible et critique (par défaut 10 % et 5 %). Faites glisser la note vers la droite pour transformer la capsule en une ligne de paroles ; faites glisser dans un sens ou l’autre, mettez en pause ou arrêtez pour revenir.

**Paroles en ligne** (Paramètres > Barre de bureau > Comportement, ou Walker > Paramètres > Bureau > Barre de bureau > Paroles en ligne) est désactivé par défaut. Activé, le panneau Médias dans chaque disposition, Goutte et la ligne de paroles de la barre recherchent le morceau sur LRCLIB (lrclib.net) en envoyant son titre, son artiste, son album et sa durée. Les paroles envoyées par le lecteur lui-même passent toujours en premier.

## Espaces de travail

Dans Paramètres > Fenêtres > Espaces de travail (aussi Walker > Paramètres > Bureau > Fenêtres > Espaces de travail), choisissez **Moniteurs**, **Nombre d’espaces de travail** (5–10, 10 par défaut) et **Toujours afficher** (2 jusqu’au total, 5 par défaut). **Numéros partagés** donne à chaque moniteur ses propres espaces 1…N : SUPER+k change tous les moniteurs ensemble ; SUPER+Maj+k déplace la fenêtre sur son moniteur actuel, et tous les moniteurs passent avec elle à ce numéro. **Répartir entre les moniteurs** partage N également, écran principal en premier, auquel va d’abord le reste ; les autres suivent de gauche à droite puis par nom. SUPER+k active le moniteur concerné. Les touches au-delà de N sont inactives. Le minimum visible est relatif à la plage de chaque moniteur ; les marqueurs supérieurs apparaissent jusqu’à l’espace actuel ou occupé le plus élevé, puis disparaissent. Brancher, retirer ou changer l’écran principal recalcule la répartition sans perdre de fenêtres : elles rejoignent le numéro valide le plus proche sur leur moniteur. Avec un moniteur, les deux modes sont identiques.

Un clic droit sur un marqueur propose Points, Glyphe, Nombres ou Runes, avec exemples en direct. Runes est le choix par défaut et représente 1 à 10 par les dix premières runes du Futhark ancien (ᚠ ᚢ ᚦ ᚨ ᚱ ᚲ ᚷ ᚹ ᚺ ᚾ).

Le marqueur actif affiche le symbole dans la couleur d’accent, sans fond rempli. Les quatre choix tiennent dans le menu sur chaque bord de la barre, sans défilement.

**SUPER + 1–9/0** change d’espace ; **SUPER + Shift + 1–9/0** déplace une fenêtre. **SUPER + Tab** ouvre la Vue d’ensemble. Cliquez sur un aperçu ou utilisez flèches et Enter ; 1–9/0 change directement. Seuls les espaces numérotés occupés apparaissent et leurs aperçus restent en mémoire. Escape ou un clic à l’extérieur ferme la Vue d’ensemble.

**SUPER + S** bascule l’espace spécial, distinct de la Vue d’ensemble. **SUPER + Shift + Space** active ou désactive le masquage automatique de la barre ; si la barre a été masquée depuis le Centre de contrôle, il la réaffiche d’abord. Les notifications continuent de fonctionner.

Les gestes de souris pour fond d’écran et thème sur le bureau vide figurent dans **Apprendre > Gestes de la souris**. En cas de doute, utilisez les raccourcis des carrousels.

Le contrôle Audio/Micro ouvre un panneau avec des sections distinctes pour la sortie audio et le microphone. Streaming se trouve juste avant OBS. Un interrupteur dans son en-tête lance le partage, les détails suivent, et les actions de configuration ou de diagnostic sont dans le menu « … ».

Le fond des boutons d’icône apparaît au survol ; les panneaux s’actualisent d’eux-mêmes à l’ouverture, une icône d’actualisation tourne seulement pendant le chargement et les infobulles apparaissent près du pointeur. Les interrupteurs et les boutons d’action intégrés utilisent des dimensions compactes communes.

**Visualiseur de musique** ouvre cava avec les couleurs du thème. Faites un clic droit sur l’égaliseur ou sur la note de musique de Drop, puis choisissez **Visualiseur de musique**. Appuyez sur **q** ou **Échap** pour le fermer. Si cava est absent, Eitr l’installe d’abord.

**Masquage automatique**, dans Paramètres > Barre de bureau, rétracte la barre après un bref délai lorsque vous éloignez le pointeur. Placez-le au bord de l’écran pour la faire apparaître. Cela fonctionne sur les quatre bords avec les dispositions Complète, Centrée, Onglets, Îlots, Dynamique et Goutte ; avec Goutte, une goutte de la couleur de la barre tombe du bord et devient la capsule de l’heure. Une nouvelle notification fait apparaître la barre jusqu’à la fermeture de sa fenêtre. Les panneaux et menus ouverts, ainsi que le déplacement de la barre, la gardent visible ; elle se masque à nouveau ensuite.

Tant que l’option est active, la barre ne réserve aucun espace aux fenêtres : elle glisse par-dessus au lieu de les déplacer. Ce réglage est enregistré indépendamment de l’épingle de la disposition centrée et reste désactivé à l’installation.

**Réduire les animations**, dans Paramètres > Barre de bureau, rend instantanés l’ouverture et la fermeture des panneaux, les entrées de la Vue d’ensemble, les transitions des notifications et les animations décoratives de la barre. Cette option est désactivée par défaut et enregistrée dans `bar-settings.json`. Les délais d’actualisation des données, d’expiration des notifications et de masquage automatique restent inchangés.

Un clic droit sur l’égaliseur affiche un aperçu des styles **Barres** (dix barres, par défaut), **Ligne** (une onde fluide), **Miroir** (des barres symétriques autour de l’axe horizontal) et **Points** (sept points qui suivent la musique). Choisissez Étroit, Moyen (par défaut) ou Large pour afficher moins ou plus de barres à la même hauteur. Ces options figurent aussi dans Paramètres > Barre de bureau > Aspect et sont enregistrées dans `bar-settings.json`. Drop conserve sa note de musique. La taille de l’égaliseur reste fixe pendant la lecture et il pivote sur les bords latéraux. Survolez-le pour voir le titre, cliquez pour les détails ou faites-le glisser à gauche pour les paroles. Faites glisser la ligne dans un sens ou dans l’autre pour revenir. Réduire les animations fige les aperçus et conserve les niveaux audio en direct. Quand la lecture est en pause, il ne dessine rien mais garde sa place, pour que les commandes voisines ne bougent pas.

Le mode Centré rejoint le bord de l’écran avec des extrémités droites et les mêmes pentes à 45° légèrement arrondies que les onglets des deux côtés. Les pentes tournent avec la barre sur les quatre bords et ignorent le choix des coins ; les panneaux détachés respectent toujours ce choix.

## Dock d’applications

Touchez le bord opposé à la barre pour révéler le dock. Il se déplie depuis ce bord, ses côtés droits rejoignant le bord, au-dessus des fenêtres sans les redimensionner et se masque 350 ms après le départ du pointeur, avec une animation de 320 ms (instantanée avec Réduire les animations). Il apparaît sur l’écran principal, ou sur tous si la barre utilise tous les écrans. Il ne se révèle jamais au-dessus d’une fenêtre en plein écran.

Les applications ouvertes sont regroupées par classe, dans l’ordre des fenêtres de Hyprland. Les icônes occupent 36 px avec un espacement de 6 px et utilisent l’icône du bureau ou un symbole de secours ; les terminaux de tâches et de menus d’Eitr partagent une seule icône au logo d’Eitr.

Les points dessous comptent ses fenêtres, jusqu’à trois, et s’estompent quand aucune n’est sur l’espace actuel de cet écran. Survolez une application épinglée fermée pour lire son nom ; survolez une application ayant des fenêtres ouvertes pour afficher à côté de l’icône une carte avec un aperçu en direct par fenêtre et son titre dessous. Cliquez sur un aperçu pour activer cette fenêtre, ou cliquez avec le bouton central pour la fermer. Les aperçus ne capturent que lorsque la carte est ouverte ; les icônes proches du pointeur grandissent, la plus proche davantage, et le dock s’allonge pour les garder à l’intérieur, sauf si **Réduire les animations** est activé.

Cliquez sur une icône du dock pour activer la fenêtre utilisée le plus récemment, en changeant d’espace si nécessaire ; un nouveau clic passe à sa fenêtre suivante. Le clic central ferme la fenêtre la plus récente. Les longues listes défilent dans l’axe du dock. Le dock et sa carte d’aperçus respectent Flou/Couleur du thème, le choix des coins et **Réduire les animations**, et la carte reste dans les limites de l’écran.

**Dock** dans **Paramètres > Barre de bureau** l’active ou le désactive. **Aperçus du dock** dans le même onglet active ou désactive les aperçus en direct (activés par défaut ; désactivés, la carte n’affiche que les titres). Les réglages `dock` et `dockPreviews` dans `bar-settings.json` valent `"yes"` par défaut. Il n’y a pas de raccourci pour le dock.

[Mode fenêtré](handbook:windowed) — SUPER + Ctrl + M réduit la fenêtre. Cliquez sur son icône du dock ou choisissez son aperçu pour revenir à l’espace initial. Le dock reste actif tant qu’un espace utilise le mode fenêtré. Il se masque indépendamment de la barre.

Les applications épinglées restent entièrement opaques et sans points lorsqu’elles sont fermées ; cliquez pour les lancer dans leur propre scope d’application. Un clic droit propose Garder dans le Dock / Retirer du Dock, Nouvelle fenêtre (si une entrée de bureau existe) et Fermer ou Fermer toutes les fenêtres. Échap ou un clic à l’extérieur ferme le menu. Les applications sans entrée de bureau ne peuvent pas être épinglées.

Faites glisser les icônes le long du dock pour réordonner les applications épinglées. Glissez une application ouverte dans la section épinglée pour l’y garder, ou sortez une application de cette section pour la détacher. Les autres icônes libèrent la place avec une courte animation (instantanée avec Réduire les animations) ; les applications non épinglées conservent l’ordre des fenêtres de Hyprland. Un fin séparateur apparaît seulement si les deux sections contiennent des applications. Les menus et les déplacements maintiennent le dock visible.

Les IDs des entrées de bureau sont enregistrés dans l’ordre, par écriture atomique, dans le fichier local `quickshell/desktop-bar/dock-pins.json` sous `$XDG_CONFIG_HOME` (normalement `~/.config`). Les nouvelles installations n’ont aucune application épinglée. Les fenêtres sont associées par les IDs de bureau, StartupWMClass et les classes des applications.

L’intensité du flou est partagée avec les terminaux. Choisissez Doux, Moyenne (par défaut) ou Forte dans Barre du bureau de Walker ou dans les Paramètres (SUPER + ,). Consultez [Terminal et éditeurs](handbook:terminal) pour la limite globale et les réglages personnels.

Paramètres > Barre du bureau inclut les repères des espaces (points, glyphe, nombres et runes). Fenêtres conserve les effets et les espacements.
