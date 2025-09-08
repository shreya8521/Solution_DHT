# Kubernetes Manifests

This project includes Kubernetes manifests to deploy a mini Chord ring.

## Finger table ConfigMap

Defined in `YML files/ConfigMap.yml`:

- Creates `ConfigMap` named `finger-table-config` with inline files like `file1.txt`, `file4.txt`, `file9.txt`, etc.
- Each file contains lines of integers used to initialize a node's finger table. The last line is the node's own ID. The first line is used as `PREV`.

## Node Pods and Services

There are separate pod and service manifests for node IDs 1, 4, 9, 11, 14, 18, 20, 21, 28. Examples:

- `YML files/pod-config1.yml` defines pod `chord-node-1` and service `chord-node-service-1`
- `YML files/pod-config4.yml` defines pod `chord-node-4` and service `chord-node-service-4`
- ... and so on for the rest

Pods mount the ConfigMap at `/data` and set env `FINGER_TABLE_FILE` to the respective filename (e.g., `file1.txt`). Services are `ClusterIP` on port `8080`.

## Server (Client) Pod and Service

Defined in `YML files/server-config.yml`:

- Pod `dht-server` running image `fm234/chord-client:latest-amd64`
- Service `dht-server-service` of type `NodePort` exposing `8080` on `nodePort: 30080`

## Deploy steps

```bash
# Create namespace if desired
kubectl create ns chord || true

# Apply ConfigMap first
kubectl apply -f "YML files/ConfigMap.yml" -n chord

# Apply node pods/services
kubectl apply -f "YML files/pod-config1.yml" -n chord
kubectl apply -f "YML files/pod-config4.yml" -n chord
kubectl apply -f "YML files/pod-config9.yml" -n chord
kubectl apply -f "YML files/pod-config11.yml" -n chord
kubectl apply -f "YML files/pod-config14.yml" -n chord
kubectl apply -f "YML files/pod-config18.yml" -n chord
kubectl apply -f "YML files/pod-config20.yml" -n chord
kubectl apply -f "YML files/pod-config21.yml" -n chord
kubectl apply -f "YML files/pod-config28.yml" -n chord

# Apply server last
kubectl apply -f "YML files/server-config.yml" -n chord
```

## Accessing the API

- From inside the cluster: `http://dht-server-service:8080/lookup/<key>/<starting_node>`
- From outside (NodePort): `http://<node-ip>:30080/lookup/<key>/<starting_node>`

## DNS assumptions

- Nodes are reachable at `http://chord-node-service-<ID>.default.svc.cluster.local:8080` in the default namespace. If you deploy to a different namespace (e.g., `chord`), update code or provide DNS overrides accordingly.