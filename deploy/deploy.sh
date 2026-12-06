#!/usr/bin/env bash
# Lintech Chat onizleme: VPS'te calistirilir. Jeton /root/lintech-chat/.os-gateway.env icinde (git'e girmez).
# Kimlik: nginx kapisi (basic auth / cerez) kullaniciyi X-LC-Email / X-LC-Name basligiyla iletir; Open WebUI trusted header modunda.
set -euo pipefail
cd /root/lintech-chat
set -a; . ./.os-gateway.env; set +a
SYS="$(cat ./sef_system.txt)"
PARAMS=$(python3 -c 'import json,sys;print(json.dumps({"system":sys.argv[1]}))' "$SYS")
VOL="${LC_VOLUME:-lintech-chat-data2}"
cat > .env.run <<E2
WEBUI_NAME=Lintech
DEFAULT_LOCALE=tr-TR
ENABLE_OLLAMA_API=false
ENABLE_OPENAI_API=true
OPENAI_API_BASE_URL=https://os.gomm.bot/api/ai/v1
OPENAI_API_KEY=${OS_AI_TOKEN}
DEFAULT_MODELS=sef
DEFAULT_MODEL_PARAMS=${PARAMS}
ENABLE_SIGNUP=false
ENABLE_LOGIN_FORM=false
WEBUI_AUTH=true
WEBUI_AUTH_TRUSTED_EMAIL_HEADER=X-LC-Email
WEBUI_AUTH_TRUSTED_NAME_HEADER=X-LC-Name
DEFAULT_USER_ROLE=pending
ENABLE_COMMUNITY_SHARING=false
ENABLE_CHANNELS=false
ENABLE_ADMIN_CHAT_ACCESS=false
WEBUI_SECRET_KEY=$(cat .secret 2>/dev/null || (openssl rand -hex 24 | tee .secret))
ANONYMIZED_TELEMETRY=false
DO_NOT_TRACK=true
SCARF_NO_ANALYTICS=true
E2
chmod 600 .env.run .secret
docker rm -f lintech-chat 2>/dev/null || true
nice -n 10 docker run -d --name lintech-chat --restart unless-stopped --cpus=3 --memory=6g \
  -p 127.0.0.1:3480:8080 -v "$VOL":/app/backend/data --env-file .env.run \
  ghcr.io/open-webui/open-webui:main
