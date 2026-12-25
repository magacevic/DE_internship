
insert into gold.dimcircuit (
    circuitid,
    circuitref,
    circuit_name,
    race_location,
    country,
    lat,
    lng,
    alt,
    circuit_url
)
select distinct on (circuitid)
    circuitid,
    circuitref,
    circuit_name,
    race_location,
    country,
    lat,
    lng,
    alt,
    circuit_url
from silver.formula1_clean
where circuitid is not null
order by circuitid;
