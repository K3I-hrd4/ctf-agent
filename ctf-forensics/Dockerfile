FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Tokyo

RUN apt-get update && \
    apt-get install -y \
        python3 python3-pip git curl wget vim \
        libimage-exiftool-perl \
        file binutils \
        steghide \
        binwalk \
        foremost \
        imagemagick \
        sox \
        ffmpeg \
        tshark \
        tcpdump \
        nmap \
        sleuthkit \
        testdisk \
        unzip p7zip-full \
        jq \
        xxd \
        poppler-utils \
        qpdf \
        antiword \
        ripgrep \
        ruby \
    && apt-get clean

# Pythonツール
RUN pip3 install --no-cache-dir \
    python-magic \
    pillow \
    hachoir \
    stegano \
    stepic \
    scapy \
    dpkt \
    pyshark \
    construct \
    pymupdf \
    pdfminer.six \
    pypdf2 \
    python-docx \
    python-pptx \
    openpyxl \
    oletools \
    requests \
    pwntools \
    scipy \
    matplotlib \
    numpy

# volatility3
RUN pip3 install --no-cache-dir volatility3

# zsteg（PNGステガノグラフィ）
RUN gem install zsteg || true

WORKDIR /workspace
CMD ["/bin/bash"]