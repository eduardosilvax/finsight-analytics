{{
    config(
        materialized='view',
        tags=['staging', 'bronze']
    )
}}

/*
    Staging model for transactions
    Bronze layer - Light transformations from raw source

    Purpose:
    - Standardize transaction types
    - Cast amounts to proper numeric
    - Extract date parts for analytics
*/

with source as (
    select * from {{ source('raw', 'transactions') }}
),

staged as (
    select
        -- Primary key
        id as transaction_id,

        -- Foreign key
        customer_id,

        -- Transaction details
        upper(type) as transaction_type,
        cast(amount as numeric(15, 2)) as amount_brl,
        coalesce(currency, 'BRL') as currency,
        description,
        category,
        merchant,
        reference_id,

        -- Derived flags
        case
            when type in ('credit', 'transfer_in', 'refund')
            then true
            else false
        end as is_income,

        case
            when type in ('debit', 'payment', 'transfer_out')
            then true
            else false
        end as is_expense,

        -- Date dimensions
        transaction_date,
        date_trunc('day', transaction_date)::date as transaction_date_day,
        date_trunc('week', transaction_date)::date as transaction_week,
        date_trunc('month', transaction_date)::date as transaction_month,
        extract(year from transaction_date)::int as transaction_year,
        extract(month from transaction_date)::int as transaction_month_num,
        extract(dow from transaction_date)::int as day_of_week,

        -- Timestamps
        created_at,

        -- Metadata
        current_timestamp as _loaded_at,
        'raw.transactions' as _source

    from source
    where id is not null
      and customer_id is not null
      and amount is not null
)

select * from staged
