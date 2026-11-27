# kindle_agent

Busca livros de **domínio público** (Project Gutenberg via Gutendex), baixa o EPUB e
entrega ao Kindle via Send to Kindle por e-mail. Não contorna DRM nem baixa obras protegidas
(`fetch` recusa livros marcados com copyright).

    python3 -I kindle_agent/kindle.py search "Dom Casmurro" --lang pt
    python3 -I kindle_agent/kindle.py fetch <ID> --out downloads
    python3 -I kindle_agent/kindle.py send downloads/<arquivo>.epub   # modo SMTP (fora da nuvem)

## Autorização (sem senha da Amazon)
1. Amazon > Conta > Conteúdo e dispositivos > Preferências > Documentos pessoais:
   copie seu endereço `...@kindle.com` e adicione seu Gmail em "E-mails aprovados".
2. Na sessão do Claude: o conector Gmail cria um **rascunho** com o EPUB anexado para o
   endereço do Kindle; você só toca em Enviar.
3. Modo totalmente automático (rodando na sua máquina): defina `KINDLE_EMAIL`, `SMTP_HOST`,
   `SMTP_USER` e `SMTP_PASS` (senha de app do Gmail, não a da Amazon).
