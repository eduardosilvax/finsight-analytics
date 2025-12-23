{{
    config(
        materialized='table',
        tags=['marts', 'gold', 'dimension']
    )
}}

/*
    Customer dimension table
    Gold layer - Business-ready customer entity

    Combines customer attributes with aggregated metrics
*/

with customers as (
    select * from {{ ref('stg_customers') }}
),

transactions as (
    select * from {{ ref('stg_transactions') }}
),

documents as (
    select * from {{ ref('stg_documents') }}
),

-- Aggregate transaction metrics per customer
transaction_metrics as (
    select
        customer_id,

        -- Transaction counts
        count(*) as total_transactions,
        count(case when is_income then 1 end) as income_transactions,
        count(case when is_expense then 1 end) as expense_transactions,

        -- Amounts
        sum(case when is_income then amount_brl else 0 end) as total_income,
        sum(case when is_expense then amount_brl else 0 end) as total_expenses,
        avg(amount_brl) as avg_transaction_amount,

        -- Date range
        min(transaction_date) as first_transaction_at,
        max(transaction_date) as last_transaction_at,

        -- Activity
        count(distinct transaction_month) as active_months

    from transactions
    group by 1
),

-- Aggregate document metrics per customer
document_metrics as (
    select
        customer_id,
        count(*) as total_documents,
        count(case when is_processed then 1 end) as processed_documents,
        count(distinct document_type) as document_type_count

    from documents
    group by 1
),

final as (
    select
        -- Customer identity
        c.customer_id,
        c.customer_name,
        c.email,
        c.document_number,
        c.document_type,
        c.is_company,
        c.is_active,

        -- Transaction metrics
        coalesce(t.total_transactions, 0) as total_transactions,
        coalesce(t.income_transactions, 0) as income_transactions,
        coalesce(t.expense_transactions, 0) as expense_transactions,
        coalesce(t.total_income, 0) as total_income,
        coalesce(t.total_expenses, 0) as total_expenses,
        coalesce(t.avg_transaction_amount, 0) as avg_transaction_amount,
        t.first_transaction_at,
        t.last_transaction_at,
        coalesce(t.active_months, 0) as active_months,

        -- Derived metrics
        case
            when t.total_income > 0
            then round((t.total_expenses / t.total_income * 100), 2)
            else null
        end as expense_to_income_ratio,

        -- Document metrics
        coalesce(d.total_documents, 0) as total_documents,
        coalesce(d.processed_documents, 0) as processed_documents,
        coalesce(d.document_type_count, 0) as document_type_count,

        -- Customer lifecycle
        c.created_at as customer_since,
        extract(day from current_timestamp - c.created_at)::int as customer_age_days,

        -- Timestamp
        current_timestamp as _updated_at

    from customers c
    left join transaction_metrics t on c.customer_id = t.customer_id
    left join document_metrics d on c.customer_id = d.customer_id
)

select * from final
