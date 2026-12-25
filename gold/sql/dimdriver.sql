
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
order by driverid;
