[![License: MPL 2.0](https://img.shields.io/badge/License-MPL%202.0-blue.svg)](https://www.mozilla.org/MPL/2.0/)


A minimal WOPI host for testing, debugging and understanding Collabora Online integration.

## About

MiniWOPI is a minimal WOPI host written in Python.

It is designed as a small, readable and experimental implementation for
understanding the WOPI protocol and the communication between a WOPI host
and an online office suite such as Collabora Online.

MiniWOPI is intended for testing, debugging, demonstrations and educational
purposes rather than production use.



## Quick Start

MiniWOPI provides a minimal environment for experimenting with the WOPI protocol and Collabora Online.

### 1. Clone the repository

```bash
git clone git@github.com:LaMouetteODF/miniwopy.git
cd miniwopy
```

### 2. Create the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask
```

### 3. Start Collabora Online

Using the Collabora CODE Docker image:

```bash
docker run -d \
  --name collabora \
  -p 9980:9980 \
  -e "extra_params=--o:ssl.enable=false" \
  collabora/code
```

Check that the container is running:

```bash
docker ps
```

### 4. Start MiniWOPI

```bash
python miniwopi.py
```

MiniWOPI acts as the WOPI host and exposes the test document to Collabora Online.

### 5. Open the test document

Open the MiniWOPI launch URL displayed by the application in your web browser.

The request path is then:

```text
Browser
   │
   ▼
MiniWOPI ───── WOPI ─────► Collabora Online
   │                            │
   │                            │
   └──── simpleSdt.docx ◄───────┘
```

You can now observe the WOPI exchanges between MiniWOPI and Collabora Online.

## Purpose

This environment is intentionally minimal. It is intended for:

* understanding WOPI requests and responses;
* observing how Collabora Online accesses a document;
* debugging WOPI integration;
* experimenting with WOPI endpoints;
* workshops and demonstrations.

It is **not intended for production use**.

