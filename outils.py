import json
from datetime import date

from base_donnees import connexion

NOM_AGENT = "Agent Recouvrement"


def journaliser(action, details, decision=None):
    conn = connexion()
    conn.execute(
        "INSERT INTO journal_audit (agent, action, details, decision_humaine) VALUES (?, ?, ?, ?)",
        (NOM_AGENT, action, details, decision),
    )
    conn.commit()
    conn.close()
def lister_factures_en_retard():
    conn = connexion()
    lignes = conn.execute("""
        SELECT f.numero, f.client_id, c.nom AS client, f.montant_dt, f.date_echeance,
               CAST(julianday('now') - julianday(f.date_echeance) AS INTEGER) AS jours_retard
        FROM factures f JOIN clients c ON c.id = f.client_id
        WHERE f.payee = 0 AND f.date_echeance < date('now')
        ORDER BY jours_retard DESC
    """).fetchall()
    conn.close()
    resultat = [dict(l) for l in lignes]
    journaliser("lister_factures_en_retard", f"{len(resultat)} facture(s) trouvée(s)")
    return resultat


def infos_client(client_id: int):
    conn = connexion()
    client = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    relances = conn.execute(
        "SELECT date_relance, message FROM relances WHERE client_id = ? ORDER BY date_relance",
        (client_id,),
    ).fetchall()
    conn.close()
    journaliser("infos_client", f"client_id={client_id}")
    if client is None:
        return {"erreur": f"Client {client_id} introuvable"}
    return {"client": dict(client), "relances_precedentes": [dict(r) for r in relances]}
def enregistrer_relance(client_id: int, message: str):
    print("\n" + "=" * 60)
    print(f"🔔 L'agent propose une relance pour le client {client_id} :\n")
    print(message)
    print("=" * 60)
    reponse = input("Valider cette relance ? (o = oui / n = non) : ").strip().lower()

    if reponse != "o":
        journaliser("enregistrer_relance", f"client_id={client_id}", "refusé")
        return {"statut": "refusé par l'utilisateur, ne pas réessayer pour ce client"}

    conn = connexion()
    conn.execute(
        "INSERT INTO relances (client_id, message, date_relance) VALUES (?, ?, ?)",
        (client_id, message, date.today().isoformat()),
    )
    conn.commit()
    conn.close()
    journaliser("enregistrer_relance", f"client_id={client_id}", "validé")
    return {"statut": "relance enregistrée"}
DESCRIPTION_OUTILS = [
    {
        "type": "function",
        "function": {
            "name": "lister_factures_en_retard",
            "description": "Liste les factures clients non payées dont la date d'échéance est dépassée, avec le nombre de jours de retard.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "infos_client",
            "description": "Donne les coordonnées d'un client et l'historique des relances déjà envoyées.",
            "parameters": {
                "type": "object",
                "properties": {"client_id": {"type": "integer", "description": "Identifiant du client"}},
                "required": ["client_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "enregistrer_relance",
            "description": "Enregistre une relance de paiement pour un client. Un humain doit la valider avant l'enregistrement.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_id": {"type": "integer"},
                    "message": {"type": "string", "description": "Texte complet du mail de relance, en français, poli et professionnel"},
                },
                "required": ["client_id", "message"],
            },
        },
    },
]
OUTILS = {
    "lister_factures_en_retard": lister_factures_en_retard,
    "infos_client": infos_client,
    "enregistrer_relance": enregistrer_relance,
}


def executer_outil(nom, arguments_json):
    fonction = OUTILS.get(nom)
    if fonction is None:
        return json.dumps({"erreur": f"outil inconnu : {nom}"})
    arguments = json.loads(arguments_json or "{}")
    resultat = fonction(**arguments)
    return json.dumps(resultat, ensure_ascii=False)
