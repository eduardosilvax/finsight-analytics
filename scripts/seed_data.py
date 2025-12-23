"""
FinSight Analytics - Database Seeding Script

Generates realistic synthetic financial data and inserts into PostgreSQL.
Can also export to JSON files for backup/testing.
"""
import random
import json
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4
import os
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from faker import Faker
except ImportError:
    print("❌ Faker not installed. Run: pip install faker")
    sys.exit(1)

fake = Faker("pt_BR")

# Brazilian first and last names for more realistic data
FIRST_NAMES = [
    "João", "Maria", "José", "Ana", "Pedro", "Francisca", "Carlos", "Adriana",
    "Paulo", "Juliana", "Lucas", "Fernanda", "Marcos", "Patricia", "Luiz",
    "Camila", "Gabriel", "Beatriz", "Rafael", "Amanda", "Bruno", "Larissa"
]

LAST_NAMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Costa", "Ferreira",
    "Rodrigues", "Almeida", "Nascimento", "Carvalho", "Araújo", "Ribeiro", "Gomes",
    "Martins", "Barbosa", "Moreira", "Mendes", "Cavalcante"
]


def generate_cpf() -> str:
    """Generate a valid-looking CPF (Brazilian ID)."""
    nums = [random.randint(0, 9) for _ in range(9)]
    # Simple checksum (not fully valid, but looks real)
    nums.append(random.randint(0, 9))
    nums.append(random.randint(0, 9))
    return f"{nums[0]}{nums[1]}{nums[2]}.{nums[3]}{nums[4]}{nums[5]}.{nums[6]}{nums[7]}{nums[8]}-{nums[9]}{nums[10]}"


def generate_cnpj() -> str:
    """Generate a valid-looking CNPJ (Brazilian company ID)."""
    nums = [random.randint(0, 9) for _ in range(12)]
    nums.append(random.randint(0, 9))
    nums.append(random.randint(0, 9))
    return f"{nums[0]}{nums[1]}.{nums[2]}{nums[3]}{nums[4]}.{nums[5]}{nums[6]}{nums[7]}/0001-{nums[12]}{nums[13]}"


def generate_customers(n: int = 50) -> list[dict]:
    """Generate sample customer data with realistic Brazilian names."""
    customers = []
    
    for i in range(n):
        is_company = random.random() < 0.15  # 15% companies
        
        if is_company:
            company_types = ["LTDA", "S.A.", "ME", "EPP", "EIRELI"]
            sectors = ["Tech", "Comércio", "Serviços", "Indústria", "Consultoria"]
            name = f"{random.choice(LAST_NAMES)} {random.choice(sectors)} {random.choice(company_types)}"
            document = generate_cnpj()
            birth_date = None
        else:
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            name = f"{first} {last}"
            document = generate_cpf()
            birth_date = fake.date_of_birth(minimum_age=21, maximum_age=65).isoformat()
        
        # Brazilian cities
        cities = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Porto Alegre", 
                  "Salvador", "Brasília", "Fortaleza", "Recife", "Campinas"]
        states = {"São Paulo": "SP", "Rio de Janeiro": "RJ", "Belo Horizonte": "MG", 
                  "Curitiba": "PR", "Porto Alegre": "RS", "Salvador": "BA", 
                  "Brasília": "DF", "Fortaleza": "CE", "Recife": "PE", "Campinas": "SP"}
        city = random.choice(cities)
        
        # Monthly income estimation for scoring
        income_brackets = [3000, 5000, 8000, 12000, 18000, 25000, 40000]
        monthly_income = random.choice(income_brackets) + random.randint(-500, 500)
        
        customer = {
            "id": str(uuid4()),
            "name": name,
            "email": f"{name.lower().replace(' ', '.').replace('ã', 'a').replace('é', 'e')}@email.com",
            "document_number": document.replace(".", "").replace("-", "").replace("/", ""),
            "phone": f"+55{random.randint(11, 99)}{random.randint(900000000, 999999999)}",
            "birth_date": birth_date,
            "address": {
                "street": f"Rua {random.choice(LAST_NAMES)}, {random.randint(1, 2000)}",
                "neighborhood": fake.bairro() if hasattr(fake, 'bairro') else "Centro",
                "city": city,
                "state": states[city],
                "zip_code": f"{random.randint(10000, 99999)}-{random.randint(100, 999)}",
            },
            "monthly_income": monthly_income,
            "is_active": random.random() > 0.08,  # 92% active
            "created_at": fake.date_time_between(start_date="-2y", end_date="-1m").isoformat(),
        }
        customers.append(customer)
    
    return customers


def generate_transactions(customers: list[dict], months: int = 6) -> list[dict]:
    """Generate realistic transaction patterns per customer."""
    
    categories_debit = {
        "moradia": (800, 3500),      # Rent/mortgage
        "alimentação": (400, 1500),   # Food
        "transporte": (150, 800),     # Transport
        "saúde": (50, 500),           # Health
        "educação": (100, 2000),      # Education
        "lazer": (50, 600),           # Entertainment
        "utilidades": (150, 500),     # Utilities (water, electricity)
        "outros": (20, 300),          # Others
    }
    
    merchants = {
        "alimentação": ["Supermercado Extra", "Carrefour", "iFood", "Rappi", "Padaria Local"],
        "transporte": ["Uber", "99", "Shell", "Petrobras", "CPTM/Metro"],
        "lazer": ["Netflix", "Spotify", "Cinema", "Amazon Prime", "HBO Max"],
        "utilidades": ["Enel", "Sabesp", "Comgás", "Vivo", "Claro"],
    }
    
    transactions = []
    
    for customer in customers:
        monthly_income = customer.get("monthly_income", 5000)
        
        # Generate transactions for each month
        start_date = datetime.now() - timedelta(days=months * 30)
        
        for month in range(months):
            month_start = start_date + timedelta(days=month * 30)
            
            # Salary credit (monthly)
            if random.random() > 0.1:  # 90% chance of salary
                salary_date = month_start + timedelta(days=random.randint(1, 5))
                transactions.append({
                    "id": str(uuid4()),
                    "customer_id": customer["id"],
                    "type": "credit",
                    "amount": round(monthly_income * random.uniform(0.95, 1.05), 2),
                    "currency": "BRL",
                    "description": "Crédito Salário",
                    "category": "salário",
                    "merchant": None,
                    "transaction_date": salary_date.isoformat(),
                })
            
            # Monthly expenses
            for category, (min_val, max_val) in categories_debit.items():
                # Scale expenses to income level
                expense_factor = monthly_income / 8000
                num_txns = random.randint(1, 4) if category in ["alimentação", "transporte"] else random.randint(0, 2)
                
                for _ in range(num_txns):
                    amount = round(random.uniform(min_val, max_val) * expense_factor, 2)
                    txn_date = month_start + timedelta(days=random.randint(0, 28))
                    
                    transactions.append({
                        "id": str(uuid4()),
                        "customer_id": customer["id"],
                        "type": "debit",
                        "amount": min(amount, monthly_income * 0.3),  # Cap at 30% of income per txn
                        "currency": "BRL",
                        "description": f"Pagamento {category.title()}",
                        "category": category,
                        "merchant": random.choice(merchants.get(category, [None])),
                        "transaction_date": txn_date.isoformat(),
                    })
            
            # Occasional transfers
            if random.random() < 0.3:
                transactions.append({
                    "id": str(uuid4()),
                    "customer_id": customer["id"],
                    "type": random.choice(["transfer_in", "transfer_out"]),
                    "amount": round(random.uniform(100, 2000), 2),
                    "currency": "BRL",
                    "description": "Transferência PIX",
                    "category": "transferência",
                    "merchant": None,
                    "transaction_date": (month_start + timedelta(days=random.randint(0, 28))).isoformat(),
                })
    
    return transactions


def calculate_score_from_data(customer: dict, transactions: list[dict]) -> dict:
    """Calculate a realistic credit score based on transaction patterns."""
    customer_txns = [t for t in transactions if t["customer_id"] == customer["id"]]
    
    income = customer.get("monthly_income", 5000)
    
    # Calculate metrics
    total_credits = sum(t["amount"] for t in customer_txns if t["type"] == "credit")
    total_debits = sum(t["amount"] for t in customer_txns if t["type"] == "debit")
    
    # Score components (0-100 each)
    income_score = min(100, (income / 200))  # Higher income = better
    
    # Payment consistency (do they have regular credits?)
    credit_months = len(set(t["transaction_date"][:7] for t in customer_txns if t["type"] == "credit"))
    payment_history_score = min(100, credit_months * 20)
    
    # Debt ratio
    if total_credits > 0:
        debt_ratio = total_debits / total_credits
        debt_ratio_score = max(0, 100 - (debt_ratio * 50))
    else:
        debt_ratio_score = 50
    
    # Document score (random but weighted by activity)
    document_score = random.uniform(70, 95) if len(customer_txns) > 20 else random.uniform(40, 70)
    
    # Weighted final score (0-1000)
    final_score = int(
        (income_score * 0.25 +
         payment_history_score * 0.30 +
         debt_ratio_score * 0.25 +
         document_score * 0.20) * 10
    )
    final_score = min(1000, max(0, final_score + random.randint(-50, 50)))
    
    # Risk level
    if final_score >= 800:
        risk = "very_low"
    elif final_score >= 600:
        risk = "low"  
    elif final_score >= 400:
        risk = "medium"
    elif final_score >= 200:
        risk = "high"
    else:
        risk = "very_high"
    
    recommendations = []
    if payment_history_score < 60:
        recommendations.append("Manter pagamentos regulares para melhorar histórico")
    if debt_ratio_score < 50:
        recommendations.append("Considerar redução de gastos mensais")
    if document_score < 70:
        recommendations.append("Enviar documentos complementares para aumentar score")
    if income_score > 70:
        recommendations.append("Renda estável identificada - bom indicador")
    if not recommendations:
        recommendations.append("Excelente perfil financeiro - manter comportamento atual")
    
    return {
        "id": str(uuid4()),
        "customer_id": customer["id"],
        "score": final_score,
        "risk_level": risk,
        "income_score": round(income_score, 2),
        "payment_history_score": round(payment_history_score, 2),
        "debt_ratio_score": round(debt_ratio_score, 2),
        "document_score": round(document_score, 2),
        "analysis_summary": f"Score {final_score} ({risk}). {recommendations[0]}",
        "recommendations": recommendations,
        "calculated_at": datetime.utcnow().isoformat(),
        "expires_at": (datetime.utcnow() + timedelta(days=30)).isoformat(),
    }


def generate_documents(customers: list[dict]) -> list[dict]:
    """Generate document metadata for customers."""
    doc_types = [
        ("BANK_STATEMENT", "extrato_bancario"),
        ("INCOME_PROOF", "comprovante_renda"),
        ("TAX_RETURN", "declaracao_ir"),
        ("ID_DOCUMENT", "documento_identidade"),
        ("ADDRESS_PROOF", "comprovante_residencia"),
    ]
    
    documents = []
    
    for customer in customers:
        # Each customer has 1-4 documents
        num_docs = random.randint(1, 4)
        selected_types = random.sample(doc_types, min(num_docs, len(doc_types)))
        
        for doc_type, file_prefix in selected_types:
            doc = {
                "id": str(uuid4()),
                "customer_id": customer["id"],
                "type": doc_type,
                "filename": f"{file_prefix}_{customer['id'][:8]}.pdf",
                "file_path": f"documents/{customer['id'][:8]}/{file_prefix}.pdf",
                "file_size": random.randint(50000, 2000000),
                "mime_type": "application/pdf",
                "status": random.choices(
                    ["processed", "processing", "pending", "error"],
                    weights=[0.7, 0.1, 0.15, 0.05]
                )[0],
                "created_at": fake.date_time_between(start_date="-6m", end_date="now").isoformat(),
            }
            documents.append(doc)
    
    return documents


def save_to_json(data: dict, output_dir: Path):
    """Save generated data to JSON files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for name, records in data.items():
        filepath = output_dir / f"{name}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False, default=str)
        print(f"   📄 {filepath.name}: {len(records)} registros")


def insert_to_database(data: dict):
    """Insert data directly into PostgreSQL."""
    try:
        import psycopg2
        from psycopg2.extras import execute_values, Json
    except ImportError:
        print("⚠️  psycopg2 não instalado. Dados salvos apenas em JSON.")
        return False
    
    db_url = os.environ.get(
        "DATABASE_URL",
        "postgresql://finsight:finsight@localhost:5432/finsight_db"
    )
    
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        # Insert customers
        print("   📊 Inserindo customers...")
        for c in data["customers"]:
            cur.execute("""
                INSERT INTO customers (id, name, email, document_number, phone, birth_date, address, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                c["id"], c["name"], c["email"], c["document_number"],
                c["phone"], c.get("birth_date"), Json(c.get("address")),
                c["is_active"], c["created_at"], datetime.utcnow()
            ))
        
        # Insert transactions
        print("   💳 Inserindo transactions...")
        for t in data["transactions"]:
            cur.execute("""
                INSERT INTO transactions (id, customer_id, type, amount, currency, description, category, merchant, transaction_date, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                t["id"], t["customer_id"], t["type"], t["amount"], t["currency"],
                t["description"], t["category"], t.get("merchant"),
                t["transaction_date"], datetime.utcnow(), datetime.utcnow()
            ))
        
        # Insert credit scores
        print("   📈 Inserindo credit_scores...")
        for s in data["credit_scores"]:
            cur.execute("""
                INSERT INTO credit_scores (id, customer_id, score, risk_level, income_score, payment_history_score, debt_ratio_score, document_score, analysis_summary, recommendations, calculated_at, expires_at, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                s["id"], s["customer_id"], s["score"], s["risk_level"],
                s["income_score"], s["payment_history_score"],
                s["debt_ratio_score"], s["document_score"],
                s["analysis_summary"], Json(s["recommendations"]),
                s["calculated_at"], s["expires_at"], datetime.utcnow(), datetime.utcnow()
            ))
        
        # Insert documents
        print("   📄 Inserindo documents...")
        for d in data["documents"]:
            cur.execute("""
                INSERT INTO documents (id, customer_id, type, filename, file_path, file_size, mime_type, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                d["id"], d["customer_id"], d["type"], d["filename"],
                d["file_path"], d["file_size"], d["mime_type"],
                d["status"], d["created_at"], datetime.utcnow()
            ))
        
        conn.commit()
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"⚠️  Erro ao inserir no banco: {e}")
        return False


def main():
    """Generate and save sample data."""
    print("=" * 60)
    print("🏦 FinSight Analytics - Database Seeding")
    print("=" * 60)
    print()
    
    # Configuration
    NUM_CUSTOMERS = 50
    TRANSACTION_MONTHS = 6
    
    # Generate data
    print("📊 Gerando dados...")
    print(f"   Clientes: {NUM_CUSTOMERS}")
    
    customers = generate_customers(NUM_CUSTOMERS)
    print(f"   ✓ {len(customers)} clientes gerados")
    
    transactions = generate_transactions(customers, months=TRANSACTION_MONTHS)
    print(f"   ✓ {len(transactions)} transações geradas")
    
    credit_scores = [calculate_score_from_data(c, transactions) for c in customers]
    print(f"   ✓ {len(credit_scores)} scores calculados")
    
    documents = generate_documents(customers)
    print(f"   ✓ {len(documents)} documentos gerados")
    
    data = {
        "customers": customers,
        "transactions": transactions,
        "credit_scores": credit_scores,
        "documents": documents,
    }
    
    print()
    
    # Save to JSON
    print("💾 Salvando arquivos JSON...")
    output_dir = Path(__file__).parent.parent / "data" / "sample"
    save_to_json(data, output_dir)
    
    # Try to insert into database
    print()
    print("🗄️  Inserindo no PostgreSQL...")
    if insert_to_database(data):
        print("   ✓ Dados inseridos com sucesso!")
    
    print()
    print("=" * 60)
    print("✅ Seed data gerado com sucesso!")
    print(f"   📁 Arquivos JSON: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()
