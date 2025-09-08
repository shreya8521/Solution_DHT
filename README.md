# Chord DHT Demo

This repository contains a minimal Chord Distributed Hash Table demo implemented with two Python services:

- Node service (`Node/chordnode.py`): per-node HTTP service responsible for key lookups and hop redirection.
- Server (client) service (`Server/chordclient.py`): front-door API that initiates lookups from a specified starting node.

## Quickstart

- Local server: `cd Server && pip install -r requirements.txt && python3 chordclient.py`
- Local node: see `docs/usage.md` for the `/data` setup and environment variable requirements
- Kubernetes: see `docs/kubernetes.md`

## Documentation

- Overview: `docs/README.md`
- Node API: `docs/node.md`
- Server API: `docs/server.md`
- Quickstart and usage: `docs/usage.md`
- Kubernetes deployment: `docs/kubernetes.md`