"""Run after starting the API. Optionally pass an ALB URL as argv[1]."""
import json
import sys
from urllib.request import urlopen

base = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
for path, key in [("/", "message"), ("/health", "status"), ("/info", "container")]:
    with urlopen(base + path, timeout=10) as response:
        data = json.load(response)
        assert response.status == 200 and key in data, (path, data)
        if path == "/health":
            assert data["status"] == "ok"
        print(path, data)
print("Smoke tests passed")
