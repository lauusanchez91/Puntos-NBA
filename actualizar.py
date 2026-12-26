import json, os, time, urllib.request
from datetime import datetime, timedelta, timezone

clave = os.environ["BALLDONTLIE_KEY"].strip()
base = "https://api.balldontlie.io/v1/games?seasons[]=2026&per_page=100"
ayer = (datetime.now(timezone.utc) - timedelta(days=1)).date().isoformat()
equipos, pendientes, cursor = {}, [], None

while True:
    url = base + (f"&cursor={cursor}" if cursor else "")
    pedido = urllib.request.Request(url, headers={"Authorization": clave})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        datos = json.load(r)
    for p in datos["data"]:
        casa, visita = p["home_team"], p["visitor_team"]
        a, b, d = p["home_team_score"], p["visitor_team_score"], p["date"][:10]
        lados = ((casa, visita, 1, a, b), (visita, casa, 0, b, a))
        for yo, rival, local, pts, contra in lados:
            x = {"d": d, "r": rival["abbreviation"], "l": local}
            if p["status"] == "Final":
                x.update(a=pts, b=contra)
                equipos.setdefault(yo["full_name"], []).append(x)
            elif not a and not b and d >= ayer:
                pendientes.append((d, yo["full_name"], x))
    cursor = datos.get("meta", {}).get("next_cursor")
    if not cursor:
        break
    time.sleep(13)

if not equipos:
    raise SystemExit("No llegaron partidos")
for lista in equipos.values():
    lista.sort(key=lambda x: x["d"])
proximos = {}
for d, equipo, x in sorted(pendientes, key=lambda t: t[0]):
    proximos.setdefault(equipo, x)
with open("datos.json", "w") as f:
    json.dump(equipos, f)
with open("proximos.json", "w") as f:
    json.dump(proximos, f)
