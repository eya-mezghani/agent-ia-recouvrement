"""
agent.py — L'agent IA de recouvrement.

LA BOUCLE D'UN AGENT :
  1. On envoie au LLM : les instructions + la demande + la liste des outils.
  2. Le LLM répond soit par un texte final, soit par "je veux appeler l'outil X".
  3. Si c'est un appel d'outil : notre code l'exécute et renvoie le résultat au LLM.
  4. On recommence jusqu'à ce que le LLM donne sa réponse finale.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from outils import DESCRIPTION_OUTILS, executer_outil

# --- Choix du LLM ---
MODELE = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

# La clé est lue dans le fichier .env (jamais écrite dans le code)
load_dotenv(Path(__file__).parent / ".env", override=True)
CLE_API = (os.getenv("API_KEY") or "").strip()
if not CLE_API:
    raise SystemExit("❌ Clé API manquante : lance d'abord test_connexion.py pour créer le fichier .env")

client = OpenAI(base_url=BASE_URL, api_key=CLE_API)

INSTRUCTIONS = """Tu es l'Agent Recouvrement d'un atelier automobile en Tunisie.
Ta mission : identifier les factures clients en retard et préparer des relances.
Règles :
- Utilise toujours les outils pour obtenir les données, n'invente jamais un chiffre.
- Regroupe les factures par client : une seule relance par client.
- Adapte le ton : courtois si retard < 30 jours, plus ferme si retard >= 30 jours.
- Les montants sont en dinars tunisiens (DT).
- Termine par un court résumé : clients relancés, montant total en retard."""

MAX_ETAPES = 15  # sécurité : évite une boucle infinie


def lancer_agent(demande):
    messages = [
        {"role": "system", "content": INSTRUCTIONS},
        {"role": "user", "content": demande},
    ]

    for _ in range(MAX_ETAPES):
        reponse = client.chat.completions.create(
            model=MODELE,
            messages=messages,
            tools=DESCRIPTION_OUTILS,
        )
        message = reponse.choices[0].message
        # Mémoire de l'agent. model_dump garde aussi les infos techniques que Gemini doit recevoir en retour.
        messages.append(message.model_dump(exclude_none=True))

        # Cas 1 : pas d'appel d'outil -> réponse finale
        if not message.tool_calls:
            return message.content

        # Cas 2 : le LLM veut utiliser un ou plusieurs outils
        for appel in message.tool_calls:
            print(f"🔧 L'agent appelle : {appel.function.name}({appel.function.arguments})")
            resultat = executer_outil(appel.function.name, appel.function.arguments)
            messages.append({
                "role": "tool",
                "tool_call_id": appel.id,
                "content": resultat,
            })

    return "Arrêt : nombre maximal d'étapes atteint."


if __name__ == "__main__":
    print("Agent Recouvrement — tapez votre demande (ou 'quitter').")
    print("Exemple : Fais le point sur les impayés et prépare les relances.\n")
    while True:
        demande = input("Vous > ").strip()
        if demande.lower() in ("quitter", "exit", "q"):
            break
        if demande:
            print("\n🤖 Agent >", lancer_agent(demande), "\n")