# Feuille de route — Energy Management

Ce document recense les évolutions envisagées au-delà de la version 0.1.9 (voir le [CHANGELOG](CHANGELOG.md) pour ce qui est livré). La liste est ouverte : ce ne sont pas des promesses, mais un réservoir d'idées à prioriser selon les besoins réels.

---

## État au 31/12/2026

- **Version 0.1.9** installée sur le serveur.
- **Période d'observation** commencée le 08/11 avec la 0.1.1, **Pilotage coupé** : la décision est calculée et affichée, rien n'est écrit sur les onduleurs.
- **Jours bleus et blancs** : décision « réseau » et aucun écart. Les valeurs réelles des onduleurs (UTI, seuils 50 % et 95 %, charge 15 A) sont égales aux valeurs normales.
- **Jours rouges observés : 26/11, 30/11, 22/12 et 30/12** (l'historique de Home Assistant ne garde que dix jours ; ceux du 01/12 au 20/12 n'ont pas été relevés) : la décision suit la table prévue. Le Pilotage étant coupé, rien n'est écrit, et l'Écart s'allume dès que les valeurs voulues diffèrent des valeurs normales.
  - **Veilles** : « Lendemain rouge : charge renforcée 20 A » dès 22 h, jusqu'à 6 h. La nuit du 21 au 22/12 s'est déroulée sans bascule due à la borne. Celles des 25/11, 29/11 et surtout 29/12 ont été entrecoupées de passages en « borne en charge : charge normale », à tort au moins le 29/12 (voir [À corriger](#à-corriger-avant-dactiver-le-pilotage)).
  - **30/11** : à 6 h, décision « batterie », raison « Jour rouge, réserve 30 % ». Valeurs voulues : SBU, seuil 12 à 30 %, seuil 13 à 35 %, charge 15 A.
  - **26/11** : de 6 h à 9 h 49, « Jour rouge, SOC inconnu : réseau », car la liaison RS485 du Docan était muette. Décision « batterie », réserve 30 %, dès le retour du SOC ; retour à « réseau » à 22 h, à la fin des heures pleines.
  - **22/12** : « batterie » à 6 h, réserve 30 %, retour à « réseau » à 22 h. À 13 h 20, le SOC a été illisible pendant 33 s : « Jour rouge, SOC inconnu : réseau », puis retour à « batterie ».
  - **30/12** : « batterie » de 6 h à 22 h sans interruption, réserve 30 %.
- **Activation du Pilotage** : bloquée par les points ouverts hors logiciel ci-dessous, et à éviter avant les corrections qui suivent.

## À corriger avant d'activer le Pilotage

Aujourd'hui, la décision suit chaque changement des sources aussitôt, sans délai, même quand une mesure devient illisible quelques secondes. Pilotage coupé, c'est sans conséquence. Pilotage actif, chaque bascule écrirait sur les onduleurs.

- **Mesure de la borne illisible** : dans la nuit du 29 au 30/12, `sensor.shelly_em_2_channel_1_power` est devenu `unavailable` 160 fois, 2 h 32 en tout (30 s en médiane, 15 min au plus). La borne ne chargeait pas : 7 à 8 W toute la nuit. Une borne illisible est considérée en charge ; la décision a donc basculé 160 fois entre 20 A et 15 A, soit jusqu'à 320 écritures avec le Pilotage actif. Les bascules des 25/11 et 29/11, souvent de quelques secondes, avaient probablement la même cause.
  - **Côté logiciel** : garder la dernière valeur connue pendant une courte absence, et limiter la fréquence des changements de courant de charge.
  - **Côté matériel** : trouver pourquoi le Shelly devient injoignable (Wi-Fi, alimentation).
- **SOC illisible quelques secondes** : le 22/12 à 13 h 20, 33 s d'absence du Docan auraient fait repasser les onduleurs sur le réseau, puis sur batterie. Même remède : tolérer une courte absence avant de quitter le mode batterie.
- **Fausse décision « batterie » à 6 h, le lendemain d'un jour rouge** : les heures creuses finissent avant que la couleur du jour soit mise à jour. Constaté le 23/12 (3 s) et le 31/12 (2 s) : « Jour rouge, réserve 30 % » alors que le jour était bleu. Attendre que la situation soit stable avant d'écrire.

## À vérifier pendant l'observation

- **`sensor.rte_tempo_prochaine_couleur` entre minuit et 6 h : vérifiée en réel.** Entre 22 h et 6 h, elle doit désigner le jour Tempo qui commence à 6 h.
  - **Constaté les veilles des 26/11, 30/11, 22/12 et 30/12** : l'entité passe à « Rouge » vers 7 h la veille et le reste jusqu'à 6 h le jour rouge, sans changer à minuit. Elle permet donc la charge renforcée pendant toutes les heures creuses, de 22 h à 6 h.
  - **Également constaté** : chaque matin, l'entité est `unavailable` de 6 h jusque vers 7 h, le temps que RTE publie la couleur du lendemain. C'est sans effet sur la décision : un lendemain inconnu est traité comme non rouge, et la charge renforcée ne joue qu'en heures creuses, qui finissent à 6 h.
- **Présence réseau lue « absent »** pendant 30 s le 10/11 à 20 h 00. Le capteur Growatt était lisible, il a bien indiqué une absence ; la décision est passée par « Coupure réseau », sans écriture. Reste à savoir s'il s'agit d'une vraie micro-coupure ou d'une fausse lecture de l'onduleur. Si l'événement se répète, le confronter à un autre témoin de présence réseau (compteur, prise connectée côté réseau).
- **Vigilance météo : vérifiée en réel.** Le 19/11 à 0 h 10, Météo-France est passé en orange pour la pluie-inondation. La réserve active est passée de 30 à 50 % à la même seconde. C'était un jour bleu : la décision est restée « réseau » et la raison « Fonctionnement normal », comme prévu, puisque la réserve ne s'applique qu'en mode batterie. Reste à voir, un jour rouge sous vigilance, la raison du type « Jour rouge, réserve 50 % (vigilance …) ».
  - **Vigilance illisible** : le 23/12 de 0 h 44 à 2 h 45, l'entité était `unavailable` et la réserve est passée à 50 %, comme prévu.
  - **Changement de l'entité** : son état est désormais en anglais (`green`, `yellow`…). Sans effet : l'extension lit les attributs par phénomène, toujours en français (« Vert », « Jaune »). À revérifier à chaque mise à jour de Home Assistant : si les attributs passaient aussi en anglais, une vigilance orange ne serait plus reconnue.
- **Capteur réseau illisible aux redémarrages** : à chaque démarrage de Home Assistant, le capteur Growatt est illisible environ une seconde. La décision passe par « Capteur réseau indisponible », sans écriture, puis revient à « réseau ». C'est le comportement attendu depuis la 0.1.2 ; rien à faire. Le 30/11 à 3 h 01 et 3 h 02, il est aussi devenu illisible environ une seconde, sans redémarrage de l'extension, avec le même traitement. Cela s'est reproduit le 22/12 à 13 h 17 (5 s) et le 28/12 à 3 h 02 (31 s). À surveiller.

## Pistes hors périmètre

| Piste | Motivation |
|---|---|
| Production solaire | Tenir compte de la production pour décider du mode et de la réserve. |
| Pilotage de la borne de recharge ou de la piscine | Décaler ces charges hors de la maison câblée derrière les onduleurs. |
| Historique et calcul des économies | Chiffrer le gain des jours rouges. |
| Recharge complète périodique | Recaler les compteurs de batterie. |
| Réglages modifiables depuis le panneau | Aujourd'hui, les valeurs se changent dans les options de l'intégration. |

## Points ouverts hors logiciel

- **Liaison N-PE** : bloquante pour l'activation du Pilotage.
  - **Origine établie** : Growatt confirme par écrit que le relais N-PE interne du SPF 6000 ES Plus est fermé sur batterie et ouvert en bypass, réseau présent ou non. Les mesures concordent : N-PE à 0 V sur batterie le 29/11/2026, PE raccordé ; neutre de sortie flottant le 21/11/2026, PE non raccordé.
  - **Contacteur N-PE abandonné** : il ferait double emploi avec le relais interne.
  - **Reste à faire** : déclarer l'installation conforme par un électricien qualifié, notamment le déclenchement des 30 mA sur batterie, la coupure réseau, les transitions et les deux onduleurs en parallèle (voir le README).
- **Courant maximal du bypass** de chaque onduleur : toute la maison y passe en mode réseau.
- **Pointe au-delà de 12 kW** possible sur batterie (induction, four et sèche-linge ensemble).
