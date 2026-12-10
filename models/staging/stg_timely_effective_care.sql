-- One row per hospital per measure. Cleans types and splits Score.
with source as (

    select * from {{ source('cms_raw', 'timely_effective_care') }}

),

cleaned as (

    select
        facility_id,
        condition,
        measure_id,
        measure_name,

        -- numeric scores; text like 'Not Available' becomes NULL
        try_cast(score as double)                          as score_value,

        -- EDV reports a size category instead of a number
        case when measure_id = 'EDV' and score <> 'Not Available' then score end as score_category,

        score = 'Not Available'                            as is_not_available,
        try_cast(_sample as integer)                        as sample_size,
        nullif(footnote, '')                               as footnote,

        try_strptime(start_date, '%m/%d/%Y')::date         as period_start,
        try_strptime(end_date, '%m/%d/%Y')::date           as period_end,

        cast(cms_release as date)                          as cms_release,
        source_file

    from source

)

select * from cleaned