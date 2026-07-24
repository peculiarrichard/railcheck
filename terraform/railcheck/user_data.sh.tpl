#!/bin/bash
set -euxo pipefail

curl -fsSL https://get.docker.com | sh
systemctl enable --now docker

if [ ! -d /opt/railcheck ]; then
  git clone --depth 1 "${repo_url}" /opt/railcheck
fi

cd /opt/railcheck
docker compose up -d --build
