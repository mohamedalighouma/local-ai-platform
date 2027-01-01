# One digit breaks checkout
**Mohamed Ali Ghouma | DevOps Engineer**  
Kubernetes Services · Python · Local experiment

## The question

Clients call port 80. The application serves coral on 8080. The Service sends traffic to 8081. Which number would you change, and what would you measure first?

Before running the experiment, predict the response for each target. Then cover the listener column. Would you still propose a change?

| Client port | Target | Observed app listener | Prediction |
|---|---|---|---|
| 80 | 8081 | 8080 | _____ |
| 80 | 8080 | 8080 | _____ |
| 80 | 8080 | unknown | _____ |

## Run the experiment

From the extracted studio folder, use a private Linux container with the existing studio image. The following PowerShell command uses only the local Docker image. It makes the source folder read-only, leaves ports unpublished and isolates networking.

```powershell
docker run --rm --pull=never --network none --read-only --memory=256m --cpus=1 --tmpfs /tmp:rw,size=16m -v "${PWD}:/lab:ro" -w /lab --entrypoint python mag-kubernetes-youtube:2027 -I -B demo.py
```

Inside an isolated Python environment, the equivalent commands are below. The tests use temporary storage for the export.

```sh
python -B demo.py
python -B demo.py --json
python -B -m unittest -v test_demo
```

The example owns both local ports before it attempts a connection. A busy port stops the experiment. No customer data, model, cluster login or paid service is involved.

## Read the evidence

```text
APP 127.0.0.1:8080
80 -> 8081  REFUSED
80 -> 8080  HTTP 200  coral
NO LISTENER EVIDENCE  HOLD
```

- **8081** is reserved without listening. The connection is rejected before the app can receive an HTTP request.
- **8080** accepts a real local request. The script checks the status and the exact body. Look for one completed `/color` request in `served_paths`.
- **Unknown listener** triggers a teaching rule. The script skips the connection and asks for evidence. The JSON shows `attempted: false`. Kubernetes itself does not emit this HOLD.

The number 80 models the client-facing Service port. The script connects directly to the chosen local target. It runs no Service proxy, DNS test, Kubernetes networking or readiness controller. A real failure might time out or reach a different process. Confirm the selected Pod, its readiness and its reachable listening port before blaming the mapping. In a Pod, a server bound exclusively to its own loopback would be inaccessible through its Pod IP.

## Optional Kubernetes exercise

Generate five local JSON resources for inspection from a writable directory. Pick a fresh output name each time. This mode only writes files and never uses cluster credentials or executes kubectl.

```sh
python -B demo.py --manifests checkout-example
```

1. Read `01-namespace.json`. Its fresh namespace name begins with `studio-port-`.
2. Find the listener in `02-app.json`. Its HTTP readiness probe requests `/color` on 8080. The server binds to the Pod's IPv4 interfaces so another Pod can reach it.
3. Inspect the selector and the two port fields in `03-wrong.json`. Find which Pod the selector matches.
4. Read `04-client.json`. The client tries the internal name `checkout` at port 80. Predict why a green app readiness check can coexist with a failing request.
5. Compare `03-wrong.json` with `05-corrected.json`. Both represent the same Service at different times. The only change is the numeric `targetPort`. The client keeps its original address.

For a separate hands-on exercise use only an authorized disposable local cluster with the trusted Python image already present on each eligible node. Both Pods declare `imagePullPolicy: Never`. Docker Desktop's local image may be unavailable to a separate cluster runtime. The example uses IPv4, cluster DNS, a ClusterIP Service and two restricted Pods. There are no host ports, volumes or cloud load balancers.

In that sandbox, compare the app's readiness, the EndpointSlice port and the client logs before and after the single-field correction. Allow time for propagation. The two versions of the Service must be examined in sequence. A running Pod and an EndpointSlice entry alone cannot prove delivery. The Pods have a ten-minute deadline. Namespace and Service cleanup remains the sandbox owner's responsibility. No live cluster result is claimed here.

## En français

Le client appelle le port 80. Le processus écoute sur 8080. Le Service cible 8081. Quelle valeur faut-il vérifier avant de toucher à la configuration ?

Dans cette expérience isolée, le port 80 représente le point d’entrée. Le script teste directement les deux destinations locales. Sur 8081, la connexion est refusée avant la requête HTTP. Sur 8080, le serveur reçoit une requête `GET /color` et renvoie le code 200 avec le texte `coral`. Sans preuve du port d’écoute, l’outil suspend sa décision et n’envoie rien. Cette règle de prudence appartient à l’exercice.

Comparez les fichiers 03 et 05. Seul `targetPort` change. En situation réelle, vérifiez également le sélecteur, l’état de préparation du Pod, l’adresse d’écoute et le port annoncé dans l’EndpointSlice. L’export crée des fichiers locaux sans contacter de cluster.

## Official references

- [Service port mapping and selectors](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Debug a Service and inspect EndpointSlices](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Pod probes and readiness](https://kubernetes.io/docs/concepts/workloads/pods/probes/)
- [Local image policy](https://kubernetes.io/docs/concepts/containers/images/)
