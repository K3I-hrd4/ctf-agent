FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

RUN apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        netcat-openbsd socat \
        httpie \
        nmap \
        dnsutils \
        sqlmap \
        ffuf \
        openssl \
        jq \
        unzip \
    && apt-get clean

# Pythonツール
RUN pip3 install --no-cache-dir \
    requests \
    httpx \
    beautifulsoup4 \
    lxml \
    pyjwt \
    python-jose \
    playwright \
    pwntools

# tplmap
RUN git clone https://github.com/epinna/tplmap /opt/tplmap && \
    pip3 install --no-cache-dir \
        PyYAML \
        certifi \
        chardet \
        idna \
        urllib3
ENV PATH="/opt/tplmap:$PATH"

# git-dumper
RUN pip3 install --no-cache-dir git-dumper

# Playwright ブラウザ
RUN playwright install chromium --with-deps || true

# gobuster
RUN wget -q https://github.com/OJ/gobuster/releases/download/v3.6.0/gobuster_Linux_x86_64.tar.gz \
        -O /tmp/gobuster.tar.gz && \
    tar -xzf /tmp/gobuster.tar.gz -C /usr/local/bin gobuster && \
    rm /tmp/gobuster.tar.gz

# wordlist: dirb付属のwordlistを流用（apt経由で確実に取得）
RUN apt-get install -y dirb && \
    mkdir -p /usr/share/wordlists && \
    cp /usr/share/dirb/wordlists/common.txt \
        /usr/share/wordlists/common.txt && \
    cp /usr/share/dirb/wordlists/big.txt \
        /usr/share/wordlists/directory-list-small.txt

WORKDIR /workspace
CMD ["/bin/bash"]