import socket, base64, json, os, struct, time, urllib.request, subprocess, sys

URL=sys.argv[1]; OUT=sys.argv[2]; PORT=int(sys.argv[3]) if len(sys.argv)>3 else 9350

proc=subprocess.Popen(["chromium-browser","--headless=new","--no-sandbox","--disable-gpu",
  "--hide-scrollbars","--force-device-scale-factor=2",
  "--host-resolver-rules=MAP elegantfryzjer.pl 127.0.0.1","--ignore-certificate-errors",
  f"--remote-debugging-port={PORT}","--window-size=1300,1400","about:blank"],
  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

ws_url=None
for _ in range(60):
    try:
        data=json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
        for t in data:
            if t.get("type")=="page": ws_url=t["webSocketDebuggerUrl"]; break
        if ws_url: break
    except Exception: pass
    time.sleep(0.3)
if not ws_url: print("no ws"); proc.kill(); sys.exit(1)

host,port,path="127.0.0.1", PORT, ws_url.split(str(PORT),1)[1]
s=socket.create_connection((host,port)); s.settimeout(30)
key=base64.b64encode(os.urandom(16)).decode()
s.send(f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
buf=b""
while b"\r\n\r\n" not in buf: buf+=s.recv(4096)

def send(obj):
    p=json.dumps(obj).encode(); h=bytearray([0x81]); n=len(p); mask=os.urandom(4)
    if n<126: h.append(0x80|n)
    elif n<65536: h.append(0x80|126); h+=struct.pack(">H",n)
    else: h.append(0x80|127); h+=struct.pack(">Q",n)
    h+=mask; s.send(bytes(h)+bytes(b^mask[i%4] for i,b in enumerate(p)))
def recv():
    def rd(n):
        d=b""
        while len(d)<n: d+=s.recv(n-len(d))
        return d
    b1,b2=rd(2); ln=b2&0x7f
    if ln==126: ln=struct.unpack(">H",rd(2))[0]
    elif ln==127: ln=struct.unpack(">Q",rd(8))[0]
    return json.loads(rd(ln).decode())
mid=0
def cmd(method,params=None,wait=True):
    global mid; mid+=1; i=mid
    send({"id":i,"method":method,"params":params or {}})
    if not wait: return None
    while True:
        m=recv()
        if m.get("id")==i: return m

cmd("Page.enable"); cmd("Runtime.enable")
cmd("Page.navigate",{"url":URL})
time.sleep(4)
cmd("Runtime.evaluate",{"expression":
 "document.querySelectorAll('img').forEach(i=>{i.loading='eager';const s=i.getAttribute('src');if(s)i.setAttribute('src',s);});window.scrollTo(0,document.body.scrollHeight);"})
# poll until every image is fully loaded (decoded) or timeout
for _ in range(40):
    r=cmd("Runtime.evaluate",{"expression":
      "[...document.images].filter(i=>!(i.complete && i.naturalWidth>0)).length","returnByValue":True})
    pending=r["result"]["result"].get("value",0)
    if pending==0: break
    time.sleep(0.25)
cmd("Runtime.evaluate",{"expression":"window.scrollTo(0,0);"})
time.sleep(1)
r=cmd("Page.captureScreenshot",{"format":"png","captureBeyondViewport":True,"fromSurface":True})
open(OUT,"wb").write(base64.b64decode(r["result"]["data"]))
print("wrote",OUT,os.path.getsize(OUT),"bytes")
proc.terminate()
