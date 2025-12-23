# 🚀 Deploy AWS - Guia Gratuito (Free Tier)

Este guia mostra como fazer deploy do FinSight Analytics na AWS usando **apenas recursos gratuitos**.

---

## 📋 Pré-requisitos

1. **Conta AWS** - [Criar conta gratuita](https://aws.amazon.com/free/)
2. **AWS CLI** - [Instalar](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
3. **Docker** instalado localmente
4. **Git** para versionamento

---

## 💰 Recursos Gratuitos da AWS (12 meses)

| Serviço         | Free Tier            | Nosso Uso       |
| --------------- | -------------------- | --------------- |
| **EC2**         | 750h/mês t2.micro    | Dashboard + API |
| **RDS**         | 750h/mês db.t2.micro | PostgreSQL      |
| **ElastiCache** | 750h/mês t2.micro    | Redis           |
| **S3**          | 5GB storage          | Documentos      |
| **ECR**         | 500MB storage        | Docker images   |

> ⚠️ Após 12 meses, estes recursos passam a ser cobrados!

---

## 🛠️ Passo a Passo

### 1. Configurar AWS CLI

```bash
# Instalar AWS CLI
brew install awscli  # macOS
# ou: pip install awscli

# Configurar credenciais
aws configure
# AWS Access Key ID: [sua-key]
# AWS Secret Access Key: [seu-secret]
# Default region: us-east-1
# Output format: json
```

### 2. Criar VPC e Subnets

```bash
# Criar VPC
aws ec2 create-vpc --cidr-block 10.0.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=finsight-vpc}]'

{
    "Vpc": {
        "OwnerId": "035842752567",
        "InstanceTenancy": "default",
        "Ipv6CidrBlockAssociationSet": [],
        "CidrBlockAssociationSet": [
            {
                "AssociationId": "vpc-cidr-assoc-0277de2342959cd4a",
                "CidrBlock": "10.0.0.0/16",
                "CidrBlockState": {
                    "State": "associated"
                }
            }
        ],
        "IsDefault": false,
        "Tags": [
            {
                "Key": "Name",
                "Value": "finsight-vpc"
            }
        ],
        "VpcId": "vpc-0e48af6bf6743e423",
        "State": "pending",
        "CidrBlock": "10.0.0.0/16",
        "DhcpOptionsId": "dopt-04150fc00069990fb"
    }
}
(END)


# Anotar o VpcId retornado
```

### 3. Criar RDS PostgreSQL (Free Tier)

```bash
# Criar Security Group
aws ec2 create-security-group \
  --group-name finsight-db-sg \
  --description "FinSight Database" \
  --vpc-id <VPC_ID>

  {
    "GroupId": "sg-0c6741d3193210099",
    "SecurityGroupArn": "arn:aws:ec2:us-east-1:035842752567:security-group/sg-0c6741d3193210099"
}

# Permitir conexão Postgres
aws ec2 authorize-security-group-ingress \
  --group-id sg-0c6741d3193210099 \
  --protocol tcp \
  --port 5432 \
  --cidr 0.0.0.0/0

  {
    "Return": true,
    "SecurityGroupRules": [
        {
            "SecurityGroupRuleId": "sgr-020beb65ade866c2b",
            "GroupId": "sg-0c6741d3193210099",
            "GroupOwnerId": "035842752567",
            "IsEgress": false,
            "IpProtocol": "tcp",
            "FromPort": 5432,
            "ToPort": 5432,
            "CidrIpv4": "0.0.0.0/0",
            "SecurityGroupRuleArn": "arn:aws:ec2:us-east-1:035842752567:security-group-rule/sgr-020beb65ade866c2b"
        }
    ]
}

# Criar instância RDS
aws rds create-db-instance \
  --db-instance-identifier finsight-db \
  --db-instance-class db.t2.micro \
  --engine postgres \
  --engine-version 15 \
  --master-username finsight \
  --master-user-password SuaSenhaForte123! \
  --allocated-storage 20 \
  --no-multi-az \
  --publicly-accessible \
  --db-name finsight_db
```

### 4. Criar S3 Bucket para Documentos

```bash
# Criar bucket (nome deve ser único globalmente)
aws s3 mb s3://finsight-documents-<seu-id-unico>

# Bloquear acesso público
aws s3api put-public-access-block \
  --bucket finsight-documents-<seu-id-unico> \
  --public-access-block-configuration \
  "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
```

### 5. Deploy com EC2 (Free Tier)

```bash
# Criar Key Pair
aws ec2 create-key-pair --key-name finsight-key --query 'KeyMaterial' --output text > finsight-key.pem
chmod 400 finsight-key.pem

# Criar EC2 t2.micro (free tier)
aws ec2 run-instances \
  --image-id ami-0c7217cdde317cfec \
  --instance-type t2.micro \
  --key-name finsight-key \
  --security-group-ids <SG_ID> \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=finsight-app}]'
```

### 6. Configurar EC2

```bash
# Conectar via SSH
ssh -i finsight-key.pem ec2-user@<EC2_PUBLIC_IP>

# Instalar Docker
sudo yum update -y
sudo amazon-linux-extras install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clonar repositório
git clone https://github.com/SEU_USER/finsight-analytics.git
cd finsight-analytics

# Configurar .env com credenciais AWS
nano .env
# DATABASE_URL=postgresql://finsight:SuaSenhaForte123!@<RDS_ENDPOINT>:5432/finsight_db
# S3_BUCKET=finsight-documents-<seu-id>
# AWS_REGION=us-east-1

# Subir aplicação
docker-compose -f infrastructure/docker/docker-compose.yml up -d
```

### 7. Configurar Elastic IP (IP fixo gratuito)

```bash
# Alocar IP elástico
aws ec2 allocate-address

# Associar ao EC2
aws ec2 associate-address --instance-id <INSTANCE_ID> --allocation-id <ALLOCATION_ID>
```

---

## ✅ Verificação

```bash
# Testar conexão
curl http://<ELASTIC_IP>:8501  # Dashboard
curl http://<ELASTIC_IP>:8000/health  # API
```

---

## 🔒 Segurança (Importante!)

1. **Nunca** committar credenciais no Git
2. Usar **Secrets Manager** para senhas
3. Restringir Security Groups apenas a IPs necessários
4. Ativar **MFA** na conta AWS
5. Configurar **Budget Alerts** para evitar surpresas

---

## 💡 Alternativas 100% Gratuitas

Se quiser evitar AWS totalmente (sem risco de cobrança):

| Serviço      | Plataforma                                    | Free Tier           |
| ------------ | --------------------------------------------- | ------------------- |
| **Backend**  | [Railway](https://railway.app)                | $5/mês crédito      |
| **Backend**  | [Render](https://render.com)                  | 750h/mês            |
| **Database** | [Supabase](https://supabase.com)              | 500MB Postgres      |
| **Database** | [Neon](https://neon.tech)                     | Postgres serverless |
| **Frontend** | [Streamlit Cloud](https://streamlit.io/cloud) | Gratuito (public)   |
| **Storage**  | [Cloudflare R2](https://cloudflare.com)       | 10GB/mês            |

### Deploy Gratuito com Streamlit Cloud

```bash
# 1. Push para GitHub
git push origin main

# 2. Ir para https://share.streamlit.io
# 3. Conectar repositório GitHub
# 4. Selecionar src/streamlit/app.py
# 5. Configurar secrets no Streamlit Cloud
# 6. Deploy automático!
```

---

## 🚫 Para Evitar Cobranças

1. **Definir Budget Alert:**

   ```bash
   # No AWS Console: Billing → Budgets → Create Budget
   # Definir alerta para $1 ou $5
   ```

2. **Monitorar Free Tier:**

   - AWS Console → Billing → Free Tier Usage

3. **Desligar quando não usar:**

   ```bash
   aws ec2 stop-instances --instance-ids <INSTANCE_ID>
   ```

4. **Para deletar tudo:**
   ```bash
   aws ec2 terminate-instances --instance-ids <INSTANCE_ID>
   aws rds delete-db-instance --db-instance-identifier finsight-db --skip-final-snapshot
   aws s3 rb s3://finsight-documents-<id> --force
   ```

---

**💡 Dica:** Para portfolio, usar **Streamlit Cloud** é a opção mais simples e 100% gratuita!
