FROM python:3.11-slim

RUN apt-get update && apt-get install -y && rm -rf /var/lib/apt/lists/*

WORKDIR /opt
RUN git clone https//github.com/jrosdah1/miniircd.git

WORKDIR /opt/miniircd

RUN chmod +x miniircd

EXPOSE 6667

ENTRYPOINT [ "./miniircd", "--verbose"]