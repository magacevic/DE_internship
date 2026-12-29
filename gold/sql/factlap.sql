truncate table gold.factlap;

insert into gold.factlap (
    driverid,
    raceid,
    lap,
    position_laptimes,
    milliseconds_laptimes
)
select distinct
    driverid,
    raceid,
    lap,
    position_laptimes,
    milliseconds_laptimes
from silver.formula1_clean
where driverid is not null
    and raceid is not null
    and lap is not null
order by raceid, driverid, lap;
