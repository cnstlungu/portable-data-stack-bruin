FROM python:3.12-slim

# git for the entrypoint, curl and ca-certificates for downloading the Bruin
# release archive, gettext-base for envsubst.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git curl ca-certificates gettext-base \
    && rm -rf /var/lib/apt/lists/*

# Pin the Bruin CLI release and verify its SHA256 checksum directly instead of
# piping an unverified remote installer script to sh.
ARG TARGETARCH
ARG BRUIN_VERSION=v0.11.863
ARG BRUIN_SHA256_AMD64=8528868b0cb276b02adb2276ca71172c1ac469925637569bedee9b0a1c328cd8
ARG BRUIN_SHA256_ARM64=f8f87f4b71e5007e7ee41f53ce16f457e3d618340404f9388127cc0d67be9e4a

RUN set -eu; \
    case "${TARGETARCH}" in \
      amd64) arch="x86_64"; sha="${BRUIN_SHA256_AMD64}" ;; \
      arm64) arch="arm64"; sha="${BRUIN_SHA256_ARM64}" ;; \
      *) echo "Unsupported TARGETARCH: ${TARGETARCH}" >&2; exit 1 ;; \
    esac; \
    tarball="bruin_Linux_${arch}.tar.gz"; \
    curl -fsSL "https://github.com/bruin-data/bruin/releases/download/${BRUIN_VERSION}/${tarball}" -o "/tmp/${tarball}"; \
    echo "${sha}  /tmp/${tarball}" | sha256sum -c -; \
    tar -xzf "/tmp/${tarball}" -C /usr/local/bin bruin; \
    chmod +x /usr/local/bin/bruin; \
    rm -f "/tmp/${tarball}"

WORKDIR /bruin

COPY bruin/bruin.yml.template .
COPY bruin/entrypoint.sh .
RUN chmod +x entrypoint.sh

ENTRYPOINT ["./entrypoint.sh"]
