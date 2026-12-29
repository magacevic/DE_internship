truncate table gold.factconstructorstandings;

insert into gold.factconstructorstandings (
    constructorstandingsid,
    constructorid,
    raceid,
    points_constructorstandings,
    position_constructorstandings,
    positiontext_constructorstandings,
    wins_constructorstandings
)
select distinct
    constructorstandingsid,
    constructorid,
    raceid,
    points_constructorstandings,
    position_constructorstandings,
    positiontext_constructorstandings,
    wins_constructorstandings
from silver.formula1_clean
where constructorstandingsid is not null
    and constructorid is not null
    and raceid is not null
order by raceid, constructorid;
