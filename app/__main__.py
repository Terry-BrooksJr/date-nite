"""Start the server, over HTTPS when a certificate is configured."""

import os
import sys

import uvicorn

cert, key = os.environ.get("TLS_CERT"), os.environ.get("TLS_KEY")

if bool(cert) != bool(key):
    sys.exit("Set both TLS_CERT and TLS_KEY, or neither.")
for path in filter(None, (cert, key)):
    try:
        open(path, "rb").close()
    except OSError as exc:
        sys.exit(f"Cannot read {path}: {exc.strerror}. See 'TLS certificates' in README.md.")

uvicorn.run(
    "app.main:app", host="0.0.0.0", port=8000, ssl_certfile=cert or None, ssl_keyfile=key or None
)
