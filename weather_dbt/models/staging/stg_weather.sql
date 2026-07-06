with source as (
    select * from main.raw_weather
),

renamed as (
    select
        city,
        latitude,
        longitude,
        fetched_at::timestamp                   as fetched_at,
        temperature_c,
        humidity_pct,
        wind_speed_kmh,
        precipitation_mm,
        weather_code,
        case weather_code
            when 0  then 'Clear sky'
            when 1  then 'Mainly clear'
            when 2  then 'Partly cloudy'
            when 3  then 'Overcast'
            when 45 then 'Foggy'
            when 51 then 'Light drizzle'
            when 61 then 'Slight rain'
            when 63 then 'Moderate rain'
            when 65 then 'Heavy rain'
            when 71 then 'Slight snow'
            when 80 then 'Slight showers'
            when 95 then 'Thunderstorm'
            else 'Unknown (' || weather_code::varchar || ')'
        end                                     as weather_description
    from source
)

select * from renamed
