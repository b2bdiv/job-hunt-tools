# Check whether mailboxes exist via SMTP RCPT TO (sends no email). Usage: python3 -I smtp_check.py a@x.com b@y.com
# 250 = accepted; 550 5.1.1 = no such user; a random "zz..." address per domain is the catch-all control.
import smtplib, subprocess, sys, random, string
def mx(d):
    out = subprocess.run(["dig","+short","MX",d],capture_output=True,text=True).stdout.split("\n")
    rs = sorted([l.split() for l in out if l.strip()], key=lambda x:int(x[0]))
    return rs[0][1].rstrip(".") if rs else None
def check(addrs):
    by = {}
    for a in addrs: by.setdefault(a.split("@")[1], []).append(a)
    for d, lst in by.items():
        h = mx(d)
        rnd = "zz" + "".join(random.choices(string.ascii_lowercase, k=10)) + "@" + d
        try:
            s = smtplib.SMTP(h, 25, timeout=20); s.ehlo("mail.example.com"); s.mail("")
            for a in lst + [rnd]:
                code, msg = s.rcpt(a)
                tag = "(random control)" if a == rnd else ""
                print(f"{code} {a} {tag} {msg.decode()[:60]!r}")
            s.quit()
        except Exception as e:
            print("ERR", d, h, e)
check(sys.argv[1:])
