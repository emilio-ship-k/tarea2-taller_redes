# Repercusiones observadas sobre el servicio

Efectos reales medidos sobre el servicio IRC mientras el ataque MITM estaba
activo. A diferencia del problema del `ip_forward` (un error de configuración),
esto son consecuencias del ataque funcionando. Material directo para la sección
de "repercusiones" del informe.

---

## 1. Latencia / lag introducido por el MITM

### Síntoma
Con el MITM activo, el servicio se volvió notoriamente lento:
- El cliente irssi mostró un lag que fue creciendo en su barra de estado:
  `[Lag: 24]`, luego `[Lag: 48]` y hasta `[Lag: 139 (??)]`.
- La sincronización inicial del canal tardó muchísimo:
  `Irssi: Join to #redes was synced in 237 secs`.

### Causa
Durante el ataque, TODO el tráfico entre cliente y servidor deja de ir directo y
pasa por el script de Scapy en Python:

```
cliente -> atacante [ sniff() -> Python procesa -> sendp() ] -> servidor
```

El script reenvía TODOS los paquetes (no solo los modificados: también los ACK,
los PING/PONG y los mensajes normales), porque si no reenviara alguno, la
conexión se cortaría. Ese desvío por Python es mucho más lento que el reenvío
nativo del kernel, y ese costo se suma a CADA paquete. El `Lag` de irssi es el
tiempo de ida y vuelta del PING/PONG atravesando el MITM.

### Por qué es relevante
La latencia es una **degradación de rendimiento** medible: el solo hecho de
interceptar el tráfico, sin siquiera modificarlo, ya empeora el servicio. En un
entorno real esto se notaría como lentitud generalizada y podría delatar la
presencia del intermediario.

---

## 2. Cierre abrupto de la conexión (Connection reset by peer)

### Síntoma
Tras intervenir el tráfico, el cliente fue expulsado del canal:
```
intru [user@172.20.0.20] has quit [[Errno 104] Connection reset by peer]
user  [user@172.20.0.20] has joined #redes
```

### Interpretación
El motivo `[Errno 104] Connection reset by peer` corresponde a un **RST de TCP**:
un cierre abrupto a nivel de transporte, NO un `QUIT` limpio de IRC. La
intervención sobre los paquetes dejó el flujo TCP en un estado que la pila de red
resolvió cerrando la conexión con RST. El cliente (irssi) se reconectó solo
(se ve el `has joined` inmediatamente después).

### Por qué es relevante
Muestra que el ataque puede llegar a **tumbar la conexión** a nivel de transporte
(TCP), provocando una denegación de servicio parcial para el usuario afectado.

---

## 3. Bloqueo de PONG: efecto cascada de aplicación a transporte

### Síntoma
Al activar la modificación que descarta los `PONG` (MOD3), ocurrieron tres cosas
a la vez:
- Una **tormenta de retransmisiones TCP** del mismo paquete:
  `[TCP Retransmission] 56820 -> 6667 [PSH, ACK] Seq=212 ... Len=19`, repetido
  muchas veces (frames 158-164, 169-172, 179-180 de la captura).
- El lag del cliente se disparó a `[Lag: 139]`.
- Desconexiones por `has quit [ping timeout]` en el log del canal.

### Causa (lo "raro")
El mensaje `PONG` no viaja solo: va montado en un paquete TCP con banderas
`PSH, ACK`, es decir, **ese mismo paquete también acarrea el ACK de TCP**. Cuando
el script descarta el paquete completo por contener `PONG`, bota TAMBIÉN el ACK.

La cadena de consecuencias:
1. El emisor nunca recibe el ACK de sus datos (el PING) y los **retransmite sin
   parar** (la tormenta de retransmisiones).
2. El medidor de lag de irssi nunca recibe su `PONG` de vuelta, así que el lag
   sube sin tope (`Lag: 139`).
3. En el sentido servidor->cliente, el servidor pinguea al cliente; al bloquear
   el `PONG` de respuesta, lo da por muerto y lo expulsa con `ping timeout`.

### Por qué es relevante
Es una repercusión de **dos capas**: se bloquea un mensaje de la capa de
aplicación (`PONG`, capa 7) pero el efecto se propaga a la capa de transporte
(se rompe el mecanismo de ACK de TCP, capa 4), generando retransmisiones y la
caída de la sesión. Demuestra cómo una intervención en un nivel del modelo se
propaga a otro.

> Nota técnica: un ataque más quirúrgico quitaría solo el payload `PONG`
> conservando el ACK (recalculando SEQ/ACK), pero eso cambia el largo y complica
> la sincronización de TCP. Descartar el paquete entero es más simple y el efecto
> cascada es un resultado válido y documentable.

---

## 4. Resumen para el informe

| Repercusión | Evidencia | Capas afectadas |
|---|---|---|
| Latencia / lag alto | `Lag: 24 -> 48 -> 139`, sync en `237 secs` | Rendimiento (percibido) |
| Cierre abrupto (RST) | `quit [Errno 104] Connection reset by peer` | Transporte (TCP) |
| Cascada por bloqueo de PONG | Retransmisiones `Seq=212`, `Lag: 139`, `ping timeout` | Aplicación (IRC) -> Transporte (TCP) |

Conclusión: interceptar y modificar tráfico en texto plano sin cifrado no solo
permite alterar el contenido a nivel de aplicación, sino que degrada el
rendimiento del servicio y puede interrumpir la conexión del usuario, con
efectos que se propagan entre la capa de aplicación y la de transporte. Todo
esto refuerza la importancia de usar cifrado (TLS, puerto 6697) en entornos
reales.

