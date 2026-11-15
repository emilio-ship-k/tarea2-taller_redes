# Problema encontrado: el reenvío del kernel rompía las modificaciones

Registro de un problema real durante el desarrollo de la Tarea 3, con su
diagnóstico y solución. Sirve como sección de "problemas encontrados" del informe.

---

## 1. Contexto

Para modificar el tráfico IRC en tiempo real se montó un MITM con `arp_mitm`
(envenenamiento ARP) desde un contenedor atacante (`172.20.0.30`), más un script
en Scapy que intercepta cada paquete, modifica el campo deseado y lo reenvía.

El flujo esperado era:
`cliente -> atacante (modifica) -> servidor`

---

## 2. Síntoma observado

Al ejecutar la modificación del apodo (`NICK`), el script **sí mostraba** el
cambio en su salida:

```
ORIG: b'NICK kevin\r\n' -> MOD: b'NICK intru\r\n'
ORIG: b'NICK emi\r\n'   -> MOD: b'NICK int\r\n'
```

Pero en el servidor **el nick NO cambiaba**: seguía registrando el apodo
original que escribió el cliente, no el modificado. Lo mismo ocurría con las
otras modificaciones: el paquete se alteraba, pero el efecto no se producía.

---

## 3. Evidencia (captura de Wireshark)

En la captura aparecieron tres señales claras:

- **`ICMP Redirect` enviados por el atacante (172.20.0.30)** hacia cliente y
  servidor ("Redirect for host"). Un router manda esto cuando reenvía un
  paquete y detecta que origen y destino están en la misma red: les dice
  "háblense directo, no pasen por mí". Es decir, el kernel del atacante estaba
  reenviando por su cuenta.
- **`TCP Retransmission`, `TCP Dup ACK` y `TCP Spurious Retransmission`**
  repetidos, con el mismo número de secuencia. Señal de paquetes duplicados.
- **`ARP ... duplicate use of 172.20.0.10 detected!`**: efecto normal del
  envenenamiento ARP (dos MAC reclaman la misma IP). No era la causa del fallo.

---

## 4. Diagnóstico (causa raíz)

El parámetro del kernel `net.ipv4.ip_forward` estaba en **1** dentro del
contenedor atacante:

```
root@atacante:/opt# cat /proc/sys/net/ipv4/ip_forward
1
```

Con `ip_forward = 1`, cuando un paquete del cliente llegaba al atacante (gracias
al ARP spoofing), ocurrían DOS reenvíos en paralelo:

1. **El kernel** reenviaba automáticamente el paquete **ORIGINAL** (`NICK kevin`).
2. **Nuestro script** reenviaba el paquete **MODIFICADO** (`NICK intru`).

Ambos llegaban al servidor con el **mismo número de secuencia TCP**. El servidor
aceptaba el primero que llegara (normalmente el del kernel, más rápido que
Python) y descartaba el otro como duplicado. Resultado: el servidor procesaba el
comando original y descartaba el modificado. De ahí las retransmisiones, los
Dup ACK y los ICMP Redirect.

---

## 5. Solución aplicada

Había que poner `ip_forward = 0` para que el kernel NO reenvíe y el script quede
como único reenviador. Pero el intento directo falló:

```
root@atacante:/opt# echo 0 > /proc/sys/net/ipv4/ip_forward
bash: /proc/sys/net/ipv4/ip_forward: Read-only file system
```

Motivo: Docker monta `/proc/sys` como **solo lectura** dentro del contenedor por
seguridad. No se puede cambiar con `echo` ni con `sysctl -w`.

La solución correcta es fijar el valor **al crear el contenedor**, con la
bandera `--sysctl` del `docker run` (`net.ipv4.ip_forward` es un parámetro
propio de cada contenedor, por eso Docker permite fijarlo así):

```bash
docker run -it --rm --name atacante --network red-irc --ip 172.20.0.30 \
    --cap-add=NET_ADMIN --cap-add=NET_RAW \
    --sysctl net.ipv4.ip_forward=0 \
    scapy-mitm bash
```

El MITM sigue funcionando porque el script reenvía con `sendp` (a nivel de
enlace, capa 2), que no depende de `ip_forward`. Lo único que se apaga es el
reenvío automático del kernel.

---

## 6. Verificación

Tras recrear el contenedor con la bandera:

```bash
root@atacante:/opt# cat /proc/sys/net/ipv4/ip_forward
0
```

Con `ip_forward = 0`:
- Desaparecen los paquetes duplicados, las retransmisiones y los ICMP Redirect.
- El servidor recibe UNA sola versión del paquete: la modificada.
- La modificación ahora SÍ produce el efecto esperado (el servidor registra el
  apodo falso `intru`).

---

## 7. Por qué es relevante para el informe

Este problema es un buen ejemplo de "repercusión sobre el servicio" y de las
condiciones que debe cumplir un ataque MITM para funcionar:

- Modificar el payload no basta: hay que **controlar el reenvío** para que el
  paquete original no compita con el modificado.
- Las retransmisiones y los ICMP Redirect son evidencia concreta de un reenvío
  mal configurado, útil para ilustrar el comportamiento de TCP ante duplicados.
- Muestra una restricción práctica de Docker (el `/proc/sys` de solo lectura) y
  cómo resolverla correctamente con `--sysctl`.
