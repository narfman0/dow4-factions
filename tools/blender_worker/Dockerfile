# Blender for jobs that need the processor only. What runs in it comes with each job: tools/blender_away.py (BOX)
FROM debian:trixie-slim
ARG VERSION=5.3.1
ARG SHA256=32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 sshfs rsync curl ca-certificates xz-utils \
      libx11-6 libxrender1 libxfixes3 libxi6 libxkbcommon0 libsm6 libice6 libgl1 libegl1 \
    && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/b.tar.xz "https://download.blender.org/release/Blender${VERSION%.*}/blender-${VERSION}-linux-x64.tar.xz" \
    && echo "$SHA256  /tmp/b.tar.xz" | sha256sum -c - && tar -C /opt -xJf /tmp/b.tar.xz && rm /tmp/b.tar.xz \
    && "/opt/blender-${VERSION}-linux-x64/blender" -b --version
CMD ["sleep", "infinity"]
