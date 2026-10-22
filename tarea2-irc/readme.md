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

## 3. abres otra terminal y dentro entras a la carpeta de tarea2-irs, vamos a instalar 
##la imagen de irss aprovechando que ya tiene una en docker hub solo ejecutas este comando.

``` bash

docker pull irssi:latest

```

## 4. ahora es momento de abrir el wireshark para poder analisar el trafico, importante antes de
## entrar a una red es importante que entre a la red creada br-irc para poder recibir el trafico

## 5. ahora vamos a ejecutar el modo de cliente de irs, ejecutas este comando

``` bash

docker run -it --rm --name irc-cliente1 --network red-irc --ip 172.20.0.20 -e TERM=$TERM 
irssi:latest

```

## 6. te aparecera el interfaz de irc, te explicare algunos comandos

``` bash

usas este para conectarte al servidor y ademas te colocas un nombre de usuario
/conect 172.20.0.10 -nick nombre_usuario

dentro usas este comando para entrar un canal de chat
/join #redes

dentro del canal ya puedes hablar como si fuera un canal de chat
otro comando interesante es 
/nick cambio_nombre

una quieras salir usas este comando para deconectarte del canal
/disconnect

y para salir del programa solo usas este comando
/quit

```

## 7. extra, si quieres generar mas clientes para unirse a irs, solo ejecutar este comando 
## en otras terminales:


``` bash

docker run -it --rm --name irc-cliente2 --network red-irc --ip 172.20.0.20 -e TERM=$TERM 
irssi:latest

lo unico que cambias es el nombre de irc-cliente_numero para crear mas contenedores de tipo 
clientes y repites los mismo pasos de 6.

```

## 8. para ver el registro del contenedor del servidor como no tiene interfaz como los clientes,
## usas estes comando no mas para verlo:

``` bash

docker logs -f irc-servidor

```

## Gracias por leerlo :)
