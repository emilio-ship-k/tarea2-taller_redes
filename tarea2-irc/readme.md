# Pasos para iniciar el contenedor.

Este archivo sirve como guía para levantar y destruir el entorno de chat irc:

---

## 1. Inicia la red para la comunicacion entre contenedores.

Copia y pega este codigo para crear la red donde se comunicaran los irc.


``` bash
# Lo separe con espacio porque es largo para este readme
docker network create --driver=bridge --subnet=172.20.0.0/24 
-o com.docker.network.bridge.name=br-irc red-irc

```
---

## 2. Entras al archivo servidor y colocas este codigo para crear la imagen
## de miniircd servidor y despues crear el contenedor

``` bash
#Crear la imagen a ocupar para el servidor
docker build -t miniircd-server .

#Despues de crear la imagen, colocas el siguiente comando para crear el contenedor
#Igual lo corte por se muy largo

docker run -d --name irc-servidor --network red-irc --ip 172.20.0.10 
-p 6667:6667 miniircd-server

#para comprobar que funciono el contenedor usas este comando:

docker logs irc-servidor

#para detener el contenedor osea apagarlo es con:

docker stop irc-servidor

```
