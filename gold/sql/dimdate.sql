insert into gold.dimdate (
    date_id,
    year,
    month,
    day,
    season
)
select distinct
    race_date::date as date_id,
    extract(year from race_date)::integer as year,
    extract(month from race_date)::integer as month,
    extract(day from race_date)::integer as day,
    case
        when extract(month from race_date) in (12, 1, 2)
            then 'Winter'
        when extract(month from race_date) in (3, 4, 5)
            then 'Spring'
        when extract(month from race_date) in (6, 7, 8)
            then 'Summer'
        when extract(month from race_date) in (9, 10, 11)
            then 'Autumn'
    end as season
from silver.formula1_clean
where race_date is not null
order by date_id

on conflict (date_id) do nothing;