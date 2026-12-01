# Sécurité et verrouillage

**SUPER + M** verrouille immédiatement l’écran. L’icône de verrouillage automatique à gauche de la barre (après Utilisation IA) et l’interrupteur du Centre de contrôle activent ou désactivent ensemble les étapes automatiques en cas d’inactivité. Le Centre de contrôle propose aussi un bouton pour verrouiller l’écran.

Dans **Paramètres > Bureau > Écran de verrouillage**, le bouton de modification à côté du verrouillage automatique ouvre **Délais d’inactivité**, où vous pouvez régler le délai de chaque étape ou la désactiver individuellement. Les délais commencent à la dernière activité. Chaque étape activée doit avoir un délai plus long que l’étape activée précédente. Les modifications sont enregistrées automatiquement tant que les étapes restent dans l’ordre. Si le verrouillage automatique est désactivé, les délais enregistrés prendront effet à sa réactivation.

Par défaut, la luminosité des écrans compatibles baisse après 14 minutes, la session se verrouille après 15 minutes, l’écran s’éteint après 30 minutes et l’ordinateur se met en veille après une heure. La luminosité descend à environ 30 % du niveau précédent. La reprise de l’activité ou la désactivation du verrouillage automatique rétablit le niveau précédent. Les écrans externes sans contrôle de luminosité DDC sont ignorés. Lorsque le verrouillage automatique est actif, la session se verrouille avant la mise en veille même si l’étape de verrouillage temporisé est désactivée.

## Mot de passe et authentification alternative

**Paramètres > Utilisateurs > Changer le mot de passe** change le mot de passe de votre compte et garde le trousseau de connexion ouvert avec lui. L’empreinte digitale et Clé de sécurité FIDO2 ont leurs propres procédures d’inscription et d’activation. Une clé de sécurité FIDO2 est un dispositif physique, pas le lecteur d’empreintes d’un portable. Inscrivez d’abord le dispositif, puis activez l’authentification. L’utilitaire sauvegarde les paramètres PAM ; gardez un mot de passe valide et un moyen d’accéder à un TTY.

Revenir à l’authentification par mot de passe rétablit l’accès uniquement par mot de passe. Ces changements concernent les services PAM de verrouillage, de connexion et de sudo pris en charge. Ils nécessitent du matériel compatible et les utilitaires installés. L’authentification par empreinte peut retarder brièvement la demande de mot de passe. Lire cette page ne modifie pas PAM.

## Demandes du mot de passe administrateur

Quand une application ou Eitr lui-même a besoin des droits administrateur (installer des logiciels, modifier des réglages système), une demande de mot de passe aux couleurs de la barre couvre l’écran que vous utilisez. Elle indique qui demande, quel compte s’authentifie (avec un choix lorsque plusieurs le peuvent) et Détails de la demande avec l’action polkit. Entrée authentifie, Échap ou Annuler refuse ; un clic à côté de la demande ne fait rien. Un mot de passe incorrect affiche une erreur et permet de réessayer. Plusieurs demandes attendent leur tour, une seule à la fois. Le mot de passe va directement au système et n’est jamais enregistré ni journalisé.

Si la barre ne peut pas fournir cette demande peu après la connexion, la boîte de dialogue de mot de passe de KDE prend le relais pour la session, afin que les demandes administrateur continuent de fonctionner.

## Pare-feu

Les nouvelles installations démarrent avec le pare-feu activé. Il refuse les connexions entrantes, sauf les réponses aux connexions lancées par votre ordinateur, la découverte des noms locaux et les connexions des applications de partage installées par Eitr : KDE Connect (ports 1714-1764) et LocalSend (53317). Les machines virtuelles et les conteneurs de votre ordinateur peuvent toujours y accéder ; le trafic sortant n’est jamais filtré. Si SSH est activé, il reste également accessible.

**Paramètres > Sécurité > Protection > Pare-feu** indique son état et permet de le modifier après confirmation. Sur les ordinateurs configurés avant son introduction, le pare-feu est initialement désactivé. Pour autoriser une autre application à recevoir des connexions, ajoutez un fichier dans `/etc/eitr/firewall.d/`, par exemple `game.nft` contenant :

```
add rule inet eitr_firewall input udp dport 27015 accept
```

Désactivez puis réactivez le pare-feu.

## Chiffrement des disques et TPM

Le chiffrement du disque est un choix proposé à l’installation. Déverrouillage du disque TPM peut ajouter un emplacement de clé TPM2 à une racine LUKS2 existante compatible ; l’installateur ne l’inscrit pas automatiquement. Gardez la phrase secrète et une clé de récupération hors ligne, jamais dans des captures d’écran ou des fichiers du dépôt. Des changements de firmware ou de Secure Boot peuvent imposer la phrase secrète au prochain démarrage.

Lisez [Récupération et instantanés](handbook:recovery) avant de modifier l’authentification ou la configuration du TPM. [Secure Boot](handbook:secure-boot) est une procédure manuelle avancée : EITR n’inscrit pas de clés dans le firmware et ne signe pas les fichiers de démarrage pour vous. Une erreur peut empêcher le démarrage et même l’accès aux réglages du firmware sur certains appareils.

## Comptes utilisateur

**Paramètres > Utilisateurs > Créer un utilisateur…** crée une connexion distincte. Saisissez le nom d’utilisateur, le nom complet facultatif, le type de compte et le mot de passe, puis vérifiez et appuyez sur Entrée pour créer le compte. Échap annule avant toute application. Les comptes standard ne peuvent pas utiliser sudo ; les administrateurs rejoignent wheel et reçoivent une règle sudo protégée par mot de passe.

Le nouveau dossier personnel ne contient aucun fichier de votre compte. À la première connexion Hyprland via UWSM, Eitr exécute la configuration du bureau par utilisateur de l’installateur et adopte la structure du paquet sous l’identité du nouvel utilisateur. La configuration du shell peut nécessiter internet. Un échec conserve le marqueur pour la connexion suivante ; après réussite, elle ne se répète pas. Un échec de création laisse le compte incomplet verrouillé et expiré pour examen manuel.

Les administrateurs voient les onglets **Utilisateurs** et **Gérer** dans Paramètres > Utilisateurs ; les comptes standard ne voient que la liste des utilisateurs. Un Administrateur appartient à wheel et possède une règle sudo Eitr ; un compte Standard ne possède ni l’un ni l’autre. Gérer permet de créer des comptes, de changer leur type, de définir le mot de passe d’un autre compte et de supprimer des comptes. Chaque action ouvre une fenêtre de confirmation, puis un terminal de tâche : Entrée continue et Échap annule. La réinitialisation demande deux fois le nouveau mot de passe dans le terminal ; le trousseau de connexion de l’autre compte ne peut pas être mis à jour et conserve son ancien mot de passe. Pour votre propre compte, utilisez Changer le mot de passe dans Utilisateurs. La suppression conserve le dossier personnel par défaut ; choisissez Supprimer le dossier personnel pour effacer ses fichiers. Vous ne pouvez pas supprimer votre propre compte, un compte avec une session active ou le dernier administrateur ; ce dernier ne peut pas non plus devenir standard. Seuls les comptes humains (UID 1000–65533) peuvent être gérés. La liste est actualisée au retour du terminal.

Les comptes dont le groupe principal est wheel ne peuvent pas devenir standard ici ; modifiez d’abord leur groupe principal par administration manuelle.

## Photos de profil

Paramètres > Utilisateurs liste chaque compte de ce PC. Cliquez-y sur votre photo pour la changer, ou utilisez l’icône de corbeille dessous pour la retirer. Voir [Paramètres](handbook:system) pour choisir une image et ajuster son cadrage. Le Centre de contrôle affiche seulement la photo.
