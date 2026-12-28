truncate table gold.factpitstop;

insert into gold.factpitstop (
    driverid,
    raceid,
    stop,
    lap_pitstops,
    milliseconds_pitstops
)
select distinct
    driverid,
    raceid,
    stop,
    lap_pitstops,
    milliseconds_pitstops
from silver.formula1_clean
where driverid is not null
    and raceid is not null
    and stop is not null
order by raceid, driverid, stop;
