"""test_connexion.py — Teste la connexion au LLM Gemini."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

# Le modèle et l'adresse sont écrits ici, directement dans le code
MODELE = "gemini-3.5-flash-lite"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

# La clé est lue dans le fichier .env (créé automatiquement s'il n'existe pas)
fichier_env = Path(__file__).parent / ".env"
load_dotenv(fichier_env, override=True)
cle = (os.getenv("API_KEY") or "").strip()

# Tant que la clé est vide, on la redemande
while len(cle) < 20:
    cle = input("Colle ta clé Gemini ici puis appuie sur Entrée : ").strip().strip('"')
    if len(cle) < 20:
        print("⚠️ Clé vide ou trop courte, recommence (copie-la depuis aistudio.google.com).")

fichier_env.write_text(f"API_KEY={cle}\n", encoding="utf-8")

print("MODELE utilisé :", MODELE)
print("Clé :", cle[:4], "... longueur", len(cle))

client = OpenAI(base_url=BASE_URL, api_key=cle)

# Test 1 : une simple question
try:
    r = client.chat.completions.create(model=MODELE, messages=[{"role": "user", "content": "Dis bonjour"}])
    print("\n✅ Test 1 OK :", r.choices[0].message.content)
except APIStatusError as e:
    print("\n❌ Test 1 échoué :", e.status_code, e.response.text)

# Test 2 : avec les outils de l'agent
from outils import DESCRIPTION_OUTILS
try:
    r = client.chat.completions.create(
        model=MODELE,
        messages=[{"role": "user", "content": "Liste les factures en retard"}],
        tools=DESCRIPTION_OUTILS,
    )
    print("\n✅ Test 2 OK :", r.choices[0].message.tool_calls)
except APIStatusError as e:
    print("\n❌ Test 2 échoué :", e.status_code, e.response.text)