-- One row per hospital. Descriptive details plus the overall star rating.
with source as (

    select * from {{ source('cms_raw', 'hospital_general_info') }}

),

cleaned as (

    select
        facility_id,
        facility_name,
        address,
        citytown                                           as city,
        state,
        zip_code,
        countyparish                                       as county,
        hospital_type,
        hospital_ownership,
        emergency_services = 'Yes'                         as has_emergency_services,

        -- 1 to 5 stars; 'Not Available' becomes NULL
        try_cast(hospital_overall_rating as integer)       as overall_rating,
        nullif(hospital_overall_rating_footnote, '')       as overall_rating_footnote,

        cast(cms_release as date)                          as cms_release,
        source_file

    from source

)

select * from cleaned