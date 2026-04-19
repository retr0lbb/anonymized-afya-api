#!/bin/bash
set -e  # Faz o script parar caso algum comando falhe

cd /home/ec2-user/back-afya  # Caminho do backend

# 🔹 Atualiza pacotes e instala dependências
sudo yum update -y
sudo yum install -y python3 python3-pip nginx certbot python3-certbot-nginx

# 🔹 Instala dependências do projeto
pip3 install --upgrade pip
pip3 install -r requirements.txt  # Garante que todas as libs necessárias estão instaladas

# 🔹 Criar um serviço Systemd para manter o backend rodando automaticamente
sudo tee /etc/systemd/system/back-afya.service > /dev/null <<EOF
[Unit]
Description=Backend Flask Service (AFYA)
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/back-afya
ExecStart=/home/ec2-user/back-afya/venv/bin/gunicorn -w 4 -b 127.0.0.1:5001 app:app  # Caminho correto do Gunicorn
Restart=always
StandardOutput=append:/var/log/back-afya.log  # Grava logs de saída padrão
StandardError=append:/var/log/back-afya.log  # Grava logs de erro

[Install]
WantedBy=multi-user.target
EOF

# 🔹 Recarrega os serviços do Systemd e inicia o backend
sudo systemctl daemon-reload
sudo systemctl enable back-afya
sudo systemctl restart back-afya

# 🔹 Cria e configura o proxy reverso no Nginx sem sobrescrever os outros serviços
sudo tee /etc/nginx/conf.d/back-afya.conf > /dev/null <<EOF
server {
    listen 80;
    server_name api-afya.picbrand.dev.br;

    location / {
        proxy_pass http://127.0.0.1:5001/;  # Porta 5001 para evitar conflitos
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    }
}
EOF

# 🔹 Testa e reinicia o Nginx sem afetar os outros serviços
sudo nginx -t
sudo systemctl restart nginx

# 🔹 Verifica se o Certificado SSL já existe para esse backend
if [ -f "/etc/letsencrypt/live/api-afya.picbrand.dev.br/fullchain.pem" ]; then
    echo "✅ Certificado SSL já existe. Pulando a geração."
else
    echo "⚡ Gerando certificado SSL..."
    sudo certbot certonly --nginx -d api-afya.picbrand.dev.br --non-interactive --agree-tos -m seuemail@exemplo.com
fi

# 🔹 Atualiza a configuração do Nginx para HTTPS sem sobrescrever outras regras
sudo tee /etc/nginx/conf.d/back-afya.conf > /dev/null <<EOF
server {
    listen 80;
    server_name api-afya.picbrand.dev.br;
    return 301 https://\$host\$request_uri;
}

server {
    listen 443 ssl;
    server_name api-afya.picbrand.dev.br;

    ssl_certificate /etc/letsencrypt/live/api-afya.picbrand.dev.br/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api-afya.picbrand.dev.br/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:5001/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    }
}
EOF

# 🔹 Testa e reinicia o Nginx novamente
sudo nginx -t
sudo systemctl restart nginx

# 🔹 Configura renovação automática do certificado SSL sem afetar outras renovações
(crontab -l 2>/dev/null; echo "0 0 * * * certbot renew --quiet && systemctl restart nginx") | sudo crontab -

echo "✅ Setup concluído! O Backend Flask (Bradesco) está rodando com HTTPS na porta 5001."