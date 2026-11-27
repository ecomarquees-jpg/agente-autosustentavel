"""Verifica um EPUB: estrutura valida, sem DRM, sem executaveis/scripts, sem zip bomb."""
import re, sys, zipfile

BAD_EXT = (".exe", ".dll", ".bat", ".cmd", ".com", ".scr", ".msi", ".jar", ".apk", ".sh", ".ps1", ".vbs", ".js", ".swf", ".lnk")
MAX_UNCOMPRESSED = 300 * 1024 * 1024


def check(path):
    problems = []
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        return ["nao e um zip/EPUB valido"]
    names = z.namelist()
    if z.testzip():
        problems.append("zip corrompido")
    if not names or names[0] != "mimetype" or z.read("mimetype").strip() != b"application/epub+zip":
        problems.append("mimetype EPUB ausente/incorreto")
    if "META-INF/encryption.xml" in names:
        problems.append("criptografia/DRM (encryption.xml)")
    if sum(i.file_size for i in z.infolist()) > MAX_UNCOMPRESSED:
        problems.append("tamanho descomprimido suspeito (zip bomb?)")
    for n in names:
        if n.lower().endswith(BAD_EXT):
            problems.append(f"arquivo suspeito: {n}")
        if n.startswith("/") or ".." in n.split("/"):
            problems.append(f"caminho perigoso: {n}")
        if n.lower().endswith((".xhtml", ".html", ".htm", ".opf", ".ncx")):
            t = z.read(n).decode("utf-8", "ignore").lower()
            if re.search(r"<script|javascript:|<iframe|<object|<embed|onload=", t):
                problems.append(f"conteudo ativo em {n}")
    if not any(n.lower().endswith((".xhtml", ".html", ".htm")) for n in names):
        problems.append("sem conteudo de texto")
    return problems


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = check(p)
        print(("OK    " if not r else "FALHA ") + p.rsplit("/", 1)[-1] + ("" if not r else " -> " + "; ".join(r)))
