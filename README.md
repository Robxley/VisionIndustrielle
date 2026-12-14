# Vision Industrielle — BUT GEII (IUT de Bordeaux)

Supports de cours, travaux dirigés, travaux pratiques et évaluations du module **Vision industrielle**, avec génération automatisée des livrables étudiants (`PDF`, `.ipynb` exécutés, `.html` et archives `.zip`).

---

## 1. Organisation du dépôt

```text
VisionIndustrielle/
├── README.md                              # Ce guide d'utilisation
├── build_release.py                       # Script unique de génération du dossier release/
├── cours/
│   └── Vision industrielle.pptx           # Support de cours principal (source PowerPoint)
├── installation/
│   ├── installation_venv_opencv.md        # Guide d'installation Python / OpenCV
│   └── install_venv_TD4.ps1               # Script d'installation automatique Windows
├── TD/
│   ├── TD1_Boite_QRCode/
│   │   ├── enonce/                        # .md, .docx, images/
│   │   └── correction/                    # TD1-Boite_QRCode_correction.py (source unique)
│   ├── TD2_Objectifs/
│   │   ├── enonce/                        # .md
│   │   └── correction/                    # TD2-Objectifs_correction.py (source unique)
│   ├── TD3_Gourde/
│   │   ├── enonce/                        # .md, .docx, images/
│   │   └── correction/                    # TD3-JupyterNotebookBouteille_correction.py
│   ├── TD4_Traitement_Image/
│   │   ├── enonce/                        # .md, squelette .py, images/
│   │   └── correction/                    # TD4-Traitement_image_correction.py
│   ├── TD5_Analyse_Video/
│   │   ├── enonce/                        # .md, squelette .py
│   │   └── correction/                    # TD5-AnalyseVideo_correction.py
│   └── TP_Asyril_EYE+/
│       ├── enonce/                        # Asyril_eye+.docx
│       └── Domino/                        # Programme robot Universal Robots UR3e
└── evaluations/                           # Évaluations (isolées dans release/Evaluations/)
    ├── Eval_01/
    │   ├── enonce/                        # Eval_01.md, Eval_01.docx, images/
    │   └── correction/                    # Eval_01_correction.py
    └── Eval_02/
        ├── enonce/                        # Eval_02.md, Eval_02.docx, images/
        └── correction/                    # Eval_02_correction.py
```

> **Principe de source unique** : les scripts `.py` au format cellules (`# %%`) constituent la seule source de code versionnée sous Git. Les notebooks `.ipynb`, les rendus `.html` et les `.pdf` sont générés automatiquement dans `release/` (dossier ignoré par Git) afin d'éviter toute désynchronisation.

---

## 2. Prérequis pour exécuter `build_release.py`

- **Windows** avec **Microsoft PowerPoint** (pour l'export PDF du cours) et **Microsoft Edge** (pour les PDF des énoncés).
- **Environnement virtuel Python `.venv`** à la racine du dépôt :

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install jupyter nbconvert nbclient opencv-python matplotlib lxml mistune python-pptx python-docx
```

---

## 3. Utilisation de `build_release.py`

### Afficher l'aide et la liste des cibles

```powershell
.\.venv\Scripts\python.exe build_release.py help
.\.venv\Scripts\python.exe build_release.py --list
```

### Commandes courantes

```powershell
# Tout régénérer (cours + énoncés + corrections + 2 archives .zip)
.\.venv\Scripts\python.exe build_release.py
.\.venv\Scripts\python.exe build_release.py ALL

# Tout régénérer sans relancer PowerPoint (gain de temps si le cours n'a pas changé)
.\.venv\Scripts\python.exe build_release.py ALL --skip-pptx

# Régénérer uniquement tous les énoncés (+ VisionIndustrielle_Enonces.zip)
.\.venv\Scripts\python.exe build_release.py ALL-E

# Régénérer uniquement toutes les corrections (+ mise à jour du zip complet)
.\.venv\Scripts\python.exe build_release.py ALL-C

# Régénérer un ou plusieurs TD précis (insensible à la casse)
.\.venv\Scripts\python.exe build_release.py TD1
.\.venv\Scripts\python.exe build_release.py TD1-C
.\.venv\Scripts\python.exe build_release.py TD2 TD2-C
.\.venv\Scripts\python.exe build_release.py TD4-C --no-zip

# Exporter uniquement les slides ou uniquement recréer les .zip
.\.venv\Scripts\python.exe build_release.py COURS
.\.venv\Scripts\python.exe build_release.py ZIP

# Reconstruire intégralement release/ de zéro
.\.venv\Scripts\python.exe build_release.py ALL --clean
```

### Tableau complet des cibles

| Cible | Catégorie | Description |
|---|---|---|
| `help` | Aide | Affiche l'aide complète, toutes les cibles et des exemples |
| `COURS` | Énoncé | Exporte `cours/Vision industrielle.pptx` en PDF |
| `INSTALL` | Énoncé | Génère `installation_venv_opencv.html` et copie `install_venv_TD4.ps1` |
| `TD1` / `TD1-C` | Énoncé / Correction | TD1 — Caméra linéaire & QR Codes |
| `TD2` / `TD2-C` | Énoncé / Correction | TD2 — Objectifs des caméras |
| `TD3` / `TD3-C` | Énoncé / Correction | TD3 — Contrôle qualité d'une gourde décorée |
| `TD4` / `TD4-C` | Énoncé / Correction | TD4 — Traitement d'image avec OpenCV (+ `images/`) |
| `TD5` / `TD5-C` | Énoncé / Correction | TD5 — Analyse vidéo par soustraction de fond |
| `TP` *(alias `ASYRIL`)* | Énoncé | TP Asyril EYE+ (PDF avec captures) |
| `EVAL1` / `EVAL1-C` | Éval | Sujet 1 (PDF) / Correction 1 (`.py`, `.ipynb`, `.html`) |
| `EVAL2` / `EVAL2-C` | Éval | Sujet 2 (PDF) / Correction 2 (`.py`, `.ipynb`, `.html`) |
| `EVAL` / `EVAL-C` / `EVAL-ALL` | Groupe | Énoncés, corrections ou tout le dossier `release/Evaluations/` (jamais inclus dans `ALL`) |
| `ALL` | Groupe | Tout générer pour le cours et les TD (`ALL-E` + `ALL-C`, hors évaluations) |
| `ALL-E` *(alias `ENONCES`)* | Groupe | Tous les énoncés uniquement |
| `ALL-C` *(alias `CORRECTIONS`)* | Groupe | Toutes les corrections uniquement |
| `ZIP` | Archive | Recrée uniquement les archives `.zip` à partir de `release/` |

### Options

| Option | Effet |
|---|---|
| `--list` | Liste toutes les cibles et alias disponibles |
| `--skip-pptx` | Conserve `release/1_Enonces/Cours/Vision industrielle.pdf` sans relancer PowerPoint |
| `--no-zip` | Ne reconstruit pas les archives `.zip` (mode édition rapide) |
| `--clean` | Supprime intégralement `release/` avant de générer |

---

## 4. Workflow de diffusion aux étudiants (`release/`)

1. **En début de module** : distribuer `release/VisionIndustrielle_Enonces.zip` (ou le contenu de `release/1_Enonces/`).
   - Contient le cours PDF, le guide et script d'installation, les énoncés PDF des TD1–TD5 et du TP Asyril EYE+, les squelettes de code (TD4, TD5) et les images du TD4.
2. **Séance par séance** *(optionnel)* : diffuser le dossier correspondant dans `release/2_Corrections/TDx/` (`.py`, `.ipynb` exécuté et `.html`).
3. **En fin de module** : distribuer `release/VisionIndustrielle_Enonces_et_Corrections.zip`.
   - Archive complète fusionnée par dossier (`Cours/`, `Installation/`, `TD1/`…`TD5/`, `TP_Asyril_EYE+/`), directement exécutable par les étudiants (y compris les corrections du TD4 qui trouvent `images/` dans le même dossier).

---

## 5. Modifier un cours ou un TD

- **Modifier les slides** : éditer `cours/Vision industrielle.pptx`, puis lancer `.\.venv\Scripts\python.exe build_release.py COURS`.
- **Modifier un énoncé** : éditer le fichier `.md` dans `TD/<TDx>/enonce/`, puis lancer `.\.venv\Scripts\python.exe build_release.py TDx`.
- **Modifier une correction** : éditer le fichier `_correction.py` (format `# %%` compatible VS Code) dans `TD/<TDx>/correction/`, puis lancer `.\.venv\Scripts\python.exe build_release.py TDx-C`.
- **Exécuter la correction du TD5 avec les sorties** : placer la vidéo source dans `TD/TD5_Analyse_Video/enonce/video/veh2.mp4` avant de lancer `build_release.py TD5-C`.
