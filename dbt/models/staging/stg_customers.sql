{{
    config(
        materialized='view',
        tags=['staging', 'bronze']
    )
}}

/*
    Staging model for customers
    Bronze layer - Light transformations from raw source

    Purpose:
    - Standardize column naming
    - Cast data types
    - Add source tracking metadata
*/

with source as (
    select * from {{ source('raw', 'customers') }}
),

staged as (
    select
        -- Primary key
        id as customer_id,

        -- Attributes
        trim(name) as customer_name,
        lower(trim(email)) as email,
        regexp_replace(document_number, '[^0-9]', '', 'g') as document_number,
        phone,

        -- Derived fields
        case
            when length(regexp_replace(document_number, '[^0-9]', '', 'g')) = 14
            then 'CNPJ'
            else 'CPF'
        end as document_type,

        case
            when length(regexp_replace(document_number, '[^0-9]', '', 'g')) = 14
            then true
            else false
        end as is_company,

        -- Status
        coalesce(is_active, true) as is_active,

        -- Timestamps
        created_at,
        updated_at,

        -- Metadata
        current_timestamp as _loaded_at,
        'raw.customers' as _source

    from source
    where id is not null
)

select * from staged
