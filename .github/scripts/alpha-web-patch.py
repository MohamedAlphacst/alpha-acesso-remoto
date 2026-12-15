#!/usr/bin/env python3
"""Ajusta o cliente web do RustDesk 1.2.3 para o Alpha Acesso (roda no workflow, dentro de rd/).
- Servidor fixo da Alpha e chave pública própria; nenhum contato com os servidores públicos do RustDesk.
- WebSocket passa pelo painel (wss://<painel>/acesso-ws/id e /relay, proxiado pelo nginx), porque a página é https.
- Título e nome: Alpha Acesso.
"""
import re, sys, pathlib

HOST = "alphacontrol.alphamanaus.com.br"
KEY = "XCmPns5IV7Py5gcecak3C0ScRXCrtINQGo5a5EsnhL8="
raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "rd")

def troca(p, pares):
    s = p.read_text(encoding="utf-8")
    for a, b in pares:
        if a not in s:
            sys.exit(f"nao achei em {p}: {a[:60]!r}")
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
    print("ajustado", p)

conn = raiz / "flutter/web/js/src/connection.ts"
# Apaga a funcao testDelay inteira (sem uso, e o tsc reclama de funcao nao usada).
c = conn.read_text(encoding="utf-8")
ini = c.index("function testDelay() {"); fim = c.index("\n}\n", ini) + 3
conn.write_text(c[:ini] + c[fim:], encoding="utf-8")

troca(conn, [
    ('const HOSTS = [\n  "rs-sg.rustdesk.com",\n  "rs-cn.rustdesk.com",\n  "rs-us.rustdesk.com",\n];',
     f'const HOSTS = ["{HOST}"];'),
    ('\ntestDelay();\n', '\n// Alpha: sem teste de latencia contra servidores publicos.\n'),
    ('const RS_PK = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";', f'const RS_PK = "{KEY}";'),
    ('''function getrUriFromRs(
  uri: string,
  isRelay: Boolean = false,
  roffset: number = 0
): string {
''', '''function getrUriFromRs(
  uri: string,
  isRelay: Boolean = false,
  roffset: number = 0
): string {
  // Alpha: se o servidor configurado ja e uma URL ws/wss (painel https), usa-a com /id ou /relay.
  const alphaBase = localStorage.getItem("custom-rendezvous-server") || "";
  if (alphaBase.startsWith("ws://") || alphaBase.startsWith("wss://")) {
    return alphaBase.replace(/\\/+$/, "") + (isRelay ? "/relay" : "/id");
  }
'''),
])

idx = raiz / "flutter/web/index.html"
troca(idx, [
    ('<title>RustDesk</title>', f'''<title>Alpha Acesso</title>
  <script>
    // Alpha: servidor proprio pelo painel (wss em https) e chave publica propria, antes de o app carregar.
    (function () {{
      var esquema = location.protocol === "https:" ? "wss://" : "ws://";
      localStorage.setItem("custom-rendezvous-server", esquema + location.host + "/acesso-ws");
      localStorage.setItem("key", "{KEY}");
    }})();
  </script>'''),
    ('<meta name="apple-mobile-web-app-title" content="RustDesk">', '<meta name="apple-mobile-web-app-title" content="Alpha Acesso">'),
])

# tsc 4.4 do projeto nao entende os @types/node novos: nao checar .d.ts de terceiros.
ts = raiz / "flutter/web/js/tsconfig.json"
t = ts.read_text(encoding="utf-8")
if "skipLibCheck" not in t:
    t = t.replace('"compilerOptions": {', '"compilerOptions": {\n    "skipLibCheck": true,', 1)
    ts.write_text(t, encoding="utf-8"); print("ajustado", ts)

# @types/node preso numa versao que o tsc 4.4 entende, e sem tipos globais automaticos.
pk = raiz / "flutter/web/js/package.json"
j = pk.read_text(encoding="utf-8")
if '"resolutions"' not in j:
    j = j.replace('"devDependencies": {', '"resolutions": {\n    "@types/node": "16.18.126"\n  },\n  "devDependencies": {', 1)
    pk.write_text(j, encoding="utf-8"); print("ajustado", pk)
t = ts.read_text(encoding="utf-8")
if '"types"' not in t:
    t = t.replace('"skipLibCheck": true,', '"skipLibCheck": true,\n    "types": [],', 1)
    ts.write_text(t, encoding="utf-8")

# Sem Firebase Analytics (nao manda nada para fora): tags e bloco inline.
s0 = idx.read_text(encoding="utf-8")
s0 = re.sub(r'\s*<script>\s*// Your web app\'s Firebase configuration.*?</script>', '', s0, flags=re.S)
idx.write_text(s0, encoding="utf-8")
for nome in ("firebase-app.js", "firebase-analytics.js"):
    s = idx.read_text(encoding="utf-8")
    s = re.sub(r'\s*<script[^>]*%s[^>]*></script>' % re.escape(nome), '', s)
    idx.write_text(s, encoding="utf-8")
# Marca: "RustDesk" -> "Alpha Acesso" nos textos da interface (traducoes e telas Flutter), nunca em nomes de arquivo/codigo.
import glob
MARCA = "Alpha Acesso"
n = 0
for f in glob.glob(str(raiz / "src/lang/*.rs")):
    t = open(f, encoding="utf-8").read()
    # so o lado direito (valor traduzido): ("chave", "valor") -> troca RustDesk dentro do valor
    def sub(m):
        return m.group(1) + m.group(2).replace("RustDesk", MARCA) + m.group(3)
    t2 = re.sub(r'(\("[^"]*",\s*")([^"]*)("\))', sub, t)
    if t2 != t:
        open(f, "w", encoding="utf-8").write(t2); n += 1
for f in glob.glob(str(raiz / "flutter/lib/**/*.dart"), recursive=True):
    t = open(f, encoding="utf-8").read()
    t2 = re.sub(r"(['\"])RustDesk(['\"])", r"\1" + MARCA + r"\2", t)  # literais exatos
    t2 = t2.replace("'RustDesk ", "'" + MARCA + " ").replace('"RustDesk ', '"' + MARCA + " ")
    if t2 != t:
        open(f, "w", encoding="utf-8").write(t2); n += 1
print("marca aplicada em", n, "arquivos")
print("ok")
