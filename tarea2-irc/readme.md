# Pasos para iniciar el contenedor.

Este archivo sirve como guía para levantar y destruir el entorno de chat irc:

---

## 1. Inicia la red para la comunicacion entre contenedores.

Copia y pega este codigo para crear la red donde se comunicaran los irc.


``` bash
# Lo separe con espacio porque es largo para este readme
docker network create
docker network create --driver=bridge --subnet=172.20.0.0/24 
-o com.docker.network.bridge.name=br-irc red-irc

```
---

## 2. seguir
