-- One row per hospital per measure. Complication and mortality rates with confidence intervals.
with source as (

    select * from {{ source('cms_raw', 'complications_deaths') }}

),

cleaned as (

    select
        facility_id,
        measure_id,
        measure_name,        
        try_cast(score as double)                          as score_value,
        score = 'Not Available'                            as is_not_available,
        try_strptime(start_date, '%m/%d/%Y')::date         as period_start,
        try_strptime(end_date, '%m/%d/%Y')::date           as period_end,
        try_cast(denominator as integer),
        try_cast(lower_estimate as integer),
        try_cast(lower_estimate as integer),
        nullif(footnote, ''),
        compared_to_national,
        case
        when compared_to_national like 'Better%' then 'better'
        when compared_to_national like 'No Different%' then 'no_different'
        when compared_to_national like 'Worse%' then 'worse'
        when compared_to_national like 'Number of Cases Too Small%' then 'too_few_cases'
        when compared_to_national like 'Not Available%' then 'not_available'
        else 'unmapped'
        end as comparison_category,
        cast(cms_release as date)                          as cms_release,
        source_file

    from source

)

select * from cleaned