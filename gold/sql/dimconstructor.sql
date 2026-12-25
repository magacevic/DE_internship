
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
order by constructorid;
