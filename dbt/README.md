# 📊 dbt Transformation Layer

This directory contains the dbt (data build tool) project for FinSight Analytics.

## 📁 Project Structure

```
dbt/
├── models/
│   ├── staging/          # 🥉 Bronze layer - Source data standardization
│   │   ├── sources.yml   # Source definitions
│   │   ├── stg_customers.sql
│   │   ├── stg_transactions.sql
│   │   └── stg_documents.sql
│   ├── intermediate/     # 🥈 Silver layer - Business logic
│   │   └── int_*.sql
│   └── marts/            # 🥇 Gold layer - Analytics-ready tables
│       ├── dim_customers.sql
│       ├── fct_transactions.sql
│       └── fct_credit_scores.sql
├── seeds/                # Static reference data
├── macros/               # Reusable SQL templates
├── tests/                # Data quality tests
├── snapshots/            # SCD Type 2 tracking
├── dbt_project.yml       # Project configuration
└── profiles.yml          # Connection profiles
```

## 🏃 Quick Start

```bash
# Install dbt
poetry install --with dbt

# Test database connection
cd dbt && dbt debug --profiles-dir .

# Run all models
dbt run --profiles-dir .

# Run tests
dbt test --profiles-dir .

# Generate documentation
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

## 🎯 Medallion Architecture

| Layer                     | Materialization | Purpose                             |
| ------------------------- | --------------- | ----------------------------------- |
| **Bronze (Staging)**      | View            | Raw data with light transformations |
| **Silver (Intermediate)** | Ephemeral       | Business logic, joins, aggregations |
| **Gold (Marts)**          | Table           | Analytics-ready dimensional models  |

## 📈 Key Metrics

The marts layer provides these business metrics:

**dim_customers**

- Total transactions, income, expenses
- Document verification status
- Customer lifetime value indicators

**fct_transactions**

- Enriched transaction data
- Time dimensions for trend analysis
- Amount bucketing for segmentation

**fct_credit_scores**

- Score history and trends
- Risk categorization
- Approval rate tracking

## 🧪 Testing

```bash
# Run all tests
dbt test

# Run specific model tests
dbt test --select stg_customers

# Run data freshness checks
dbt source freshness
```

## 📚 Resources

- [dbt Documentation](https://docs.getdbt.com/)
- [Best Practices](https://docs.getdbt.com/guides/best-practices)
