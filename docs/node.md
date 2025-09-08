# Node Service (`Node/chordnode.py`)

The Node service runs a single Chord node exposing an HTTP API for key lookups and redirecting along the Chord ring until the responsible node is reached.

## Runtime overview

- Entrypoint: `python3 chordnode.py`
- Web framework: Flask with CORS enabled
- Default port: `8080`
- Environment/config:
  - `FINGER_TABLE_FILE` (required): filename (under `/data`) containing the finger table and node identifiers used to initialize `ChordNode`

## Public HTTP API

### GET /lookup/<key>

Resolve a key within the Chord ring. The node will either return the responsible node or redirect the request to the successor node until the responsible node responds.

- Path params:
  - `key` (int): The key to resolve. Internally reduced modulo 32 (for `mbits=5`).
- Query params:
  - `path` (optional, comma-separated ints): Used internally to trace the hop path. Clients may omit.
- Success response (200):
  - JSON: `{ "key": <responsible_node_id>, "path": "<id1> -> <id2> -> ..." }`
- Redirect behavior:
  - If another node is the successor for `key`, the service responds with HTTP redirect to `http://chord-node-service-<successor>.default.svc.cluster.local:8080/lookup/<key>?path=<path>`
- Error response (400): `{ "error": "..." }`

#### Example

```bash
curl -i "http://localhost:8080/lookup/13"
```

Possible responses:

- Terminal node responds:

```json
{"key": 21, "path": "5 -> 9 -> 21"}
```

- Intermediate node issues redirect (simplified):

```http
HTTP/1.1 302 FOUND
Location: http://chord-node-service-9.default.svc.cluster.local:8080/lookup/13?path=5
```

## Python API

### class ChordNode(file_path: str, mbits: int = 5)

Initializes a node with a finger table and identifier space size.

- Parameters:
  - `file_path`: Path to a file whose lines contain integer node IDs. The last value is used as the node's own `ID`. The first value is used as `PREV`.
  - `mbits`: Number of bits in the identifier space (default `5`, modulus `1 << mbits`).

- Attributes:
  - `FT`: List[int] — Finger table values loaded from file
  - `ID`: int — This node's identifier (last line from file)
  - `PREV`: int — Previous node ID (first line from file)
  - `modulus`: int — Identifier space size

### localsucc(origkey: int) -> int

Return the immediate successor node ID for `origkey` based on the local finger table. The key is normalized to the identifier space via modulo arithmetic.

### inbetween(key: int, lwb: int, upb: int) -> bool

Return whether `key` is in the half-open interval `(lwb, upb]` with wrap-around handling for the ring.

### start_node_server(port: int = 8080)

Start the Flask server on the given port after constructing a global `ChordNode` from `/data/${FINGER_TABLE_FILE}`.

### main()

Entrypoint for running the node service.

## Deployment

- Container image base: `python:3.8-slim`
- Installs `Flask`, `Flask-CORS`
- Entrypoint: `python3 chordnode.py`
- Exposes port `8080`

See also: [Kubernetes manifests](./kubernetes.md).

## Notes

- The HTTP API currently reduces keys with `key % 32`, matching `mbits=5`. Keep these consistent across the cluster.
- The redirect address format assumes a Kubernetes service per node named `chord-node-service-<ID>` in the `default` namespace.