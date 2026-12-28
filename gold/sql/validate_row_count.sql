with row_counts as (

    select
        'dimdate' as table_name,
        (select count(distinct race_date::date)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where race_date is not null) as expected_rows,
        (select count(*) from {GOLD_SCHEMA}.dimdate) as actual_rows

    union all

    select
        'dimstatus',
        (select count(distinct statusid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where statusid is not null),
        (select count(*) from {GOLD_SCHEMA}.dimstatus)

    union all

    select
        'dimconstructor',
        (select count(distinct constructorid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where constructorid is not null),
        (select count(*) from {GOLD_SCHEMA}.dimconstructor)

    union all

    select
        'dimdriver',
        (select count(distinct driverid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where driverid is not null),
        (select count(*) from {GOLD_SCHEMA}.dimdriver)

    union all

    select
        'dimcircuit',
        (select count(distinct circuitid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where circuitid is not null),
        (select count(*) from {GOLD_SCHEMA}.dimcircuit)

    union all

    select
        'dimrace',
        (select count(distinct raceid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where raceid is not null),
        (select count(*) from {GOLD_SCHEMA}.dimrace)

    union all

    select
        'factresult',
        (select count(distinct resultid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where resultid is not null),
        (select count(*) from {GOLD_SCHEMA}.factresult)

    union all

    select
        'factlap',
        (select count(distinct (raceid, driverid, lap))
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where raceid is not null
            and driverid is not null
            and lap is not null),
        (select count(*) from {GOLD_SCHEMA}.factlap)

    union all

    select
        'factpitstop',
        (select count(distinct (raceid, driverid, stop))
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where raceid is not null
            and driverid is not null
            and stop is not null),
        (select count(*) from {GOLD_SCHEMA}.factpitstop)

    union all

    select
        'factconstructorstandings',
        (select count(distinct constructorstandingsid)
         from {SILVER_SCHEMA}.{SILVER_TABLE}
         where constructorstandingsid is not null
            and constructorid is not null
            and raceid is not null),
        (select count(*) from {GOLD_SCHEMA}.factconstructorstandings)
)

select
    table_name,
    expected_rows,
    actual_rows,
    case
        when actual_rows > 0 and expected_rows = actual_rows then 'PASS'
        else 'FAIL'
    end as validation_status
from row_counts
order by table_name;