#!/bin/bash
set -euo pipefail

exec > /var/log/user-data.log 2>&1

yum update -y
yum install -y docker git

systemctl enable docker
systemctl start docker
usermod -aG docker ec2-user

COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep '"tag_name"' | cut -d'"' -f4)
curl -L "https://github.com/docker/compose/releases/download/$${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

cd /home/ec2-user
git clone "https://github.com/${github_repo}.git" app
cd app

cat > .env <<EOF
DATABASE_URL=postgresql+asyncpg://${db_username}:${db_password}@${db_host}:${db_port}/${db_name}
POSTGRES_HOST=${db_host}
POSTGRES_PORT=${db_port}
POSTGRES_DB=${db_name}
POSTGRES_USER=${db_username}
POSTGRES_PASSWORD=${db_password}
ENVIRONMENT=production
EOF

chown -R ec2-user:ec2-user /home/ec2-user/app
docker-compose up -d
