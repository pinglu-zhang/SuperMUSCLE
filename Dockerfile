# Unified SuperMUSCLE Docker image (Linux x86_64: CPU by default, -gpu enables CUDA 12)
#
# Unified CPU + CUDA build (default; runs on both CPU-only and NVIDIA GPU hosts):
#   docker build -t supermuscle:latest .
#
# Pure-CPU build without CUDA Toolkit:
#   docker build --build-arg BASE_IMAGE=ubuntu:22.04 \
#                --build-arg BUILD_ARGS="CPU_ONLY=1 PORTABLE=1" \
#                -t supermuscle:cpu .

ARG BASE_IMAGE=nvidia/cuda:12.8.1-devel-ubuntu22.04
ARG RUNTIME_IMAGE=ubuntu:22.04

FROM ${BASE_IMAGE} AS builder

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        git \
        patch \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src
COPY . .

ARG BUILD_ARGS="PORTABLE=1"
RUN make -j"$(nproc)" ${BUILD_ARGS} && make install PREFIX=/usr/local

FROM ${RUNTIME_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive \
    NVIDIA_VISIBLE_DEVICES=all \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
        libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/bin/supermuscle /usr/local/bin/supermuscle
RUN ln -sf supermuscle /usr/local/bin/muscle

ENTRYPOINT ["supermuscle"]
CMD ["-h"]
