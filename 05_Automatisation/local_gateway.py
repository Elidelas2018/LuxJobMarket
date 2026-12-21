import os
import secrets
import threading
import webbrowser

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


# ============================================================
# LUXJOBMARKET GATEWAY CONFIGURATION
# ============================================================

HOST = "127.0.0.1"
PORT = int(os.getenv("LUXJOBMARKET_GATEWAY_PORT", "8765"))

# Power Automate Desktop flow launch URIs.
# Configure these values in the Windows environment; never commit real
# environment/workflow identifiers or local configuration into the repo.
ETL_FLOW_URL = os.getenv("LUXJOBMARKET_ETL_FLOW_URL", "").strip()
ADEM_FLOW_URL = os.getenv("LUXJOBMARKET_ADEM_FLOW_URL", "").strip()

LOCAL_ORIGIN = f"http://{HOST}:{PORT}"

# A fresh browser confirmation token is generated at each gateway startup.
CONFIRMATION_TOKEN = secrets.token_urlsafe(32)

# Callback tokens must be configured in Windows and match the values
# configured in the corresponding Power Automate Desktop flows.
ETL_CALLBACK_TOKEN = os.getenv("LUXJOBMARKET_ETL_CALLBACK_TOKEN", "").strip()
ADEM_CALLBACK_TOKEN = os.getenv("LUXJOBMARKET_ADEM_CALLBACK_TOKEN", "").strip()


def validate_configuration():
    """Fail fast when required local configuration is missing."""
    missing = []

    if not ETL_FLOW_URL:
        missing.append("LUXJOBMARKET_ETL_FLOW_URL")
    if not ADEM_FLOW_URL:
        missing.append("LUXJOBMARKET_ADEM_FLOW_URL")
    if not ETL_CALLBACK_TOKEN:
        missing.append("LUXJOBMARKET_ETL_CALLBACK_TOKEN")
    if not ADEM_CALLBACK_TOKEN:
        missing.append("LUXJOBMARKET_ADEM_CALLBACK_TOKEN")

    if missing:
        raise RuntimeError(
            "Configuration manquante : "
            + ", ".join(missing)
            + ". Consultez 05_Automatisation/README_Automatisation.md."
        )

    for name, value in (
        ("LUXJOBMARKET_ETL_FLOW_URL", ETL_FLOW_URL),
        ("LUXJOBMARKET_ADEM_FLOW_URL", ADEM_FLOW_URL),
    ):
        if not value.startswith("ms-powerautomate:/"):
            raise RuntimeError(
                f"{name} doit être une URI Power Automate Desktop "
                "commençant par 'ms-powerautomate:/'."
            )


# ============================================================
# INDEPENDENT STATES AND LOCKS
# ============================================================

state_lock = threading.Lock()
etl_running = False
adem_check_running = False


# ============================================================
# GENERIC CONFIRMATION PAGE
# ============================================================

def confirmation_page(title, description, action, button, message=""):
    return f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>LuxJobMarket - Centre de commandes</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f3f5fa;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
            }}
            .card {{
                background: white;
                padding: 35px;
                border-radius: 12px;
                width: 420px;
                max-width: 85%;
                text-align: center;
                box-shadow: 0 4px 20px #0002;
            }}
            h2 {{ color: #182b8c; }}
            p {{ color: #555; line-height: 1.6; }}
            button {{
                background: #d9434e;
                color: white;
                border: 0;
                padding: 14px 25px;
                border-radius: 7px;
                font-weight: bold;
                cursor: pointer;
            }}
            .notice {{ color: #777; font-size: 12px; }}
            .message {{ color: #182b8c; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>LuxJobMarket</h2>
            <h3>{title}</h3>
            <p>{description}</p>
            <p class="notice">
                Le traitement sera exécuté sur cet ordinateur
                par Power Automate Desktop.
            </p>
            <form method="POST" action="{action}">
                <input type="hidden" name="token"
                       value="{CONFIRMATION_TOKEN}">
                <button type="submit">{button}</button>
            </form>
            <p class="message">{message}</p>
        </div>
    </body>
    </html>
    """


# ============================================================
# LOCAL HTTP SERVER
# ============================================================

class GatewayHandler(BaseHTTPRequestHandler):

    def send_html(self, content, status=200):
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def is_local_request(self):
        return (
            self.client_address[0] in ("127.0.0.1", "::1")
            and self.headers.get("Host") == f"{HOST}:{PORT}"
        )

    def read_form(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return {}

        if length < 0 or length > 2048:
            return {}

        body = self.rfile.read(length).decode("utf-8", errors="replace")
        from urllib.parse import parse_qs
        return parse_qs(body)

    def do_GET(self):
        if not self.is_local_request():
            self.send_error(403, "Acces refuse")
            return

        path = urlparse(self.path).path

        with state_lock:
            if path == "/run-etl":
                running = etl_running
                title = "Lancement de l'ingestion ETL"
                description = (
                    "Un traitement ETL est déjà en cours."
                    if running else
                    "Vous êtes sur le point de lancer le traitement "
                    "d'ingestion des données ADEM."
                )
                self.send_html(
                    confirmation_page(
                        title, description, "/confirm-etl",
                        "Confirmer le lancement ETL"
                    ),
                    status=409 if running else 200
                )
                return

            if path == "/run-adem-check":
                running = adem_check_running
                title = "Surveillance des publications ADEM"
                description = (
                    "Une surveillance ADEM est déjà en cours."
                    if running else
                    "Vous êtes sur le point de vérifier les nouvelles "
                    "publications sur le portail Open Data Luxembourg."
                )
                self.send_html(
                    confirmation_page(
                        title, description, "/confirm-adem-check",
                        "Confirmer la surveillance ADEM"
                    ),
                    status=409 if running else 200
                )
                return

        self.send_error(404, "Page introuvable")

    def do_POST(self):
        global etl_running, adem_check_running

        if not self.is_local_request():
            self.send_error(403, "Acces refuse")
            return

        path = urlparse(self.path).path

        if path in ("/confirm-etl", "/confirm-adem-check"):
            if self.headers.get("Origin") != LOCAL_ORIGIN:
                self.send_error(403, "Origine refusee")
                return

            form = self.read_form()
            submitted_token = form.get("token", [""])[0]
            if not secrets.compare_digest(submitted_token, CONFIRMATION_TOKEN):
                self.send_error(403, "Confirmation invalide")
                return

            is_etl = path == "/confirm-etl"
            with state_lock:
                if is_etl and etl_running:
                    self.send_error(409, "ETL deja en cours")
                    return
                if not is_etl and adem_check_running:
                    self.send_error(409, "Surveillance ADEM deja en cours")
                    return

                if is_etl:
                    etl_running = True
                    flow_url = ETL_FLOW_URL
                else:
                    adem_check_running = True
                    flow_url = ADEM_FLOW_URL

            opened = webbrowser.open(flow_url)
            if not opened:
                with state_lock:
                    if is_etl:
                        etl_running = False
                    else:
                        adem_check_running = False
                self.send_error(
                    500, "Impossible d'ouvrir Power Automate Desktop"
                )
                return

            if is_etl:
                title = "Lancement de l'ingestion ETL"
                description = "Demande transmise à Power Automate Desktop."
                button = "Demande ETL transmise"
            else:
                title = "Surveillance des publications ADEM"
                description = "Demande transmise à Power Automate Desktop."
                button = "Demande ADEM transmise"

            self.send_html(
                confirmation_page(
                    title, description, path, button,
                    "Confirmez dans Windows si cela vous est demandé."
                )
            )
            return

        if path == "/etl-complete":
            submitted_token = self.headers.get("X-LuxJobMarket-Token", "")
            if not secrets.compare_digest(submitted_token, ETL_CALLBACK_TOKEN):
                self.send_error(403, "Jeton ETL invalide")
                return

            with state_lock:
                etl_running = False

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b"ETL termine. Verrou libere.")
            return

        if path == "/adem-check-complete":
            submitted_token = self.headers.get("X-LuxJobMarket-Token", "")
            if not secrets.compare_digest(submitted_token, ADEM_CALLBACK_TOKEN):
                self.send_error(403, "Jeton ADEM invalide")
                return

            with state_lock:
                adem_check_running = False

            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b"Surveillance ADEM terminee. Verrou libere.")
            return

        self.send_error(404, "Page introuvable")

    def log_message(self, format, *args):
        print(f"[LuxJobMarket Gateway] {args[0]}")


# ============================================================
# STARTUP
# ============================================================

if __name__ == "__main__":
    validate_configuration()

    print("LuxJobMarket - Passerelle locale")
    print(f"Adresse : http://{HOST}:{PORT}")
    print("Verrou ETL independant : actif")
    print("Verrou surveillance ADEM independant : actif")
    print("En attente des demandes...")

    server = ThreadingHTTPServer((HOST, PORT), GatewayHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt de la passerelle.")
    finally:
        server.server_close()
