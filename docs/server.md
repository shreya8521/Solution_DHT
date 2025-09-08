# Server (Client) Service (`Server/chordclient.py`)

The Server acts as a front-door client for the Chord ring. It exposes an HTTP endpoint to initiate a lookup at a specified starting node. It may also render a simple UI if a template is present.

## Runtime overview

- Entrypoint: `python3 chordclient.py`
- Web framework: Flask with CORS enabled
- Default port: `8080`

## Public HTTP API

### GET /lookup/<key>/<starting_node>

Initiate a lookup for `key` starting from node `starting_node`. The server forwards the request to the corresponding node's `/lookup/<key>` endpoint and returns the final JSON response.

- Path params:
  - `key` (int): The key to resolve.
  - `starting_node` (int): The node ID from which the lookup begins.
- Success response (200):
  - JSON body proxied from the node service: `{ "key": <responsible_node_id>, "path": "<id1> -> <id2> -> ..." }`
- Error response (500 or 400): `{ "error": "..." }`

#### Example

```bash
curl -s "http://localhost:8080/lookup/13/5" | jq
```

Example response:

```json
{"key": 21, "path": "5 -> 9 -> 21"}
```

### GET /

Render `index.html` if present under Flask templates. This is optional.

## Deployment

- Container image base: `python:3.8-slim`
- Installs `Flask`, `Flask-CORS`, `Requests`
- Entrypoint: `python3 chordclient.py`

## Notes

- The server uses cluster DNS to reach nodes at `http://chord-node-service-<ID>.default.svc.cluster.local:8080/lookup/<key>`.
- It follows redirects and returns the final JSON to the caller.