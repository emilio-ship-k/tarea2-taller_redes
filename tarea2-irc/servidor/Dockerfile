FROM python:3.11-slim

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

WORKDIR /opt
RUN git clone https://github.com/jrosdahl/miniircd.git

WORKDIR /opt/miniircd

RUN chmod +x miniircd

EXPOSE 6667

ENTRYPOINT [ "./miniircd", "--verbose", "--debug", "--setuid", "nobody"]
