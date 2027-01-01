"""One real HTTP listener and two fixed local targets, for the port-routing lesson."""
import argparse
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import socket
import socketserver
import sys
import threading
import uuid

HOST = "127.0.0.1"
APP, UNUSED, SERVICE = 8080, 8081, 80
BODY = b"coral"
ROUTE = "/color"


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != ROUTE:
            self.send_error(404)
            return
        self.server.paths.append(self.path)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(BODY)))
        self.end_headers()
        self.wfile.write(BODY)

    def log_message(self, *args):
        pass


class _HTTP(HTTPServer):
    # Avoid HTTPServer.server_bind's reverse DNS lookup.
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.paths = []

    def get_request(self):
        conn, peer = super().get_request()
        conn.settimeout(2)
        return conn, peer


def _get(target):
    if type(target) is not int or target not in (APP, UNUSED):
        raise ValueError("Only the two fixed local targets are allowed")
    client = http.client.HTTPConnection(HOST, target, timeout=2)
    try:
        try:
            client.connect()
        except ConnectionRefusedError:
            return "REFUSED"
        client.request("GET", ROUTE)
        with client.getresponse() as response:
            if response.status != 200 or response.read(64) != BODY:
                raise RuntimeError("Unexpected local response")
            return "HTTP 200  coral"
    finally:
        client.close()


def observe(target, listener):
    """Only these synthetic inputs are supported. Missing evidence never makes a call."""
    if type(target) is not int or target not in (APP, UNUSED):
        raise ValueError("Target outside the lab")
    if listener is None:
        return {"target": target, "listener": None, "attempted": False, "result": "HOLD"}
    if type(listener) is not int or listener != APP:
        raise ValueError("Unexpected listener evidence")
    return {"target": target, "listener": listener, "attempted": True, "result": _get(target)}


def run():
    # Own both ports before any connection. The unused one is bound but never listens.
    # An occupied port ends the run without querying another process.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as guard:
        guard.bind((HOST, UNUSED))
        with _HTTP((HOST, APP), _Handler) as server:
            listener = server.socket.getsockname()[1]
            thread = threading.Thread(target=server.serve_forever, args=(.025,), daemon=True)
            thread.start()
            try:
                wrong = observe(UNUSED, listener)
                fixed = observe(APP, listener)
                hold = observe(APP, None)
            finally:
                server.shutdown()
                thread.join(timeout=3)
            if thread.is_alive() or server.paths != [ROUTE]:
                raise RuntimeError("Expected exactly one completed GET at the server")
    cases = [wrong, fixed, hold]
    if [c["result"] for c in cases] != ["REFUSED", "HTTP 200  coral", "HOLD"]:
        raise RuntimeError("Outcomes differ from the lesson")
    return {
        "scope": "loopback-only, direct TCP targets, modeled Service port",
        "service_port": SERVICE, "listener": listener, "served_paths": server.paths,
        "cases": cases,
        "lines": [f"APP {HOST}:{listener}"] + [
            f"{SERVICE} -> {case['target']}  {case['result']}" for case in cases[:2]
        ] + ["NO LISTENER EVIDENCE  " + hold["result"]]
    }


# Optional offline manifest export. These strings are written, never evaluated by this CLI.
_SERVER = """from http.server import BaseHTTPRequestHandler, HTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/color':
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Length', '5')
        self.end_headers()
        self.wfile.write(b'coral')
HTTPServer(('', 8080), Handler).serve_forever()
"""
_CLIENT = """import http.client, time
for _ in range(120):
    client = http.client.HTTPConnection('checkout', 80, timeout=2)
    try:
        client.request('GET', '/color')
        with client.getresponse() as r:
            print('HTTP', r.status, r.read(64))
    except (OSError, http.client.HTTPException) as exc:
        print(type(exc).__name__)
    finally:
        client.close()
    time.sleep(3)
"""


def manifests(dest):
    """Write JSON resources to a fresh directory only. No cluster client is used."""
    dest = Path(dest)
    dest.mkdir(exist_ok=False)
    ns = "studio-port-" + uuid.uuid4().hex[:12]
    def pod(name, source):
        container = {
            "name": name, "image": "mag-kubernetes-youtube:2027",
            "imagePullPolicy": "Never", "command": ["python", "-I", "-B", "-u", "-c", source],
            "resources": {"requests": {"cpu": "10m", "memory": "32Mi"},
                          "limits": {"cpu": "250m", "memory": "128Mi"}},
            "securityContext": {"readOnlyRootFilesystem": True, "allowPrivilegeEscalation": False,
                                "capabilities": {"drop": ["ALL"]}}
        }
        if name == "app":
            container["ports"] = [{"name": "http", "containerPort": APP}]
            container["readinessProbe"] = {"httpGet": {"path": ROUTE, "port": APP},
                                           "periodSeconds": 3, "timeoutSeconds": 2}
        return {
            "apiVersion": "v1", "kind": "Pod",
            "metadata": {"name": name, "namespace": ns, "labels": {"role": name}},
            "spec": {"automountServiceAccountToken": False, "enableServiceLinks": False,
                     "activeDeadlineSeconds": 600, "restartPolicy": "Never",
                     "securityContext": {"runAsNonRoot": True, "runAsUser": 65532,
                                         "seccompProfile": {"type": "RuntimeDefault"}},
                     "containers": [container]}
        }
    def svc(target):
        return {
            "apiVersion": "v1", "kind": "Service",
            "metadata": {"name": "checkout", "namespace": ns},
            "spec": {"selector": {"role": "app"}, "type": "ClusterIP",
                     "ports": [{"name": "http", "protocol": "TCP",
                                "port": SERVICE, "targetPort": target}]}
        }
    files = {
        "01-namespace": {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": ns}},
        "02-app": pod("app", _SERVER), "03-wrong": svc(UNUSED),
        "04-client": pod("client", _CLIENT), "05-corrected": svc(APP)
    }
    for name, resource in files.items():
        with (dest / (name + ".json")).open("x", encoding="utf-8") as handle:
            json.dump(resource, handle, indent=2)
            handle.write("\n")
    return ns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="print the measured local results as JSON")
    mode.add_argument("--manifests", type=Path, help="write example Kubernetes resources into a new directory only")
    opt = parser.parse_args()
    try:
        if opt.manifests is not None:
            print("Created five local files for", manifests(opt.manifests))
        else:
            report = run()
            print(json.dumps(report, sort_keys=True) if opt.json else "\n".join(report["lines"]))
    except (OSError, RuntimeError, http.client.HTTPException) as exc:
        sys.exit("HOLD " + type(exc).__name__ + ". Check the output path or isolated lab ports.")


if __name__ == "__main__":
    main()
