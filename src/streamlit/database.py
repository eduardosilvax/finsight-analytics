"""
FinSight Analytics - Database Connection for Streamlit

Simple sync database connection for Streamlit pages.
Uses psycopg2 for PostgreSQL connectivity.
"""
import os
import pandas as pd
from functools import lru_cache
from typing import Optional
import streamlit as st

# Connection string from environment or default
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://neondb_owner:npg_PKXjVvNHIg50@ep-rapid-credit-a40y3xty.us-east-1.aws.neon.tech/neondb?sslmode=require"
)


@st.cache_resource
def get_connection():
    """Get a cached database connection."""
    try:
        import psycopg2
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except ImportError:
        st.warning("psycopg2 não instalado. Usando dados mock.")
        return None
    except Exception as e:
        st.error(f"Erro ao conectar ao banco: {e}")
        return None


def query_df(sql: str, params: tuple = None) -> pd.DataFrame:
    """
    Execute SQL query and return DataFrame.
    
    Args:
        sql: SQL query string
        params: Optional query parameters
        
    Returns:
        pandas DataFrame with results
    """
    conn = get_connection()
    if conn is None:
        return pd.DataFrame()
    
    try:
        return pd.read_sql_query(sql, conn, params=params)
    except Exception as e:
        st.error(f"Erro na query: {e}")
        return pd.DataFrame()


def execute(sql: str, params: tuple = None) -> bool:
    """
    Execute SQL command (INSERT, UPDATE, DELETE).
    
    Args:
        sql: SQL command string
        params: Optional command parameters
        
    Returns:
        True if successful
    """
    conn = get_connection()
    if conn is None:
        return False
    
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"Erro ao executar comando: {e}")
        return False


# ===== Helper Functions =====

def get_customers(limit: int = 100) -> pd.DataFrame:
    """Get all customers."""
    return query_df(f"""
        SELECT id, name, email, document_number, phone, is_active, created_at
        FROM customers
        ORDER BY created_at DESC
        LIMIT {limit}
    """)


def get_customer_count() -> int:
    """Get total customer count."""
    df = query_df("SELECT COUNT(*) as count FROM customers")
    return int(df['count'].iloc[0]) if not df.empty else 0


def get_transactions(customer_id: str = None, limit: int = 100) -> pd.DataFrame:
    """Get transactions, optionally filtered by customer."""
    if customer_id:
        return query_df(f"""
            SELECT * FROM transactions 
            WHERE customer_id = %s
            ORDER BY transaction_date DESC
            LIMIT {limit}
        """, (customer_id,))
    return query_df(f"""
        SELECT * FROM transactions
        ORDER BY transaction_date DESC
        LIMIT {limit}
    """)


def get_transaction_count() -> int:
    """Get total transaction count."""
    df = query_df("SELECT COUNT(*) as count FROM transactions")
    return int(df['count'].iloc[0]) if not df.empty else 0


def get_credit_scores(limit: int = 100) -> pd.DataFrame:
    """Get credit scores with customer info."""
    return query_df(f"""
        SELECT 
            cs.id, cs.score, cs.risk_level, 
            cs.income_score, cs.payment_history_score, 
            cs.debt_ratio_score, cs.document_score,
            cs.calculated_at,
            c.name as customer_name, c.email as customer_email
        FROM credit_scores cs
        JOIN customers c ON cs.customer_id = c.id
        ORDER BY cs.calculated_at DESC
        LIMIT {limit}
    """)


def get_average_score() -> float:
    """Get average credit score."""
    df = query_df("SELECT AVG(score) as avg_score FROM credit_scores")
    return float(df['avg_score'].iloc[0]) if not df.empty and df['avg_score'].iloc[0] else 0.0


def get_score_distribution() -> pd.DataFrame:
    """Get score distribution by risk level."""
    return query_df("""
        SELECT risk_level, COUNT(*) as count
        FROM credit_scores
        GROUP BY risk_level
        ORDER BY count DESC
    """)


def get_transaction_summary() -> pd.DataFrame:
    """Get transaction summary by category."""
    return query_df("""
        SELECT 
            category,
            COUNT(*) as count,
            SUM(amount) as total,
            AVG(amount) as avg_amount
        FROM transactions
        GROUP BY category
        ORDER BY total DESC
    """)


def get_monthly_transactions() -> pd.DataFrame:
    """Get monthly transaction totals."""
    return query_df("""
        SELECT 
            DATE_TRUNC('month', transaction_date) as month,
            type,
            SUM(amount) as total
        FROM transactions
        GROUP BY DATE_TRUNC('month', transaction_date), type
        ORDER BY month
    """)
