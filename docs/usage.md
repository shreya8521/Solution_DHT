# Quickstart and Usage

## Prerequisites

- Python 3.8+
- For local runs: `Flask`, `Flask-CORS`, and optionally `Requests`
- For Kubernetes: `kubectl` and a running cluster

## Local run (Server)

```bash
cd Server
pip install -r requirements.txt
python3 chordclient.py
# Server listens on http://0.0.0.0:8080
```

## Local run (Node)

The node process expects to read a finger table file from `/data/${FINGER_TABLE_FILE}`. For local testing, either run in a container or create a local `/data` directory with the file.

Example using host filesystem (requires permissions to create `/data`):

```bash
sudo mkdir -p /data
cat > /data/file1.txt <<'EOF'
28
4
4
9
9
18
1
EOF
export FINGER_TABLE_FILE=file1.txt
cd Node
pip install -r requirements.txt
python3 chordnode.py
# Node listens on http://0.0.0.0:8080
```

Alternative: Run the published container image and mount your file as `/data/file1.txt`.

## Calling the APIs

### Direct node lookup

```bash
curl -s "http://localhost:8080/lookup/13"
```

### Through the server starting at a specific node

```bash
curl -s "http://localhost:8080/lookup/13/5"
```

Example JSON response:

```json
{"key": 21, "path": "5 -> 9 -> 21"}
```

## Kubernetes deployment

Follow [Kubernetes Manifests](./kubernetes.md) to deploy the ring and the client server. After deployment:

```bash
# Replace <node-ip> with the IP of any cluster node
curl -s "http://<node-ip>:30080/lookup/13/5"
```

## Python client example

```python
import requests

# Server endpoint (NodePort)
base = "http://<node-ip>:30080"
key = 13
starting_node = 5
response = requests.get(f"{base}/lookup/{key}/{starting_node}")
response.raise_for_status()
print(response.json())
```