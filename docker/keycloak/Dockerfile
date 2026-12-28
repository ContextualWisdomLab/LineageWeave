FROM quay.io/keycloak/keycloak:26.8.4@sha256:787cf57bff6f1b363a17e15bb87e08b9807159c67c22dc643cf794b740157504
COPY realm-export.json /opt/keycloak/data/import/realm-export.json
# Official image's default non-root account (uid 1000). Declared so the
# Dockerfile itself satisfies DS-0002 (explicit non-root USER).
USER 1000
