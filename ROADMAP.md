# Feuille de route — Energy Management

Ce document recense les évolutions envisagées au-delà de la version 0.1.9 (voir le [CHANGELOG](CHANGELOG.md) pour ce qui est livré). La liste est ouverte : ce ne sont pas des promesses, mais un réservoir d'idées à prioriser selon les besoins réels.

---

## État au 30/11/2026

- **Version 0.1.8** installée sur le serveur.
- **Période d'observation** commencée le 08/11 avec la 0.1.1, **Pilotage coupé** : la décision est calculée et affichée, rien n'est écrit sur les onduleurs.
- **Jours bleus et blancs** : décision « réseau » et aucun écart. Les valeurs réelles des onduleurs (UTI, seuils 50 % et 95 %, charge 15 A) sont égales aux valeurs normales.
- **Premiers jours rouges, les 26/11 et 30/11** : la décision suit la table prévue. Le Pilotage étant coupé, rien n'est écrit, et l'Écart s'allume dès que les valeurs voulues diffèrent des valeurs normales.
  - **Veilles (25/11 et 29/11)** : « Lendemain rouge : charge renforcée 20 A » dès 22 h, jusqu'à 6 h. Chaque fois que la borne charge, la raison passe à « Lendemain rouge, borne en charge : charge normale », puis revient à la charge renforcée.
  - **30/11** : à 6 h, décision « batterie », raison « Jour rouge, réserve 30 % ». Valeurs voulues : SBU, seuil 12 à 30 %, seuil 13 à 35 %, charge 15 A.
  - **26/11** : de 6 h à 9 h 49, « Jour rouge, SOC inconnu : réseau », car la liaison RS485 du Docan était muette. Décision « batterie », réserve 30 %, dès le retour du SOC ; retour à « réseau » à 22 h, à la fin des heures pleines.
- **Activation du Pilotage** : bloquée par les points ouverts hors logiciel ci-dessous.

## À vérifier pendant l'observation

- **`sensor.rte_tempo_prochaine_couleur` entre minuit et 6 h : vérifiée en réel.** Entre 22 h et 6 h, elle doit désigner le jour Tempo qui commence à 6 h.
  - **Constaté les veilles des 26/11 et 30/11** : l'entité passe à « Rouge » vers 7 h la veille et le reste jusqu'à 6 h le jour rouge, sans changer à minuit. La charge renforcée couvre donc toutes les heures creuses, de 22 h à 6 h.
  - **Également constaté** : chaque matin, l'entité est `unavailable` de 6 h jusque vers 7 h, le temps que RTE publie la couleur du lendemain. C'est sans effet sur la décision : un lendemain inconnu est traité comme non rouge, et la charge renforcée ne joue qu'en heures creuses, qui finissent à 6 h.
- **Présence réseau lue « absent »** pendant 30 s le 10/11 à 20 h 00. Le capteur Growatt était lisible, il a bien indiqué une absence ; la décision est passée par « Coupure réseau », sans écriture. Reste à savoir s'il s'agit d'une vraie micro-coupure ou d'une fausse lecture de l'onduleur. Si l'événement se répète, le confronter à un autre témoin de présence réseau (compteur, prise connectée côté réseau).
- **Vigilance météo : vérifiée en réel.** Le 19/11 à 0 h 10, Météo-France est passé en orange pour la pluie-inondation. La réserve active est passée de 30 à 50 % à la même seconde. C'était un jour bleu : la décision est restée « réseau » et la raison « Fonctionnement normal », comme prévu, puisque la réserve ne s'applique qu'en mode batterie. Reste à voir, un jour rouge sous vigilance, la raison du type « Jour rouge, réserve 50 % (vigilance …) ».
- **Capteur réseau illisible aux redémarrages** : à chaque démarrage de Home Assistant, le capteur Growatt est illisible environ une seconde. La décision passe par « Capteur réseau indisponible », sans écriture, puis revient à « réseau ». C'est le comportement attendu depuis la 0.1.2 ; rien à faire. Le 30/11 à 3 h 01 et 3 h 02, il est aussi devenu illisible environ une seconde, sans redémarrage de l'extension, avec le même traitement. À surveiller s'il devient fréquent.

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
