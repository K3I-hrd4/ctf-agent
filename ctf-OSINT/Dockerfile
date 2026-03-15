FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

RUN apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        libimage-exiftool-perl \
        nmap dnsutils whois \
        file binutils \
        imagemagick \
        ffmpeg \
        unzip p7zip-full \
        steghide binwalk \
        jq \
    && apt-get clean

# Pythonツール
RUN pip3 install --no-cache-dir \
    requests \
    beautifulsoup4 \
    lxml \
    pillow \
    hachoir \
    geopy \
    dnspython \
    stegano \
    waybackpy \
    sherlock-project \
    # theHarvester もpipで直接インストール
    theHarvester

WORKDIR /workspace
CMD ["/bin/bash"]