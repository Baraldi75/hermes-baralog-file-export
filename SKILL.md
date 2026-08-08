---
name: baralog-file-export
description: "Gera arquivos para download (xlsx, docx, csv, txt, pdf) expostos no dashboard baralog via túnel Cloudflare. Use quando o usuário pedir para baixar/salvar a resposta como arquivo no domínio baralog.openmundi.com.br."
---

# Baralog File Export — respostas como arquivos baixáveis

## Objetivo
Converter a saída do agente em arquivos que o usuário baixa pelo navegador, em
`https://baralog.openmundi.com.br/downloads/<arquivo>`. Formatos: xlsx, docx, csv, txt, pdf.

## Arquitetura (já instalada e funcionando)
- O agente gera o arquivo em `/var/www/baralog-downloads/` (NUNCA em /root — o nginx roda como www-data e não lê /root).
- O nginx (porta 8080, server baralog.openmundi.com.br) tem o bloco:
  ```
  location /downloads/ {
      alias /var/www/baralog-downloads/;
      autoindex on;
      default_type application/octet-stream;
      add_header Content-Disposition "attachment";
  }
  ```
- O nginx proxya tudo para o Hermes dashboard (127.0.0.1:3000), exceto /downloads/ que é servido do disco.
- O túnel Cloudflare (serviço systemd `cloudflared`) expõe 8080 publicamente.

## Script gerador
Local: `/root/.hermes/skills/baralog-file-export/generate_file.py`
Executa com o venv do Hermes (tem openpyxl, python-docx, simple reportlab):
`/usr/local/lib/hermes-agent/venv/bin/python`

Uso:
```
# Excel
python3 generate_file.py --format xlsx --name relatorio --title "Relatório" \
    --headers "Nome,Valor" --rows "A,10|B,20"

# Word
python3 generate_file.py --format docx --name doc --title "Doc" --paragraphs "Parágrafo um.|Parágrafo dois."

# CSV
python3 generate_file.py --format csv --name dados --headers "ID,Desc" --rows "1,foo|2,bar"

# TXT
python3 generate_file.py --format txt --name notas --text "linha um\nlinha dois"

# PDF
python3 generate_file.py --format pdf --name rel --title "Relatório" --text "Conteúdo.\nLinha 2."
```
Retorna `ARQUIVO: <path>` e `URL: https://baralog.openmundi.com.br/downloads/<arquivo>`.
O agente então passa essa URL para o usuário.

## Como o agente deve agir
1. Recebe pedido de arquivo.
2. Monta os argumentos (nome, título, cabeçalhos, linhas, parágrafos ou texto).
3. Chama o script via terminal com o venv do Hermes.
4. Confere se o `URL:` foi impresso e repassa ao usuário.
5. Opcional: validar com `curl -s -o /dev/null -w "%{http_code}" https://baralog.openmundi.com.br/downloads/<arquivo>` (espera 200).

## Setup inicial (já feito — repetir só se rebuildar)
```
mkdir -p /var/www/baralog-downloads
chown -R www-data:www-data /var/www/baralog-downloads
chmod 755 /var/www/baralog-downloads
# instalar libs no venv do hermes:
/usr/local/lib/hermes-agent/venv/bin/pip install openpyxl python-docx reportlab
# adicionar bloco location /downloads/ no /etc/nginx/sites-available/hermes-dashboard
# antes de "location / {", depois nginx -t && systemctl reload nginx
```

## Pitfalls
- NÃO usar /root como OUT_DIR: nginx (www-data) dá 403 Permission denied. Usar /var/www/baralog-downloads.
- O alias do nginx precisa do trailing slash em `location /downloads/` e em `alias /var/www/baralog-downloads/`.
- Sempre gerar com o venv do Hermes (/usr/local/lib/hermes-agent/venv/bin/python), não o python3 do sistema (sem libs).
- O dashboard na 3000 e o cloudflared são serviços systemd (hermes-dashboard-3000, cloudflared). Não mexer neles para download.
