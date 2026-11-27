#!/usr/bin/env python3
"""Assistente de livros para Kindle (apenas obras legais / dominio publico).

Comandos:
  search "titulo ou autor" [--lang pt]   busca no Project Gutenberg (via Gutendex)
  fetch ID [--out DIR]                   baixa o EPUB de um livro de dominio publico
  convert ARQUIVO                        converte txt/html/etc. para EPUB (requer Calibre)
  send ARQUIVO                           envia por SMTP para o e-mail Send to Kindle

Variaveis de ambiente para `send` (nunca coloque a senha da Amazon aqui):
  KINDLE_EMAIL  endereco ...@kindle.com (Amazon > Conteudo e dispositivos > Preferencias)
  SMTP_HOST, SMTP_PORT (465), SMTP_USER, SMTP_PASS (senha de app do seu e-mail)
O remetente (SMTP_USER) precisa estar na lista de e-mails aprovados da Amazon.
"""
import argparse, json, os, shutil, smtplib, subprocess, sys, zipfile
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

API = "https://gutendex.com/books/"
UA = {"User-Agent": "kindle-agent/1.0"}


def _get(url):
    with urlopen(Request(url, headers=UA), timeout=60) as r:
        return r.read()


def search(query, lang=None, limit=10):
    url = f"{API}?search={quote(query)}" + (f"&languages={lang}" if lang else "")
    out = []
    for b in json.loads(_get(url))["results"][:limit]:
        fmts = b["formats"]
        epub = next((u for k, u in fmts.items() if k.startswith("application/epub+zip")), None)
        out.append({"id": b["id"], "title": b["title"],
                    "authors": [a["name"] for a in b["authors"]],
                    "languages": b["languages"], "epub": epub,
                    "copyright": b.get("copyright")})
    return out


def fetch(book_id, out_dir="downloads"):
    meta = json.loads(_get(f"{API}{book_id}"))
    if meta.get("copyright"):
        sys.exit("Livro marcado como protegido por direitos autorais: recusado.")
    epub = next((u for k, u in meta["formats"].items() if k.startswith("application/epub+zip")), None)
    if not epub:
        sys.exit("Sem EPUB disponivel; use `convert` a partir de outro formato.")
    data = _get(epub)
    path = Path(out_dir); path.mkdir(parents=True, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in " -_" else "" for c in meta["title"]).strip()[:80]
    dest = path / f"{safe}.epub"
    dest.write_bytes(data)
    if not zipfile.is_zipfile(dest):
        dest.unlink(); sys.exit("Arquivo baixado nao e um EPUB valido.")
    return dest


def convert(src):
    src = Path(src)
    if src.suffix.lower() == ".epub":
        return src
    exe = shutil.which("ebook-convert")
    if not exe:
        sys.exit("Calibre (ebook-convert) nao instalado; necessario para converter.")
    dest = src.with_suffix(".epub")
    subprocess.run([exe, str(src), str(dest)], check=True)
    return dest


def send(path):
    env = {k: os.environ.get(k) for k in ("KINDLE_EMAIL", "SMTP_HOST", "SMTP_USER", "SMTP_PASS")}
    missing = [k for k, v in env.items() if not v]
    if missing:
        sys.exit(f"Variaveis ausentes: {', '.join(missing)}")
    path = Path(path)
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = env["SMTP_USER"], env["KINDLE_EMAIL"], path.stem
    msg.set_content("Enviado pelo kindle-agent.")
    msg.add_attachment(path.read_bytes(), maintype="application", subtype="epub+zip", filename=path.name)
    with smtplib.SMTP_SSL(env["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 465))) as s:
        s.login(env["SMTP_USER"], env["SMTP_PASS"])
        s.send_message(msg)
    print(f"Enviado: {path.name} -> {env['KINDLE_EMAIL']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--lang")
    f = sub.add_parser("fetch"); f.add_argument("id"); f.add_argument("--out", default="downloads")
    c = sub.add_parser("convert"); c.add_argument("file")
    d = sub.add_parser("send"); d.add_argument("file")
    a = p.parse_args()
    if a.cmd == "search":
        print(json.dumps(search(a.query, a.lang), ensure_ascii=False, indent=2))
    elif a.cmd == "fetch":
        print(fetch(a.id, a.out))
    elif a.cmd == "convert":
        print(convert(a.file))
    else:
        send(a.file)


if __name__ == "__main__":
    main()
