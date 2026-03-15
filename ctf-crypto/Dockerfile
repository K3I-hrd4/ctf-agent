FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

RUN apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        netcat-openbsd socat \
        # 数論計算
        libgmp-dev \
        # OpenSSL（証明書・鍵解析）
        openssl \
        # SageMath（数論・楕円曲線計算）
        sagemath \
    && apt-get clean

# Cryptoツール一式
RUN pip3 install --no-cache-dir \
    # 暗号実装
    pycryptodome \
    # 数論・RSA攻撃
    sympy \
    gmpy2 \
    factordb-pycli \
    # CTF向け暗号攻撃ライブラリ
    pwntools \
    # ハッシュ解析
    hashid \
    # 楕円曲線
    tinyec \
    fastecdsa

# RsaCtfTool（RSA攻撃の自動化）
RUN git clone https://github.com/RsaCtfTool/RsaCtfTool /opt/RsaCtfTool && \
    pip3 install --no-cache-dir -r /opt/RsaCtfTool/requirements.txt
ENV PATH="/opt/RsaCtfTool:$PATH"

# hashcat（ハッシュクラック）
RUN apt-get install -y hashcat || true

# john the ripper
RUN apt-get install -y john || true

WORKDIR /workspace
CMD ["/bin/bash"]