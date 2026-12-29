
insert into gold.dimconstructor (
    constructorid,
    constructorref,
    constructor_name,
    constructor_nationality,
    url_constructors
)
select distinct on (constructorid)
    constructorid,
    constructorref,
    constructor_name,
    constructor_nationality,
    url_constructors
from silver.formula1_clean
where constructorid is not null
order by constructorid

on conflict (constructorid)
do update set
    constructorref = excluded.constructorref,
    constructor_name = excluded.constructor_name,
    constructor_nationality = excluded.constructor_nationality,
    url_constructors = excluded.url_constructors;
