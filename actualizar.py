import json, os, time, urllib.request

clave = os.environ["BALLDONTLIE_KEY"].strip()
base = "https://api.balldontlie.io/v1/games?seasons[]=2026&per_page=100"
equipos, cursor = {}, None

while True:
    url = base + (f"&cursor={cursor}" if cursor else "")
    pedido = urllib.request.Request(url, headers={"Authorization": clave})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        datos = json.load(r)
    for p in datos["data"]:
        if p["status"] != "Final":
            continue
        casa, visita = p["home_team"], p["visitor_team"]
        a, b = p["home_team_score"], p["visitor_team_score"]
        for yo, rival, local, pts, contra in (
            (casa, visita, 1, a, b), (visita, casa, 0, b, a)):
            equipos.setdefault(yo["full_name"], []).append(
                {"d": p["date"][:10], "r": rival["abbreviation"],
                 "l": local, "a": pts, "b": contra})
    cursor = datos.get("meta", {}).get("next_cursor")
    if not cursor:
        break
    time.sleep(13)  # el plan gratis permite 5 consultas por minuto

if not equipos:
    raise SystemExit("No llegaron partidos")
for lista in equipos.values():
    lista.sort(key=lambda x: x["d"])
with open("datos.json", "w") as f:
    json.dump(equipos, f)
print("Equipos:", len(equipos))
