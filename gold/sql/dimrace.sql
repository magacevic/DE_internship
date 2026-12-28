
insert into gold.dimrace (
    raceid,
    circuitid,
    race_year,
    race_round,
    grand_prix_name,
    race_date,
    time_races,
    gp_url,
    quali_date
)
select distinct on (raceid)
    raceid,
    circuitid,
    race_year,
    race_round,
    grand_prix_name,
    race_date::date,
    time_races,
    gp_url,
    quali_date::date
from silver.formula1_clean
where raceid is not null
order by raceid

on conflict (raceid)
do update set
    circuitid = excluded.circuitid,
    race_year = excluded.race_year,
    race_round = excluded.race_round,
    grand_prix_name = excluded.grand_prix_name,
    race_date = excluded.race_date,
    time_races = excluded.time_races,
    gp_url = excluded.gp_url,
    quali_date = excluded.quali_date;
