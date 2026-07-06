with weather as (
    select * from {{ ref('stg_weather') }}
),

city_stats as (
    select
        city,
        latitude,
        longitude,

        -- Latest observation
        max(fetched_at)                             as last_updated_at,
        last(temperature_c order by fetched_at)     as current_temperature_c,
        last(humidity_pct order by fetched_at)      as current_humidity_pct,
        last(wind_speed_kmh order by fetched_at)    as current_wind_speed_kmh,
        last(precipitation_mm order by fetched_at)  as current_precipitation_mm,
        last(weather_description order by fetched_at) as current_weather_description,

        -- Historical stats
        round(avg(temperature_c), 2)                as avg_temperature_c,
        min(temperature_c)                          as min_temperature_c,
        max(temperature_c)                          as max_temperature_c,
        round(avg(humidity_pct), 1)                 as avg_humidity_pct,
        round(avg(wind_speed_kmh), 1)               as avg_wind_speed_kmh,
        sum(precipitation_mm)                       as total_precipitation_mm,
        count(*)                                    as observation_count

    from weather
    group by city, latitude, longitude
)

select * from city_stats
