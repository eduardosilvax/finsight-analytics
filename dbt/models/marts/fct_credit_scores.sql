{{
    config(
        materialized='table',
        tags=['marts', 'gold', 'fact']
    )
}}

/*
    Credit Score Fact Table
    Gold layer - Credit score analytics

    Tracks credit score history and metrics
*/

with scores as (
    select
        id as score_id,
        customer_id,
        score,
        risk_level,
        income_score,
        payment_history_score,
        debt_ratio_score,
        document_score,
        analysis_summary,
        recommendations,
        calculated_at,
        expires_at,
        created_at
    from {{ source('raw', 'credit_scores') }}
),

customers as (
    select
        customer_id,
        customer_name,
        is_company
    from {{ ref('stg_customers') }}
),

-- Get previous score for trend analysis
score_with_lag as (
    select
        *,
        lag(score) over (partition by customer_id order by calculated_at) as previous_score,
        lag(calculated_at) over (partition by customer_id order by calculated_at) as previous_calculated_at,
        row_number() over (partition by customer_id order by calculated_at desc) as score_rank
    from scores
),

final as (
    select
        -- Keys
        s.score_id,
        s.customer_id,

        -- Customer context
        c.customer_name,
        c.is_company,

        -- Score details
        s.score,
        s.risk_level,

        -- Score components
        s.income_score,
        s.payment_history_score,
        s.debt_ratio_score,
        s.document_score,

        -- AI analysis
        s.analysis_summary,
        s.recommendations,

        -- Score categories
        case
            when s.score >= 800 then 'Excelente'
            when s.score >= 600 then 'Bom'
            when s.score >= 400 then 'Regular'
            when s.score >= 200 then 'Ruim'
            else 'Muito Ruim'
        end as score_category,

        -- Approval flag
        case when s.score >= {{ var('credit_score_threshold', 600) }} then true else false end as is_approved,

        -- High risk flag
        case when s.score < {{ var('high_risk_threshold', 400) }} then true else false end as is_high_risk,

        -- Trend analysis
        s.previous_score,
        s.score - coalesce(s.previous_score, s.score) as score_change,
        case
            when s.previous_score is null then 'first_score'
            when s.score > s.previous_score then 'improving'
            when s.score < s.previous_score then 'declining'
            else 'stable'
        end as score_trend,

        -- Is latest flag
        case when s.score_rank = 1 then true else false end as is_latest_score,

        -- Timestamps
        s.calculated_at,
        s.expires_at,
        s.previous_calculated_at,
        case
            when s.previous_calculated_at is not null
            then extract(day from s.calculated_at - s.previous_calculated_at)::int
            else null
        end as days_since_last_score,

        -- Metadata
        s.created_at,
        current_timestamp as _updated_at

    from score_with_lag s
    left join customers c on s.customer_id = c.customer_id
)

select * from final
