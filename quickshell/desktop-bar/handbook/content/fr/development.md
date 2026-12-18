# Outils de développement

Principal > Développement regroupe **IA**, **Cloud**, **Comptes Git**, **Supervision**, **LazyVim** et **VS Code**. Les sélecteurs de projets ouvrent le dossier choisi dans l’éditeur ; l’intégration des thèmes actualise les éditeurs compatibles ouverts, y compris les sessions LazyVim.

**Comptes Git** configure une identité GitHub/GitLab par défaut, des règles par dossier, des clés SSH et des connexions distinctes aux CLI des fournisseurs. Chaque changement de règle exige la confirmation d’un aperçu ; il ne réécrit jamais les dépôts distants des projets ni les comptes CLI globaux. Voir [Comptes Git](handbook:git-accounts).

## Outils facultatifs

Installer > Langages de développement et Outils JavaScript installe les outils choisis. Java, Flutter et les clients de bases de données ne sont pas nécessaires à la barre, au lanceur ou aux thèmes EITR. Installer > Bases de données propose des outils facultatifs. Installer > Applications de développement propose Bruno, Cursor, GitHub Desktop, Insomnia, JetBrains Toolbox, Meld, Postman, VS Code et Zed ; Installer > Productivité propose 1Password, Bitwarden, Discord, LibreOffice, Notesnook, Obsidian, Slack et Thunderbird. Les paquets AUR sont téléchargés et compilés sur votre ordinateur ; certaines licences interdisent leur distribution par EITR.

Langages propose aussi **mise (plusieurs environnements)** comme paquet Arch facultatif. Activez-le manuellement avec `eval "$(mise activate zsh)"` dans `~/.zshrc` ; il peut entrer en conflit avec nvm/uv pour le même environnement. Les gestionnaires existants restent inchangés.

## Applications web

Installer > Applications web > Créer une application web demande un nom et une adresse, puis ajoute un lanceur ouvrant le site dans sa propre fenêtre. L’icône est téléchargée à la création, uniquement par HTTP(S). Un manifeste incorrect ou une icône indisponible entraîne l’utilisation de l’icône de page ou d’une icône générique de navigateur.

N’incluez pas d’identifiants dans l’adresse. Lanceurs et icônes utilisent votre répertoire de données XDG, y compris un `XDG_DATA_HOME` personnalisé ; les deux menus de suppression utilisent ce même emplacement. Avec plusieurs profils de navigateur, la création d’une application web demande dans quel profil elle s’ouvre ; pour le changer, supprimez puis ajoutez à nouveau l’application.

Les applications web nécessitent Chrome, Chromium, Edge, Brave ou Vivaldi (Installer > Navigateurs) ; les services de streaming avec DRM, comme Netflix, nécessitent Chrome. Supprimez une application avec Delete dans Installer > Applications web ou dans le menu Applications.

Installer > Navigateurs propose aussi Brave (AUR). Installer > Productivité propose Basecamp et Notion comme applications web facultatives. Les recettes contiennent uniquement un nom et une URL ; l’icône du site est téléchargée sur votre machine lors de l’installation. Rien n’est préinstallé.

## Assistants IA

Ouvrez Paramètres > Assistant IA pour choisir l’assistant par défaut, gérer comptes et accès, ou permettre la collaboration après consentement. Développement > IA conserve les lanceurs de sessions.

**SUPER + A** ouvre l’assistant dans votre dossier personnel, accorde la confiance à ce dossier lorsque cela est pris en charge de manière sûre et transmet des consignes sur le Manuel via les options compatibles. Développement > IA demande un dossier, en partant de votre dossier personnel, et y ouvre l’assistant comme sa propre commande. Les limites figurent dans distro/ASSISTANT-STARTUP.md. Le chat rapide en lecture seule inclut une présentation d’Eitr et des extraits pertinents du Manuel traduit ; il signale les questions non couvertes.

[herdr](https://herdr.dev), un terminal pour faire tourner des agents de programmation IA côte à côte, est fourni avec Eitr : à la première connexion (et sur les bureaux existants à la connexion suivante), Eitr lance en arrière-plan l’installateur officiel de herdr, qui vérifie le téléchargement et place `herdr` dans `~/.local/bin`. Sans connexion, il réessaie à une connexion ultérieure. Une fois installé, il n’est jamais réinstallé : si vous le supprimez, il reste supprimé. Mettez-le à jour avec `herdr update`. Walker > Apprendre > Commandes Herdr liste ses raccourcis et commandes, et Walker > Développement > Espaces d’agents ouvre herdr ou cmux dans un terminal.

Chaque assistant cloud possède un sous-menu Comptes dans Développement > IA. Par défaut utilise la configuration et la connexion existantes sans déplacer de fichiers. Ajouter un compte… demande un nom, affiche une révision, puis ouvre la connexion propre à la CLI dans une fenêtre privée du navigateur si possible (les navigateurs inconnus utilisent leur ouverture habituelle). Enter confirme ; Esc annule.

Pour Claude Code, Codex, Gemini CLI, Grok Build, GitHub Copilot CLI et Pi, ouvrez un compte dans Walker. **Définir par défaut** couvre les dossiers sans règle. **Utiliser dans un dossier…** inclut les sous-dossiers. Le dossier le plus précis l’emporte, même s’il renvoie au compte Par défaut. **Supprimer le dossier** retire uniquement la règle. Paramètres > Assistant IA affiche les affectations. Les nouvelles sessions et les assistants en lecture seule utilisent leur dossier de travail. SUPER + A et Demander à l’IA utilisent le dossier personnel. Les sessions en cours conservent leur compte.

Après la connexion ou depuis un compte ajouté, **Copier les réglages de Par défaut** présente les instructions, compétences et réglages transférables. Entrée copie les fichiers manquants et Échap annule la copie. Les fichiers et connexions existants sont préservés. Définissez les règles puis relancez la copie pour inclure la mémoire de Claude des projets identifiés affectés à ce compte. Supprimer efface le compte ajouté, ses règles et ses fichiers locaux après confirmation. Si ce compte était prioritaire, Par défaut reprend le relais. Antigravity et OpenCode proposent uniquement Par défaut.

L’intégration zsh d’Eitr suit les changements de dossier et respecte les variables exportées manuellement. Si vous gérez votre fichier de démarrage zsh ou Bash, ajoutez-y `source /usr/share/eitr/lib/ai-accounts.sh`. Bash se met à jour à la prochaine invite.

Ollama possède un compte local. Les noms et la sélection restent sur ce PC dans `eitr/ai-accounts.json` (0600) ; les dossiers séparés sont sous `$XDG_DATA_HOME/eitr/ai-accounts/` (0700).

Utilisation de l’IA regroupe les comptes dont l’utilisation est lisible par assistant et masque l’utilisation illisible ou non prise en charge. Les sections sont fermées à la connexion et conservent leur état ouvert ou fermé pendant la session.

Développement > IA propose un menu pour chaque assistant installé : Antigravity CLI, Claude Code, Codex, Gemini CLI, GitHub Copilot CLI, Grok Build, OpenCode et Pi. Installez-les depuis Installer > CLI d’IA ; en leur absence, Développement > IA y renvoie.

Les menus de session gardent **Nouveau** en premier, puis trient les autres actions par ordre alphabétique. Claude Code et GitHub Copilot CLI proposent **Nouvelle avec nom**, **Continuer la dernière**, **Sélecteur de sessions** et la reprise par nom ou ID (Claude affiche **Reprendre par nom**). Codex propose **Continuer la dernière**, **Sélecteur de sessions** et **Reprendre par nom ou ID**.

Gemini CLI propose **Continuer la dernière**, un **Sélecteur de sessions** Walker et **Reprendre par numéro** ; cette dernière option affiche la liste numérotée dans le terminal avant de demander le numéro. Grok Build propose **Continuer la dernière**, un **Sélecteur de sessions** Walker et **Reprendre par ID ou titre**. OpenCode propose **Continuer la dernière**, un **Sélecteur de sessions** Walker, **Reprendre par ID** et **Nouvelle avec nom** via son option d’ID : un nouveau nom crée une session, un ID existant la reprend.

Antigravity CLI propose **Continuer la dernière** et **Reprendre par ID**, sans option de liste ou de nommage prise en charge. Pi conserve uniquement **Nouveau**, car les options de session n’ont pas pu être confirmées dans la documentation disponible du paquet. Les sélecteurs Walker affichent les titres et dates disponibles ; une liste vide affiche un message.

Les champs nom/ID vides annulent. Les sous-menus de comptes sont conservés.

Ouvrir un projet LazyVim ou VS Code demande d’abord un dossier, en partant de votre dossier personnel (sans les dossiers cachés) : entrez dans les dossiers pour descendre, utilisez Ouvrir pour choisir le dossier courant et Retour pour remonter ou revenir au menu depuis le niveau supérieur. La saisie cherche dans tous les dossiers sous le dossier courant, jusqu’à six niveaux, sans `node_modules`, `target`, `build`, `dist`, `venv` ni `__pycache__`, en listant d’abord les dossiers portant exactement ce nom et les plus proches avant les plus profonds ; l’étape de dossier des menus IA fonctionne de la même façon.

Vous pouvez aussi lancer Antigravity CLI, Claude Code, Codex, Gemini CLI, GitHub Copilot CLI, Grok Build, OpenCode et Pi par commande. Si l’outil manque, Eitr présente son rôle et propose la même installation que Installer > CLI IA. Entrée confirme l’installation ; Échap annule. Sans terminal interactif, la commande se termine avec des instructions d’installation. Les exécutables installés ont priorité sur ces lanceurs. Connectez-vous depuis chaque outil ; Eitr ne fournit ni exécutables d’assistants ni identifiants.

Développement > IA > Assistant par défaut sélectionne un assistant installé sur cet ordinateur. **SUPER + A** l’ouvre dans un terminal ; sans choix par défaut, le sélecteur s’ouvre. L’assistant de SUPER + A a un accès complet par défaut : il peut modifier les fichiers et exécuter des commandes sans demander.

Les assistants ouverts depuis Développement > IA gardent leurs demandes d’autorisation habituelles. Choisissez **Paramètres > Assistant IA > Accès des assistants > Demander avant les modifications** pour rétablir les autorisations habituelles. Ce choix reste sur ce PC dans `eitr/ai.json`. Les restrictions de l’organisation imposent les demandes. Sudo exige toujours votre mot de passe.

La collaboration sans fenêtre et les rappels vocaux restent en lecture seule.

Lors d’un changement de thème, Eitr modifie uniquement le réglage clair/sombre dans les fichiers existants et lisibles de Claude Code, Gemini CLI et Grok Build. Les autres réglages et la mise en forme sont conservés. Les clients non installés et les fichiers absents ou invalides sont ignorés ; les assistants sans réglage clair/sombre pris en charge utilisent les couleurs du terminal.

Les versions de SDK et les sources d’installation sont maintenues dans les manifestes de la distribution. Fiez-vous au sélecteur actuel : un exemple du manuel ne promet pas la dernière version du projet d’origine. L’installation peut nécessiter des téléchargements.

### OpenCode, Pi et la compétence Eitr

Install > AI CLIs propose aussi **OpenCode** (`opencode`, paquet officiel Arch) et **Pi** (`pi`, paquet npm `@mariozechner/pi-coding-agent`). Tous deux disposent de menus Development > AI, de lanceurs proposant l’installation des commandes absentes et d’un choix comme assistant par défaut pour SUPER + A. OpenCode utilise `--auto` pour l’accès complet. Son menu de comptes propose seulement Default : changer le dossier de configuration n’isole pas les identifiants.

Pi permet des comptes séparés avec `PI_CODING_AGENT_DIR` et reçoit les consignes du manuel via `--append-system-prompt`. Pi ne possède pas de demandes de permission intégrées ; Eitr refuse son lancement interactif en mode Ask before changes ou sous restrictions d’organisation. Aucun des deux ne sert d’assistant de collaboration en lecture seule.

La compétence **Eitr** fournie explique comment modifier le bureau sans danger et renvoie à ce manuel hors ligne. `eitr-config seed` copie la même source dans `~/.claude/skills/eitr/SKILL.md` pour Claude Code et `~/.agents/skills/eitr/SKILL.md` pour Codex, Gemini CLI et OpenCode lorsque la découverte des compétences est active. `eitr-config update` actualise les copies intactes, conserve celles créées ou modifiées par l’utilisateur et écrit les nouvelles valeurs dans `.eitr-new` pour examen. Les installations existantes reçoivent les compétences manquantes à la connexion. Les consignes de démarrage propres aux CLI restent actives ; aucune connexion à un fournisseur n’est effectuée.

### Ollama

Développement > IA > Assistant par défaut propose toujours **Ollama (local, expérimental)**, sans compte ni abonnement. La première fois, un terminal explique les téléchargements uniques avant toute modification : le paquet Arch `ollama` (environ 15 Mo) et le modèle de langage par défaut `qwen3:4b` (environ 2,5 Go, licence Apache-2.0). Une seule confirmation (Entrée confirme ; Échap annule) installe le paquet, crée le service utilisateur `eitr-ollama.service`, télécharge le modèle en affichant la progression et le définit par défaut. Si une étape échoue, sa sortie reste à l’écran et l’assistant par défaut précédent est conservé.

Dans le module facultatif **Ollama**, démarrez le service et choisissez **Modèle de l’assistant local**. Les modèles installés sont activés immédiatement. Pour les autres, la taille approximative s’affiche avant la sélection. Eitr ne change de modèle qu’une fois le téléchargement terminé. Vous pouvez l’annuler ou fermer le panneau et le laisser continuer. Les autres modèles sont conservés et votre choix est enregistré sur ce PC.

Tout reste sur ce PC : le service n’écoute que sur `127.0.0.1:11434`, démarre au besoin et garde ses modèles dans `~/.local/share/eitr/ollama`. Il est nettement moins fiable que les assistants cloud, surtout avec des formulations inhabituelles, et plus lent sur le processeur. Les rappels vocaux vérifient ses réponses comme celles de tout autre assistant : une mauvaise réponse ne change rien. **SUPER + A** ouvre une discussion avec le modèle ; `/bye` la ferme. Il n’est jamais proposé comme aide aux assistants qui travaillent ensemble et n’a pas d’entrée dans Utilisation de l’IA.

Sélectionnez **Ollama** dans le même menu et appuyez sur **Delete**. La suppression demande une confirmation, puis supprime le service et les modèles, réinitialise l’assistant par défaut s’il était local et désinstalle `ollama` si la configuration l’a installé. La clé et l’historique de discussion propres à Ollama dans `~/.ollama` sont conservés.

## Supervision

Développement > Supervision rend vos tableaux de bord accessibles par recherche. **Ajouter un tableau de bord** demande le service (Grafana, Datadog, Sentry, New Relic, Prometheus ou Autre), un nom et son adresse. Le menu l’ouvre ensuite dans le navigateur. Les entrées sont conservées uniquement sur cet ordinateur, dans `~/.config/eitr/monitoring.json` ; Delete en supprime une. N’incluez jamais de mots de passe ni de jetons dans une adresse.

**Outils de supervision** installe des outils en ligne de commande : `promtool` de Prometheus et la Sentry CLI. Les espaces de travail Amazon Managed Grafana se trouvent dans Cloud > AWS > votre compte > Grafana, avec les autres outils AWS.

## Comptes et opérations cloud

L’affichage de l’utilisation IA nécessite un client installé et configuré ; connectez-vous selon sa procédure normale. Les quotas et la facturation d’entreprise ou d’API peuvent différer des panneaux compatibles pour comptes personnels. EITR ne contient aucun identifiant de connexion.

Les menus cloud utilisent vos comptes et profils locaux. Les profils AWS proviennent de la configuration AWS locale ou de l’association de profils EITR. Google Cloud affiche des configurations gcloud nommées avec compte et projet. Sans projet, il vous en demande un à l’ouverture des outils de ressources ; Connexion reste accessible avant la découverte des projets. Azure liste les abonnements activés et leurs identifiants de locataire. Choisissez un contexte avant un outil : les outils Google Cloud et Azure se recherchent dans leur menu de contexte, pas globalement.

Les comptes AWS doivent avoir une section correspondante `[default]` ou `[profile NAME]` dans le fichier de configuration AWS (`~/.aws/config`, ou `AWS_CONFIG_FILE` si défini). Les profils présents uniquement dans le fichier des identifiants sont exclus, ainsi que les profils de configuration définissant `endpoint_url` (même vide), y compris les paramètres de service imbriqués et les groupes `[services NAME]` référencés, car ils peuvent viser des services compatibles S3 comme Cloudflare R2. `EITR_AWS_PROFILES` peut nommer ou restreindre les profils admissibles, mais ne peut pas inclure les profils exclus. EITR ne modifie aucun des deux fichiers AWS.

Ouvrir un contexte Google supprime les substitutions de projet héritées sans rapport ; les configurations sans projet en demandent un pour les outils de ressources. Le retour du terminal conserve le contexte et le projet choisi pour une configuration sans projet, sans changer les paramètres CLI globaux. Connexion, Vérifier l’authentification et Actualiser figurent dans chaque contexte détecté. La connexion Google vise le compte configuré ; la connexion Azure vise son locataire et restaure ensuite l’abonnement par défaut précédent. Actualiser dans Azure renouvelle le cache d’abonnements et affiche celui sélectionné.

Chaque menu propose **Ajouter un compte AWS**, **Ajouter un compte GCP** ou **Ajouter un compte Azure**, pour configurer autant de comptes que nécessaire, par exemple Développement et Production d’une entreprise. Après le nom, la configuration propre à la CLI du fournisseur s’exécute : profil AWS via AWS SSO (IAM Identity Center) ou clés d’accès, configuration gcloud distincte avec connexion et projet, ou connexion Azure dont vous nommez les abonnements. Si `gcloud` ou `az` manque, son installation est proposée d’abord. **Ctrl+R** renomme un compte.

Les noms sont dans `~/.config/eitr/cloud-contexts.json`, associés au profil AWS, à la configuration gcloud ou à l’identifiant d’abonnement. EITR ne déduit pas les environnements et n’y stocke aucun identifiant secret ; Ajouter ne change jamais un compte CLI global par défaut. Grafana et les opérations cloud nécessitent les comptes et permissions correspondants. Certaines actions consultent seulement des données ; d’autres modifient des ressources distantes : vérifiez l’opération et le compte avant de confirmer.

Gardez jetons, secrets `.env` et identifiants hors des dotfiles partagés et captures d’écran. La configuration du shell charge les gestionnaires compatibles sans que les installateurs réécrivent vos profils. Apprendre conserve des références dédiées à LazyVim, tmux et cmux.

## Les assistants travaillent ensemble

Développement > IA > Permettre aux assistants de travailler ensemble est
désactivé par défaut. Reliez les clients Claude, Codex, Copilot, Grok et Gemini
CLI installés qui semblent connectés. Chaque transfert utilise l’abonnement
ou la facturation API de l’auxiliaire et compte dans ses limites. Pour les autres
clients, les connexions par clé API seule ou trousseau ne sont pas détectées.

Gemini est détecté uniquement avec `GEMINI_API_KEY` ou `GOOGLE_API_KEY` non vide,
ou `security.auth.selectedType` égal à `gemini-api-key` ou `vertex-ai` dans
`~/.gemini/settings.json`. La connexion Google personnelle ne compte pas :
Google ne la sert plus. Gemini tourne sans interface en mode plan, sans serveur
MCP ni extension. Eitr l’a testé avec une clé API gratuite : il a répondu à une
question en lecture seule et à une question passée par le pont.

Le mode plan est documenté comme accessible en lecture seule ;
Eitr n’a pas vérifié son comportement avec les fichiers, le shell ou les fichiers
de plan.

Demandez à votre assistant de consulter l’autre pour une relecture, une
explication ou une suggestion. Approuvez chaque transfert dans la demande
normale de l’assistant appelant ; Eitr n’autorise jamais ces outils à l’avance. N’activez pas l’approbation automatique des outils du serveur assistants. Les
auxiliaires ne font que lire ; les modifications restent à votre assistant
principal.

Un auxiliaire ne peut pas en appeler un autre. Une notification
indique qui a consulté qui, et chaque demande est limitée à trois minutes. L’auxiliaire lit le répertoire de travail courant de l’appelant ; la question
et le contexte peuvent être envoyés au fournisseur de cet assistant.

L’option enregistre un serveur MCP `assistants` avec la commande de chaque
assistant (`claude mcp add`, `codex mcp add`, `copilot mcp add` et `grok mcp add`, `gemini mcp add -s user`) :
chaque assistant écrit lui-même ses réglages. Un serveur existant du même nom reste intact et est
signalé. Les changements sont enregistrés seulement
sur cet ordinateur dans `~/.local/state/eitr/assistants.json` (ou `XDG_STATE_HOME`). Désactiver l’option retire exactement les entrées d’Eitr ; si une entrée a été
modifiée ensuite, Eitr la conserve et signale le conflit.

Redémarrez les sessions
d’assistants après un changement. La vérification de bout en bout avec des
comptes réels reste à effectuer séparément.

Antigravity CLI (`agy`) est disponible pour les comptes Google personnels dans Installer > CLI d’IA et via le lanceur de premier usage. Il n’est jamais inclus dans la distribution. Il s’installe avec l’installateur officiel de Google, qui vérifie le téléchargement, et vous vous connectez avec votre compte Google. Il n’est pas encore proposé comme assistant sollicité.

Un `agy` déjà installé peut être lancé normalement. Gemini CLI nécessite une clé API Gemini ou un compte Google Cloud/entreprise. Antigravity n’est pas un auxiliaire de collaboration : le mode sans interface refuse même les lectures. Le débloquer exige de contourner les permissions ou de changer les règles globales. Eitr le réexaminera quand il proposera des permissions par exécution ou un mode sans interface en lecture seule.

### Fournisseurs supplémentaires

Développement > Cloud propose aussi Cloudflare (`wrangler`), DigitalOcean (`doctl`), Hetzner Cloud (`hcloud`), Oracle Cloud (`oci`), Vercel, Netlify et IBM Cloud (`ibmcloud`). Ajoutez un compte avec un nom en minuscules, chiffres ou tirets. Ces espaces privés résident dans `~/.config/eitr/cloud-accounts/<provider>/<name>` ; les configurations existantes des fournisseurs ne sont jamais importées. Le fournisseur et l’espace choisi restent visibles dans le sélecteur d’outils et le terminal. Le retour du terminal conserve cet espace ; Shift+Backspace revient à la liste des comptes. Choisir un espace ne modifie jamais la valeur globale par défaut de la CLI.

Les programmes manquants `wrangler`, `doctl` et `hcloud` sont proposés depuis les dépôts officiels Arch (`doctl` et `hcloud` dans extra). Oracle Cloud et IBM Cloud utilisent leurs scripts shell officiels par HTTPS depuis `distro/installers.json` ; Oracle reçoit `--accept-all-defaults`. Vercel (`vercel`) et Netlify (`netlify-cli`, commande `netlify`) utilisent la recette NVM/npm existante. L’installation demande confirmation.

La connexion et les actions de compte s’exécutent uniquement dans l’espace privé choisi. DigitalOcean et Hetzner listent les contextes natifs ; Oracle liste les profils du fichier `~/.oci/config` de cet espace. Le contexte/profil choisi est enregistré localement et transmis par commande, sans changer les valeurs globales. Vercel et Netlify proposent leur action native de changement ; saisissez ensuite le libellé de l’équipe/du compte choisi.

Vercel demande aussi un scope avant la connexion et transmet `--scope TEAM` aux commandes suivantes. IBM propose la connexion SSO et par clé API, affiche `ibmcloud target` et cible explicitement un compte et une région. Le contexte/profil/scope/compte et la région enregistrée restent visibles au retour dans le menu. Ces libellés sont des sélections locales, pas des identités distantes vérifiées.

Aucun identifiant secret ni variable de fournisseur existants ne sont hérités. Les consoles du navigateur ont leurs propres sessions ; vérifiez le compte avant toute action.

Les sept fournisseurs avec espaces privés utilisent des icônes neutres pour les ressources et les actions, avec de brèves descriptions. Les comptes apparaissent d’abord par ordre alphabétique, suivis d’Ajouter un compte ; les outils sont triés par leurs noms traduits. Le sélecteur affiche le compte, le contexte et la région enregistrée, et chaque rapport en lecture seule reprend ce contexte au-dessus de sa sortie. Les rapports conservent le paginateur partagé avec AWS ; aucune commande de ressources ni recherche de journaux supplémentaire n’est ajoutée.

| Fournisseur | Connexion | Liste / changement / contexte par commande |
| --- | --- | --- |
| Cloudflare | `wrangler login` | — |
| DigitalOcean | `doctl auth init --context NAME` | `doctl auth list`; `doctl auth switch --context NAME`; `--context NAME` |
| Hetzner Cloud | `hcloud context create NAME` | `hcloud context list`; `hcloud context use NAME`; `--context NAME` |
| Oracle Cloud | `oci session authenticate --profile-name NAME --region REGION` | `~/.oci/config`; `--profile NAME --auth security_token` |
| Vercel | `vercel login` | `vercel switch`; `--scope TEAM` |
| Netlify | `netlify login` | `netlify switch` |
| IBM Cloud | `ibmcloud login --sso`; `ibmcloud login --apikey` | `ibmcloud target`; `ibmcloud target -c ACCOUNT -r REGION` |

La navigation cloud utilise de véritables menus Elephant. Shift+Backspace revient au menu précédent : un service ou un sélecteur de ressources revient au menu qui le contient, le menu du compte revient à la liste des comptes du fournisseur et cette liste revient à Cloud. Le compte et le contexte sélectionnés restent visibles.

Eitr enregistre cette sélection de navigation dans `~/.config/eitr/cloud-navigation.json` ; les valeurs globales par défaut des CLI des fournisseurs restent inchangées. Les rapports conservent leur afficheur paginé, les recherches de journaux conservent fzf et la configuration conserve les formulaires de terminal avec révision. Les recherches en texte libre acceptent toujours du texte dans Walker ; ce ne sont pas des listes de navigation.

Supprimez un compte avec la touche Delete sur sa ligne ou **Supprimer le compte** dans son menu. La confirmation nomme le fournisseur et le compte : elle supprime la connexion de ce fournisseur pour ce compte sur cet ordinateur, sans affecter le compte distant. Annuler ne change rien. Seul le dossier privé du compte Eitr sélectionné est supprimé ; les liens symboliques, les chemins hors de la racine du fournisseur et les comptes ayant une action Eitr en cours sont refusés.

AWS, Azure et Google Cloud ne reçoivent pas cette action. La confirmation s’ouvre dans Walker avec Annuler et Confirmer ; aucun terminal ne s’ouvre.

Les rapports en lecture seule utilisent l’environnement privé du compte sélectionné et le paginateur cloud existant. Cloudflare : compte, buckets R2, bases D1, espaces de noms KV, projets Pages et files d’attente. DigitalOcean : Droplets, applications, bases de données, Kubernetes, volumes, domaines, répartiteurs de charge et solde. Hetzner : serveurs, volumes, réseaux, pare-feu, répartiteurs de charge, IP principales et instantanés.

Oracle : compartiments, instances, buckets et VCN. Vercel : projets, déploiements et domaines. Netlify : état et sites. IBM : compte, cible, groupes de ressources et instances de service. DigitalOcean et Hetzner transmettent toujours le contexte choisi ; Oracle transmet le profil et l’authentification par jeton de sécurité, et lit la tenancy uniquement dans le profil privé de ce compte.

La liste des buckets consulte d’abord l’espace de noms. Vercel transmet la portée de l’équipe sélectionnée. Les erreurs restent lisibles et ne provoquent jamais de nouvelle tentative avec un autre compte. Les recherches de journaux conservent le visualiseur fzf existant. Les vérifications en conditions réelles avec de vrais comptes restent à effectuer.

Les formulaires des comptes cloud, de Git Accounts (ajout et modification), des tableaux de bord de supervision et des applications web affichent les étapes à gauche et la réponse actuelle à droite. Utilisez les flèches ou Tab pour choisir une étape et Enter pour répondre. La révision affiche toutes les réponses avant toute modification ; revenez à une étape avec Gauche ou les autres flèches et utilisez PgUp/PgDn pour faire défiler les longues révisions.

Esc ou Ctrl+C annule sans enregistrer. La connexion au fournisseur commence après la révision ; en cas d’échec ou d’interruption, le nouveau compte est supprimé. Google Cloud demande un identifiant de projet facultatif avant la connexion ; Azure demande un libellé facultatif pour les abonnements et conserve leurs noms existants si le champ est vide.

Vercel demande la portée avant la connexion.

## Docker

Docker, docker-compose et Lazydocker sont installés, mais le service Docker est désactivé par défaut. Activez-le avec `sudo systemctl enable --now docker.service`.

Si `docker ps` indique un refus de permission, ajoutez votre utilisateur avec `sudo usermod -aG docker $USER`. Appartenir au groupe docker équivaut aux privilèges root. Déconnectez-vous puis reconnectez-vous, ou utilisez `newgrp docker` dans un terminal. Vérifiez vos groupes avec `id -nG`.
