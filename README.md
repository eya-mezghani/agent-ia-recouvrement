# Agent IA de Recouvrement — mini-projet

Un agent IA qui analyse les factures clients d'un ERP simulé, détecte les impayés
et **prépare des relances que l'humain valide avant enregistrement**.
Chaque action est tracée dans un **journal d'audit**.

> Prototype réalisé pour préparer le sujet PFE « Agents IA intégrés à Business Central ».
> Ici l'ERP est simulé par SQLite ; dans le projet réel, les outils appelleraient l'API REST/OData de Business Central.

## Architecture

```
 Utilisateur ──► agent.py (boucle de l'agent) ──► LLM (Gemini)
                       │        ▲                        │
                       │        └── résultat de l'outil ◄┘ "appelle l'outil X"
                       ▼
                  outils.py
     ┌──────────────────────┬──────────────────┬────────────────────────────┐
     │ lister_factures_en_  │ infos_client     │ enregistrer_relance        │
     │ retard  (lecture)    │ (lecture)        │ (écriture → VALIDATION     │
     │                      │                  │  HUMAINE obligatoire)      │
     └──────────────────────┴──────────────────┴────────────────────────────┘
                       ▼
             erp_simule.db (SQLite) : clients, factures, relances, journal_audit
```

| Fichier | Rôle |
|---|---|
| `base_donnees.py` | Crée la base simulée (4 clients, 6 factures) |
| `outils.py` | Les fonctions que l'agent peut appeler + leur description pour le LLM |
| `agent.py` | La boucle de l'agent (LLM ↔ outils) |
| `voir_journal.py` | Affiche le journal d'audit et les relances |
| `test_connexion.py` | Crée le `.env` et teste la connexion au LLM |

## Lancer le projet

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```
2. Créer une clé API gratuite Gemini sur https://aistudio.google.com (menu *API Keys*).
3. Lancer `python test_connexion.py` : il demande la clé, crée le fichier `.env` (ignoré par Git) et teste la connexion.
4. Créer la base puis lancer l'agent :
```bash
python base_donnees.py
```
```bash
python agent.py
```
Exemple de demande : `Fais le point sur les impayés et prépare les relances.`

5. Voir le journal d'audit :
```bash
python voir_journal.py
```

> Le modèle (`gemini-3.5-flash-lite`) et l'adresse de l'API sont définis en haut de `agent.py`.
> L'API étant compatible OpenAI, on peut passer à un autre fournisseur (Groq, Ollama en local…) en changeant ces deux lignes.

## Concepts illustrés

- **LLM** : modèle qui prédit du texte ; il ne connaît pas les données de l'entreprise.
- **Function calling** : on décrit des fonctions au LLM ; il demande à les appeler, notre code les exécute.
- **Agent** : boucle *raisonner → agir (outil) → observer le résultat → recommencer* jusqu'au but.
- **Human-in-the-loop** : toute écriture dans l'ERP est validée par un humain.
- **Journal d'audit** : traçabilité de chaque action de l'agent.

## Évolutions prévues

- Remplacer SQLite par l'**API OData de Business Central** (clients, écritures client).
- Exposer les outils via un **serveur MCP**, réutilisable par plusieurs agents.
- Orchestrer plusieurs agents (Recouvrement, Achats, Comptabilité) avec **LangGraph**.
- Droits par agent (un agent ne voit que les outils de son métier).
