FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

# 32bit対応 + 基本ツール
RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        file binutils gdb ltrace strace \
        gcc-multilib g++-multilib \
        libc6:i386 libncurses5:i386 libstdc++6:i386 \
        netcat-openbsd socat patchelf \
    && apt-get clean

# Pythonツール
RUN pip3 install --no-cache-dir \
    pwntools \
    ROPgadget \
    one_gadget

RUN pip3 install ropper

# pwndbg
RUN git clone https://github.com/pwndbg/pwndbg /opt/pwndbg && \
    cd /opt/pwndbg && ./setup.sh

WORKDIR /workspace
CMD ["/bin/bash"]