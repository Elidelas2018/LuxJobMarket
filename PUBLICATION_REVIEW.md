# Revue avant publication publique / Public release review

## 🇫🇷 Français

Cette liste doit être clôturée avant de rendre le dépôt public.

### Éléments volontairement exclus

- `.venv/` : environnement Python local.
- `.idea/` : paramètres PyCharm.
- `automation/build/` et `automation/dist/` : artefacts de compilation.
- `automation/LuxJobMarket_Gateway.exe` : à publier dans une GitHub Release après validation.
- `data/raw/` : CSV ADEM et fichiers de diagnostic locaux.
- `powerbi/LuxJobMarket_Analytics_V0.pbix` : ancienne version non retenue dans la première publication.

### Vérifications requises

1. **Passerelle locale :** `local_gateway.py` contient des identifiants de flux Power Automate et des jetons de callback définis dans le code. Même si certaines valeurs semblent être des valeurs de démonstration, les remplacer par une configuration externe et vérifier les identifiants avant publication.
2. **Connexion SQL :** plusieurs scripts Python contiennent le serveur `ELIASCO`, le nom de base et/ou des paramètres de connexion construits dans le code. Externaliser ces paramètres et fournir un exemple sans secret.
3. **Chemins locaux :** rechercher les chemins absolus ou propres à une machine et les remplacer par des chemins configurables.
4. **Power BI :** inspecter le PBIX pour vérifier qu'il ne contient ni secrets, ni données confidentielles, ni informations personnelles, ni chemins locaux inutiles. Vérifier les connexions et les données intégrées.
5. **SQL :** vérifier les scripts de sécurité et de création d'utilisateurs afin d'écarter tout mot de passe réel ou paramètre propre à une machine.
6. **Données géographiques :** vérifier les conditions de réutilisation et conserver les attributions et licences requises.
7. **Licence :** choisir explicitement une licence avant la publication publique.
8. **Dépendances :** établir et tester un `requirements.txt` exact dans un environnement propre.

### Décision

Ne pas publier la passerelle, les exécutables, les données brutes ou les fichiers de configuration locale avant la clôture de cette revue.

---

## 🇬🇧 English

This checklist must be completed before the repository is made public.

### Intentionally excluded items

- `.venv/`: local Python virtual environment.
- `.idea/`: PyCharm workspace settings.
- `automation/build/` and `automation/dist/`: build artefacts.
- `automation/LuxJobMarket_Gateway.exe`: to be published in a GitHub Release after validation.
- `data/raw/`: ADEM CSV source file and local diagnostic files.
- `powerbi/LuxJobMarket_Analytics_V0.pbix`: previous version, not selected for the initial publication.

### Required checks

1. **Local gateway:** `local_gateway.py` contains Power Automate flow identifiers and callback tokens defined in source code. Even if some values appear to be demonstration values, replace them with external configuration and verify all identifiers before publication.
2. **SQL connection:** several Python scripts contain the `ELIASCO` server name, database name, and/or connection settings directly in code. Externalise these settings and provide a sample configuration without secrets.
3. **Local paths:** search for absolute or machine-specific paths and replace them with configurable paths.
4. **Power BI:** inspect the PBIX file to ensure it contains no secrets, confidential data, personal information, or unnecessary local paths. Review its connections and embedded data.
5. **SQL:** review security and user-creation scripts to ensure they contain no real passwords or machine-specific settings.
6. **Geographic data:** verify reuse terms and retain any required attributions and licence notices.
7. **Licence:** explicitly select a licence before public release.
8. **Dependencies:** create and test an accurate `requirements.txt` in a clean environment.

### Release decision

Do not publish the gateway, executables, raw data, or local configuration files until this review is complete.
