{{
    config(
        materialized='table',
        tags=['marts', 'gold', 'fact']
    )
}}

/*
    Transaction fact table
    Gold layer - Analytical transaction data

    Enriched with customer context and time dimensions
*/

with transactions as (
    select * from {{ ref('stg_transactions') }}
),

customers as (
    select
        customer_id,
        customer_name,
        is_company
    from {{ ref('stg_customers') }}
),

final as (
    select
        -- Transaction key
        t.transaction_id,

        -- Foreign keys
        t.customer_id,

        -- Customer context (for denormalized analytics)
        c.customer_name,
        c.is_company,

        -- Transaction details
        t.transaction_type,
        t.amount_brl,
        t.currency,
        t.description,
        t.category,
        t.merchant,
        t.reference_id,

        -- Classification
        t.is_income,
        t.is_expense,

        -- Date dimensions
        t.transaction_date,
        t.transaction_date_day,
        t.transaction_week,
        t.transaction_month,
        t.transaction_year,
        t.transaction_month_num,
        t.day_of_week,

        -- Day of week name
        case t.day_of_week
            when 0 then 'Sunday'
            when 1 then 'Monday'
            when 2 then 'Tuesday'
            when 3 then 'Wednesday'
            when 4 then 'Thursday'
            when 5 then 'Friday'
            when 6 then 'Saturday'
        end as day_of_week_name,

        -- Month name
        to_char(t.transaction_date, 'Month') as month_name,

        -- Is weekend flag
        case when t.day_of_week in (0, 6) then true else false end as is_weekend,

        -- Amount buckets for analysis
        case
            when t.amount_brl < 100 then 'micro'
            when t.amount_brl < 500 then 'small'
            when t.amount_brl < 2000 then 'medium'
            when t.amount_brl < 10000 then 'large'
            else 'xlarge'
        end as amount_bucket,

        -- Metadata
        t.created_at,
        current_timestamp as _updated_at

    from transactions t
    left join customers c on t.customer_id = c.customer_id
)

select * from final
