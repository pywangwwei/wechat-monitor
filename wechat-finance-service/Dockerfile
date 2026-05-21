FROM debian:stable-slim

WORKDIR /app

RUN sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources 2>/dev/null; \
    sed -i 's|security.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources 2>/dev/null; \
    apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-pip python3-requests python3-cryptography \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY src/libWeWorkFinanceSdk_C.so /usr/local/lib/
RUN ldconfig /usr/local/lib/

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt --break-system-packages \
    -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn

COPY src/ /app/src/
COPY config/ /app/config/

WORKDIR /app/src
