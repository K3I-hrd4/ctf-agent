
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

# 32bit対応 + 基本ツール（radare2を除いた状態でまず更新）
RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        file binutils gdb ltrace strace \
        gcc-multilib g++-multilib \
        libc6:i386 libncurses5:i386 libstdc++6:i386 \
        netcat-openbsd socat \
        upx-ucl \
        unzip default-jdk \
        mono-complete \
    && apt-get clean

# radare2 は公式スクリプトでインストール（リポジトリにないため）
RUN git clone https://github.com/radareorg/radare2 /opt/radare2 && \
    cd /opt/radare2 && \
    sys/install.sh

# Pythonツール
RUN pip3 install --no-cache-dir \
    pwntools \
    capstone \
    pyelftools \
    angr

# uncompyle6 / decompile3（Pythonバイナリ逆コンパイル）
RUN pip3 install --no-cache-dir uncompyle6 || true
RUN pip3 install --no-cache-dir decompile3 || true

# pwndbg
RUN git clone https://github.com/pwndbg/pwndbg /opt/pwndbg && \
    cd /opt/pwndbg && ./setup.sh

# Ghidra
RUN wget -q https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_11.1.2_build/ghidra_11.1.2_PUBLIC_20240709.zip \
        -O /tmp/ghidra.zip && \
    unzip -q /tmp/ghidra.zip -d /opt && \
    mv /opt/ghidra_11.1.2_PUBLIC /opt/ghidra && \
    rm /tmp/ghidra.zip
ENV PATH="/opt/ghidra/support:$PATH"

# jadx
RUN wget -q https://github.com/skylot/jadx/releases/download/v1.5.0/jadx-1.5.0.zip \
        -O /tmp/jadx.zip && \
    unzip -q /tmp/jadx.zip -d /opt/jadx && \
    rm /tmp/jadx.zip
ENV PATH="/opt/jadx/bin:$PATH"

WORKDIR /workspace
CMD ["/bin/bash"]
