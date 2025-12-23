{{
    config(
        materialized='view',
        tags=['staging', 'bronze']
    )
}}

/*
    Staging model for documents
    Bronze layer - Light transformations from raw source
*/

with source as (
    select * from {{ source('raw', 'documents') }}
),

staged as (
    select
        -- Primary key
        id as document_id,

        -- Foreign key
        customer_id,

        -- Document details
        upper(type) as document_type,
        filename,
        file_path,
        file_size,
        mime_type,
        lower(status) as processing_status,

        -- Extracted data (JSON)
        extracted_data,
        embedding_id,

        -- Derived fields
        case
            when status = 'processed' then true
            else false
        end as is_processed,

        case
            when status = 'failed' then true
            else false
        end as has_error,

        -- Timestamps
        created_at as uploaded_at,
        updated_at as processed_at,

        -- Metadata
        current_timestamp as _loaded_at,
        'raw.documents' as _source

    from source
    where id is not null
)

select * from staged
