from base_donnees import connexion

conn = connexion()
print("=== JOURNAL D'AUDIT ===")
for l in conn.execute("SELECT * FROM journal_audit ORDER BY id"):
    print(f"[{l['horodatage']}] {l['agent']} | {l['action']} | {l['details']} | {l['decision_humaine'] or '-'}")

print("\n=== RELANCES ENREGISTRÉES ===")
for l in conn.execute("SELECT r.*, c.nom FROM relances r JOIN clients c ON c.id = r.client_id"):
    print(f"- {l['date_relance']} -> {l['nom']}\n{l['message']}\n")
conn.close()