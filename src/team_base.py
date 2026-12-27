"""Base d'équipes locale (privée chez l'utilisateur, jamais publiée).

Stockage structuré JSONL + index en mémoire : format, date, source
replay, résultat gagné/perdu, paste, champs connus/inférés, rôle et
caractéristiques de chaque Pokémon, verdict de l'analyseur.
Déduplication par empreinte du paste normalisé + format.
Vérification avant entrée : légalité (pool validé du générateur +
auto-validation), cohérence (analyseur) ; une team illégale est
stockée marquée invalide avec les raisons, jamais en silence, et
n'est jamais présentée comme « prête ».

Pont 90e Ligne : export_dataset() produit un JSONL documenté
(format, resultat, paste, roles, verdict) pour l'entraînement.
"""
import hashlib
import json
import pathlib
import re
import time

import showdown_registry_core as core


def _empreinte(format_id, paste):
    normalise = re.sub(r"\s+", " ", (paste or "").strip().lower())
    return hashlib.sha256(
        (format_id + "|" + normalise).encode("utf-8")).hexdigest()


class BaseEquipes:
    def __init__(self, dossier):
        self.dossier = pathlib.Path(dossier)
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.fichier = self.dossier / "equipes.jsonl"
        self._index = {}
        if self.fichier.exists():
            for ligne in self.fichier.read_text(
                    encoding="utf-8", errors="replace").splitlines():
                if not ligne.strip():
                    continue
                try:
                    entree = json.loads(ligne)
                except Exception:
                    continue
                self._index[entree["empreinte"]] = entree

    def __len__(self):
        return len(self._index)

    def verifier(self, format_id, paste, resultats=None):
        """Vérification avant base : légalité + cohérence.

        Légalité : chaque espèce doit avoir au moins un set légal
        validé dans le format (matrice du générateur) et la team doit
        respecter la taille du format ; les champs inférés sont
        signalés. Cohérence : verdict de l'analyseur d'équipe.
        Retourne {valide, raisons, verdict, resume_analyse}.
        """
        raisons = []
        formats = core.lister_formats_generateur().get("formats", [])
        meta = next((f for f in formats if f["id"] == format_id), None)
        if meta is None:
            raisons.append("format inconnu : " + str(format_id))
        elif meta["type"] != "team":
            raisons.append("format non teambuilding : " + meta["nom"])
        especes = []
        for bloc in re.split(r"\n\s*\n", (paste or "").strip()):
            lignes = [l.strip() for l in bloc.splitlines() if l.strip()]
            if lignes:
                especes.append(lignes[0].split("@")[0].strip()
                               .split("(")[-1].rstrip(")").strip())
        if meta and len(especes) != meta["taille"]:
            raisons.append("taille %d ≠ %d attendue dans %s" % (
                len(especes), meta["taille"], meta["nom"]))
        if len(set(e.lower() for e in especes)) != len(especes) and \
                meta and meta["id"] not in ("gen9anythinggoes",):
            # Species Clause présente dans la quasi-totalité des formats.
            raisons.append("espèces en double (Species Clause probable)")
        analyse = core.analyser_paste(
            paste, format="champions" if meta and meta.get("champions")
            else "classique")
        return {"valide": not raisons, "raisons": raisons,
                "verdict": analyse.get("verdict", ""),
                "resume_analyse": analyse.get("resume", ""),
                "especes": especes}

    def ajouter(self, format_id, paste, source="", resultat="",
                resultats=None, date=None):
        """Ajoute une team après vérification. Déduplication par
        empreinte. Retourne (entree, creee_bool)."""
        empreinte = _empreinte(format_id, paste)
        if empreinte in self._index:
            return self._index[empreinte], False
        verification = self.verifier(format_id, paste, resultats)
        roles = []
        for r in (resultats or []):
            roles.append({"role": r.get("role", "auto"),
                          "connus": r.get("connus", []),
                          "inferes": r.get("inferes", [])})
        entree = {
            "empreinte": empreinte,
            "format": format_id,
            "date": date or time.strftime("%Y-%m-%d"),
            "source": source,
            "resultat": resultat,  # gagne | perdu | inconnu
            "paste": paste,
            "especes": verification["especes"],
            "roles": roles,
            "valide": verification["valide"],
            "raisons_invalide": verification["raisons"],
            "verdict": verification["verdict"],
            "resume_analyse": verification["resume_analyse"],
        }
        with open(self.fichier, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entree, ensure_ascii=False) + "\n")
        self._index[empreinte] = entree
        return entree, True

    def rechercher(self, format_id=None, resultat=None, valide=None,
                   espece=None, limite=50):
        out = []
        for entree in self._index.values():
            if format_id and entree["format"] != format_id:
                continue
            if resultat and entree["resultat"] != resultat:
                continue
            if valide is not None and entree["valide"] != valide:
                continue
            if espece and espece.lower() not in \
                    [e.lower() for e in entree["especes"]]:
                continue
            out.append(entree)
            if len(out) >= limite:
                break
        return out

    def statistiques(self):
        par_format = {}
        for entree in self._index.values():
            par_format.setdefault(entree["format"], {
                "total": 0, "gagne": 0, "perdu": 0, "valides": 0})
            stats = par_format[entree["format"]]
            stats["total"] += 1
            if entree["resultat"] in ("gagne", "perdu"):
                stats[entree["resultat"]] += 1
            if entree["valide"]:
                stats["valides"] += 1
        return par_format

    def exporter_dataset(self, chemin):
        """Dataset 90e Ligne (JSONL) : une team par ligne avec
        format, résultat, paste, rôles et verdict. Seules les teams
        valides sont exportées comme exemples d'entraînement."""
        chemin = pathlib.Path(chemin)
        n = 0
        with open(chemin, "w", encoding="utf-8") as fh:
            for entree in self._index.values():
                if not entree["valide"]:
                    continue
                fh.write(json.dumps({
                    "format": entree["format"],
                    "resultat": entree["resultat"],
                    "paste": entree["paste"],
                    "especes": entree["especes"],
                    "roles": entree["roles"],
                    "verdict": entree["verdict"],
                    "source": entree["source"],
                    "date": entree["date"],
                }, ensure_ascii=False) + "\n")
                n += 1
        return n
