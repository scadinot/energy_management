"""Panneau : entités de l'extension retrouvées même après un renommage.

Exécute tests/panel_harness.js avec Node (DOM minimal, hass simulé).
Sauté si Node n'est pas installé.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

HARNESS = Path(__file__).parent / "panel_harness.js"
# Linux (CI) : node ; WSL : le node.exe de Windows, accessible par l'interopérabilité
NODE = shutil.which("node") or shutil.which("node.exe")

pytestmark = pytest.mark.skipif(NODE is None, reason="Node absent")


def _chemin_pour_node(chemin: Path) -> str:
    """Chemin lisible par Node : converti pour node.exe lancé depuis WSL."""
    if NODE.endswith(".exe") and shutil.which("wslpath"):
        return subprocess.run(
            ["wslpath", "-w", str(chemin)], check=True, capture_output=True, text=True
        ).stdout.strip()
    return str(chemin)


@pytest.fixture(scope="module")
def rendu() -> dict:
    sortie = subprocess.run(
        [NODE, _chemin_pour_node(HARNESS)],
        check=True,
        capture_output=True,
        timeout=30,
    )
    return json.loads(sortie.stdout.decode("utf-8"))


def test_entites_renommees_retrouvees(rendu):
    """Identifiants renommés après l'enregistrement : le panneau les retrouve."""
    r = rendu["renamed"]
    assert "Réseau" in r["decision"]
    assert "Fonctionnement normal" in r["decision"]
    assert "30 %" in r["battery"]
    assert "Écart : Seuil 12" in r["header"]
    # Pilotage trouvé (actif) et non le leurre d'une autre intégration (off)
    assert "checked" in r["header"] and "disabled" not in r["header"]
    assert "Pilotage actif" in r["header"]
    # Valeur voulue lue dans les attributs de Mode voulu
    assert "50 %" in r["inverters"]


def test_repli_sur_la_configuration(rendu):
    """Sans hass.entities, les identifiants de la configuration servent encore."""
    r = rendu["fallback"]
    assert "Réseau" in r["decision"]
    assert "30 %" in r["battery"]


def test_renommage_apres_le_premier_rendu(rendu):
    """Un nouvel objet hass.entities est relu : le renommage suivant est suivi."""
    r = rendu["renamedLater"]
    assert "Réseau" in r["decision"]
    assert "Pilotage actif" in r["header"]


def test_presence_reseau_coupure_et_capteur_distincts(rendu):
    """Vraie coupure, capteur illisible ou absent, non configuré : quatre libellés."""
    g = rendu["grid"]
    assert "Présent" in g["on"]["battery"]
    assert "Absent" in g["off"]["battery"]
    assert "Coupure réseau" in g["off"]["decision"]
    for cas in ("unavailable", "missing"):
        assert "Capteur indisponible" in g[cas]["battery"]
        assert "Absent" not in g[cas]["battery"]
        assert "Non configurée" not in g[cas]["battery"]
        assert "Capteur réseau indisponible" in g[cas]["decision"]
    assert "Non configurée" in g["notConfigured"]["battery"]


def test_entites_introuvables(rendu):
    """Rien dans le registre ni dans la configuration : affichage « — »."""
    r = rendu["lost"]
    assert "Réseau" not in r["decision"]
    assert "—" in r["decision"]
    assert "disabled" in r["header"]


def test_formats_et_periode_tarifaire(rendu):
    """Valeurs réelles brutes (« 50.0 ») au format voulu ; libellé sans contradiction."""
    r = rendu["formats"]
    inv = r["inverters"]
    for brut in ("50.0", "95.0", "15.0"):
        assert brut not in inv
    # Voulu et réel identiques : chaque valeur apparaît deux fois, en vert
    assert inv.count("50 %") == 2
    assert inv.count("95 %") == 2
    assert inv.count("15 A") == 2
    assert 'class="diff"' not in inv
    assert "99,8 %" in r["battery"]
    assert "Période tarifaire" in r["days"]
    assert "Heures pleines" in r["days"]
    assert "Heures creuses" not in r["days"]


def test_activation_avertit_du_neutre_separe(rendu):
    """Activer le Pilotage rappelle le risque et le critère de conformité."""
    message = rendu["toggle"]["onRefused"]["message"]
    assert "sépare son neutre de sortie" in message
    assert "coupe le neutre" not in message
    assert "origine de la liaison N-PE" in message
    assert "30 mA" in message
    assert "liaison N-PE" in message
    assert "électricien qualifié" in message
    assert "conforme" in message


def test_activation_ecrit_seulement_apres_accord(rendu):
    """Refus : aucun appel, case restaurée. Accord : un seul appel."""
    refus = rendu["toggle"]["onRefused"]
    assert refus["calls"] == []
    assert refus["checked"] is False
    assert rendu["toggle"]["onAccepted"]["calls"] == [
        ["switch", "turn_on", {"entity_id": "switch.energy_management_pilotage"}]
    ]


def test_coupure_sans_avertissement(rendu):
    """Couper le Pilotage reste un geste simple, sans mise en garde."""
    coupure = rendu["toggle"]["offAccepted"]
    assert "N-PE" not in coupure["message"]
    assert "valeurs normales" in coupure["message"]
    assert coupure["calls"] == [
        ["switch", "turn_off", {"entity_id": "switch.energy_management_pilotage"}]
    ]


def test_second_chargement_sans_erreur(rendu):
    """Nouvelle version chargée dans la même page : pas d'erreur de définition."""
    assert rendu["reload"]["error"] is None
    assert rendu["reload"]["sameClass"] is True
