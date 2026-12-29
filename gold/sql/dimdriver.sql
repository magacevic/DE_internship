
insert into gold.dimdriver (
    driverid,
    driverref,
    driver_code,
    forename,
    surname,
    dob,
    nationality,
    usual_number,
    url_driver
)
select distinct on (driverid)
    driverid,
    driverref,
    driver_code,
    forename,
    surname,
    dob::date,
    nationality,
    usual_number,
    url_driver
from silver.formula1_clean
where driverid is not null
order by driverid

on conflict(driverid)
do update set
    driverref = excluded.driverref,
    driver_code = excluded.driver_code,
    forename = excluded.forename,
    surname = excluded.surname,
    dob = excluded.dob,
    nationality = excluded.nationality,
    usual_number = excluded.usual_number,
    url_driver = excluded.url_driver;
