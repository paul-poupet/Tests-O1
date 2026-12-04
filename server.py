"""Démonstrateur HTTP neutre, uniquement avec la bibliothèque standard Python."""
import json
import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


PAGE = """<!doctype html>
<html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tests-O1 — démonstrateur HTTP</title>
<style>
body{font:18px/1.5 system-ui;max-width:680px;margin:12vh auto;padding:24px}
button{font:inherit;padding:12px 18px;cursor:pointer}pre{white-space:pre-wrap}
</style>
<h1>Démonstrateur HTTP</h1>
<p>Le bouton interroge le serveur puis affiche sa réponse.</p>
<button id="check" type="button">Vérifier la connexion</button>
<pre id="result" role="status" aria-live="polite">En attente du test.</pre>
<script>
const button = document.querySelector('#check');
const result = document.querySelector('#result');
button.addEventListener('click', async () => {
  button.disabled = true;
  result.textContent = 'Vérification en cours…';
  try {
    const response = await fetch('/api/health', {cache: 'no-store'});
    if (!response.ok) throw new Error('Réponse HTTP ' + response.status);
    result.textContent = JSON.stringify(await response.json(), null, 2);
  } catch (error) {
    result.textContent = 'Échec de la connexion : ' + error.message;
  } finally {
    button.disabled = false;
  }
});
</script></html>
"""


def addition(query):
    values = parse_qs(query, keep_blank_values=True, max_num_fields=4)
    if set(values) != {"a", "b"} or any(len(v) != 1 for v in values.values()):
        raise ValueError("Deux paramètres uniques sont requis : a et b.")
    a, b = (float(values[key][0]) for key in ("a", "b"))
    total = a + b
    if not all(math.isfinite(value) for value in (a, b, total)):
        raise ValueError("Les nombres et leur somme doivent être finis.")
    return {"a": a, "b": b, "sum": total}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, payload, content_type="application/json; charset=utf-8"):
        text = payload if isinstance(payload, str) else json.dumps(payload, allow_nan=False)
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        try:
            route = urlsplit(self.path)
            if route.path == "/":
                self.send(200, PAGE, "text/html; charset=utf-8")
            elif route.path == "/api/health":
                self.send(200, {"status": "ok", "service": "tests-o1-demo"})
            elif route.path == "/api/add":
                self.send(200, addition(route.query))
            else:
                self.send(404, {"error": "Ressource inconnue."})
        except ValueError:
            self.send(400, {"error": "Fournir deux nombres finis avec a et b, une seule fois chacun."})

    def do_HEAD(self):
        self.do_GET()

    def log_message(self, format, *args):
        pass


def make_server(host="0.0.0.0", port=3000):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    try:
        port = int(os.environ.get("PORT", "3000"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise SystemExit("PORT doit être un entier entre 1 et 65535.")
    with make_server(port=port) as server:
        print("Serveur prêt sur 0.0.0.0:" + str(port), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
