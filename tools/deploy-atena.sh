#!/usr/bin/env bash
# Run on Atena from an uploaded checkout. Existing containers are never replaced.
set -euo pipefail
cd "$(dirname "$0")/.."

name=legal-compliance
image="legal-compliance:$(date -u +%Y%m%d%H%M%S)"
if docker container inspect "$name" >/dev/null 2>&1; then
    echo "Container $name already exists; inspect it before updating." >&2
    exit 1
fi

docker build --tag "$image" .
port=''
for candidate in $(seq 5001 5010); do
    if ! ss -H -ltn | awk '{print $4}' | grep -Eq ":${candidate}$" &&
       ! docker ps --format '{{.Ports}}' | grep -Eq ":${candidate}->"; then
        port="$candidate"
        break
    fi
done
if [ -z "$port" ]; then
    echo 'No available port in 5001-5010.' >&2
    exit 1
fi

env_args=()
if [ -f .env.atena ]; then
    env_args=(--env-file .env.atena)
fi
docker run --detach --name "$name" --restart unless-stopped \
    --publish "${LEGAL_BIND_ADDRESS:-0.0.0.0}:${port}:8000" \
    --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m \
    --cap-drop ALL --security-opt no-new-privileges \
    --log-opt max-size=10m --log-opt max-file=3 \
    "${env_args[@]}" "$image"

for attempt in $(seq 1 20); do
    if docker exec "$name" python -c \
        "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)" \
        >/dev/null 2>&1; then
        echo "MCP endpoint: http://atena.ijs.si:${port}/mcp"
        echo "Health check: http://atena.ijs.si:${port}/health"
        exit 0
    fi
    sleep 2
done
docker logs --tail 50 "$name"
echo 'Container did not become ready; inspect its logs.' >&2
exit 1
