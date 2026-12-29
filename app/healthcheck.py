"""Container health check. Raises, and so exits non-zero, when unhealthy."""

import os
import ssl
import urllib.request

scheme = "https" if os.environ.get("TLS_CERT") else "http"
# The certificate names the public host, not 127.0.0.1, so this local call skips verification.
context = ssl._create_unverified_context() if scheme == "https" else None
urllib.request.urlopen(f"{scheme}://127.0.0.1:8000/api/health", timeout=10, context=context)
