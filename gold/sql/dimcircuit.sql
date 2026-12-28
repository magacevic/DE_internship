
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
order by circuitid

on conflict (circuitid)
do update set
    circuitref = excluded.circuitref,
    circuit_name = excluded.circuit_name,
    race_location = excluded.race_location,
    country = excluded.country,
    lat = excluded.lat,
    lng = excluded.lng,
    alt = excluded.alt,
    circuit_url = excluded.circuit_url;