select city
from {{ ref('mart_weather') }}
where observation_count <= 0
