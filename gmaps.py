#!/usr/bin/env python3
"""
gmaps.py - busca leads no Google Maps usando a API local oficial do app
Google Maps Extractor (Omkar Cloud / Botasaurus Desktop), rodando no computador do Alfred (box).

Uso:
  python3 gmaps.py "pizzaria em Canoas RS" [--max 20] [--saida leads.csv] [--modo rapido|detalhado] [--emails] [--json]

Só usa a API documentada do app (http://127.0.0.1:8765/):
  POST /tasks/create-task-async   cria a tarefa
  GET  /tasks/<id>                confere o status
  POST /tasks/<id>/download       baixa o resultado (csv)
Dados só para prospecção da Zenith Solutions. Nunca misturar com a Mega Caminhões.
"""
import argparse, csv, json, os, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

BASE_DIR = "/workspace/ferramentas/google-maps-extractor-app"
APP_BIN = os.path.join(BASE_DIR, "x", "opt", "Google Maps Extractor", "googlemapsextractor")
APP_HOME = os.path.join(BASE_DIR, "home")
APP_LOG = os.path.join(BASE_DIR, "app.log")
PORT = int(os.environ.get("GMAPS_PORT", "8765"))
API = f"http://127.0.0.1:{PORT}"


def req(method, path, payload=None, timeout=60):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(API + path, data=data, method=method,
                               headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.read()


def healthy():
    try:
        return json.loads(req("GET", "/health", timeout=5)).get("status") == "ok"
    except Exception:
        return False


def ensure_app():
    if healthy():
        return
    if not os.path.exists(APP_BIN):
        sys.exit(f"App não encontrado em {APP_BIN}. Veja USO.md para reinstalar.")
    os.makedirs(APP_HOME, exist_ok=True)
    env = dict(os.environ, HOME=APP_HOME)
    if not env.get("DISPLAY"):
        env["DISPLAY"] = ":1"
    log = open(APP_LOG, "ab")
    subprocess.Popen([APP_BIN, "--only-start-api", "--port", str(PORT), "--no-sandbox"],
                     cwd=os.path.dirname(APP_BIN), env=env, stdout=log, stderr=log,
                     stdin=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        time.sleep(1)
        if healthy():
            print("App iniciado em modo API na porta", PORT, file=sys.stderr)
            return
    sys.exit(f"O app não respondeu em /health depois de 60s. Veja {APP_LOG}.")


def main():
    ap = argparse.ArgumentParser(description="Busca leads no Google Maps (Google Maps Extractor, API local).")
    ap.add_argument("consulta", nargs="+", help='ex.: "pizzaria em Canoas RS"')
    ap.add_argument("--max", type=int, default=20, help="máximo de resultados por busca (padrão 20)")
    ap.add_argument("--saida", default=None, help="arquivo CSV de saída")
    ap.add_argument("--modo", choices=["rapido", "detalhado"], default="rapido")
    ap.add_argument("--emails", action="store_true",
                    help="também procura e-mails/redes sociais nos sites (recurso grátis do app, mais lento)")
    ap.add_argument("--idioma", default="pt")
    ap.add_argument("--json", action="store_true", help="salva também um .json")
    ap.add_argument("--tempo-limite", type=int, default=900, help="segundos máximos de espera")
    a = ap.parse_args()

    consulta = " ".join(a.consulta).strip()
    slug = "".join(c if c.isalnum() else "-" for c in consulta.lower()).strip("-")
    saida = a.saida or f"google-maps-{slug}.csv"

    ensure_app()

    link = "https://www.google.com/maps/search/" + urllib.parse.quote_plus(consulta)
    data = {
        "business_types": [consulta],
        "search_method": "links",
        "search_links": [link],
        "countries": [], "states": [], "cities": [],
        "extraction_method": "fastest" if a.modo == "rapido" else "detailed",
        "max_results": a.max,
        "enable_website_contacts": bool(a.emails),
        "enable_reviews_extraction": False,
        "enable_photos_extraction": False,
        "lang": a.idioma,
    }
    created = json.loads(req("POST", "/tasks/create-task-async",
                             {"data": data, "scraper_name": "google_maps_scraper"}))
    tasks = created if isinstance(created, list) else [created]
    parent = next((t for t in tasks if t.get("is_all_task")), tasks[0])
    tid = parent["id"]
    print(f"Tarefa {tid} criada para: {consulta}", file=sys.stderr)

    t0 = time.time()
    while True:
        st = json.loads(req("GET", f"/tasks/{tid}"))
        status = st.get("status")
        if status == "completed":
            break
        if status in ("failed", "aborted"):
            sys.exit(f"Tarefa {tid} terminou com status '{status}'.")
        if time.time() - t0 > a.tempo_limite:
            sys.exit(f"Tempo esgotado esperando a tarefa {tid} (status {status}).")
        time.sleep(5)

    body = req("POST", f"/tasks/{tid}/download", {"format": "csv", "convert_to_english": False}, timeout=120)
    with open(saida, "wb") as f:
        f.write(body)
    with open(saida, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if a.json:
        res = json.loads(req("POST", f"/tasks/{tid}/results", {}))
        with open(os.path.splitext(saida)[0] + ".json", "w", encoding="utf-8") as f:
            json.dump(res.get("results", res), f, ensure_ascii=False, indent=2)

    print(f"{len(rows)} resultados salvos em {saida}")
    for r in rows[:10]:
        print(" -", " | ".join(str(r.get(k) or "") for k in ("name", "phone", "website", "rating")))


if __name__ == "__main__":
    main()
