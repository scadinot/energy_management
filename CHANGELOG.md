# Changelog

Toutes les évolutions notables de cette intégration sont consignées dans ce fichier.

Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [Non publié]

## [0.1.9] - 2026-12-31

### Modifié

- Panneau, assistant et options : la mise en garde N-PE tient compte de la réponse de Growatt. Le relais interne du SPF 6000 ES Plus relie le neutre de sortie à la terre sur batterie, à condition que la borne PE soit raccordée à la terre de la maison. L'origine de la liaison étant établie, il reste une seule condition d'activation : l'installation déclarée conforme par un électricien qualifié.

## [0.1.8] - 2026-11-29

### Modifié

- Panneau, assistant et options : la mise en garde N-PE suit les mesures du 29/11. Sur batterie, l'onduleur sépare son neutre de sortie de celui du réseau ; la condition d'activation devient l'origine de la liaison N-PE sur batterie établie, puis l'installation déclarée conforme par un électricien qualifié. La reprise de la commande de la liaison n'est plus citée, le contacteur n'étant pas posé.

## [0.1.7] - 2026-11-22

### Modifié

- Panneau : la confirmation d'activation du Pilotage avertit que l'onduleur coupe le neutre sur batterie et rappelle les conditions : commande de la liaison N-PE reprise, installation déclarée conforme par un électricien qualifié.
- Assistant et options : la mise en garde N-PE exige une installation déclarée conforme, et non plus une simple mesure.

## [0.1.6] - 2026-11-11

### Corrigé

- Panneau : plus d'erreur « energy-management-panel has already been used » dans les journaux quand une nouvelle version est chargée dans un onglet resté ouvert pendant la mise à jour. Le panneau n'est déclaré qu'une fois ; l'ancienne version reste affichée jusqu'au rechargement de la page.

## [0.1.5] - 2026-11-11

### Corrigé

- Panneau : l'adresse du fichier porte le numéro de version (`energy_management_panel.js?v=0.1.5`). Après une mise à jour, le navigateur ne ressort plus l'ancien panneau de son cache ; un rechargement de la page suffit, sans vider le cache.

## [0.1.4] - 2026-11-11

### Corrigé

- Panneau : la ligne « Heures creuses » devient « Période tarifaire » ; son badge (Heures creuses ou Heures pleines) ne contredit plus le libellé.
- Panneau : les valeurs réelles des onduleurs s'affichent au même format que les valeurs voulues (« 50 % » et non « 50.0 % »), avec la virgule décimale française, comme le SOC et la réserve.

## [0.1.3] - 2026-11-09

### Modifié

- Options : **menu de configuration** comme dans Pool Control. Pages Sources, Commandes de l'onduleur, Valeurs et réglages, puis « Valider et enregistrer » ; chaque page revient au menu et rien n'est enregistré avant la validation. Les valeurs sont revérifiées à l'enregistrement : devenues fausses après un changement de commandes, elles renvoient vers leur page avec l'erreur, puis l'enregistrement se fait dès qu'elles sont corrigées. L'installation reste un assistant en trois étapes.

## [0.1.2] - 2026-11-09

### Modifié

- Présence réseau : un capteur configuré mais illisible (absent, `unknown`, `unavailable`) n'est plus confondu avec une vraie coupure. Mode voulu passe à « Capteur réseau indisponible » (nouvel état `capteur_reseau_indisponible`) avec la raison « Capteur de présence réseau indisponible, aucune écriture ». Le comportement reste celui d'une coupure : aucune écriture, remise aux valeurs normales reportée jusqu'au retour du capteur.
- Panneau : le bloc Batterie affiche « Capteur indisponible » au lieu de « Absent » (capteur illisible) ou de « Non configurée » (capteur configuré mais introuvable).

## [0.1.1] - 2026-11-08

### Corrigé

- Panneau : les entités de l'extension (Pilotage, Mode voulu, Raison, Réserve active, Écart) sont retrouvées dans le registre par leur clé de traduction. Un renommage après l'installation (par exemple en plaçant l'appareil dans une pièce) ne vide plus les blocs Décision, Réserve active et Voulu, et ne désactive plus la case Pilotage. Les identifiants transmis à l'enregistrement du panneau restent un repli.
- Test du panneau exécuté avec Node (DOM minimal), sauté si Node est absent.

## [0.1.0] - 2026-11-08

Première version.

### Ajouté

- **Passage sur batterie pendant les heures pleines des jours rouges** Tempo, avec seuil 12 abaissé à la réserve et seuil 13 à réserve + écart avant l'écriture du mode.
- **Réserve de secours ajustée selon la vigilance Météo-France** : 30 % normalement, 50 % si une vigilance orange ou rouge est active sur l'un des phénomènes surveillés.
- **Charge réseau renforcée** (20 A) pendant les heures creuses qui précèdent un jour rouge, si la borne ne charge pas.
- **Réconciliation** : état voulu des quatre commandes comparé à l'état réel à chaque changement d'entrée et chaque minute ; seuls les écarts sont corrigés, sans réécriture d'une valeur en place.
- **Écritures sûres** : séquentielles, relecture jusqu'à 60 s, trois essais (un appel de service sans réponse au bout de 60 s compte comme un essai raté), ordre préservant 13 ≥ 12 + écart, mode batterie écrit seulement après relecture des deux seuils, abstention si un seuil est illisible, arrêt immédiat à la coupure du Pilotage ou du réseau, une seule séquence à la fois, y compris pendant un rechargement des options.
- **Aucune écriture avant la fin du démarrage de Home Assistant** : calcul et affichage seulement, pour ne pas agir sur une couleur Tempo pas encore chargée.
- **Notifications d'échec** : une par épisode et par commande (notification persistante et service `notify` facultatif, conservé dans les options quand aucun service `notify` n'est proposé), effacée au succès suivant.
- **Verrou général Pilotage** (`switch`) : coupé par défaut, état conservé au redémarrage ; remise unique aux valeurs normales au passage actif vers coupé, suivie commande par commande (une commande relue à sa valeur normale en sort, une commande déjà remise puis réglée à la main n'est plus réécrite, une commande indisponible reste en attente sans réécriture des autres, un seuil seul n'est écrit que si 13 ≥ 12 + écart reste vrai), reportée pendant une coupure réseau, et conservée à un redémarrage ou un rechargement des options. Remise en attente visible : attributs `remise_en_attente` et `commandes_a_remettre` du Pilotage, pastille « Remise en attente » dans le panneau, repère de fin de remise avant la désinstallation.
- **Mode observation** : décision calculée même Pilotage coupé.
- **Entités d'état** : Mode voulu, Raison, Réserve active, Écart.
- **Panneau latéral** « Energy Management » (`/energy-management`), en lecture seule sauf l'interrupteur Pilotage.
- **Assistant de configuration en trois étapes** et options, avec contrôles de saisie ; aucun identifiant d'entité en dur.
- Traductions française et anglaise ; CI GitHub Actions (tests, HACS, Hassfest).
