with duplicates as (

            select
                'dimdate' as table_name,
                (select count(*)
                 from (
                     select date_id
                     from {GOLD_SCHEMA}.dimdate
                     group by date_id
                     having count(*) > 1
                 ) d) as duplicate_count

            union all

            select
                'dimstatus',
                (select count(*)
                 from (
                     select statusid
                     from {GOLD_SCHEMA}.dimstatus
                     group by statusid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimconstructor',
                (select count(*)
                 from (
                     select constructorid
                     from {GOLD_SCHEMA}.dimconstructor
                     group by constructorid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimdriver',
                (select count(*)
                 from (
                     select driverid
                     from {GOLD_SCHEMA}.dimdriver
                     group by driverid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimcircuit',
                (select count(*)
                 from (
                     select circuitid
                     from {GOLD_SCHEMA}.dimcircuit
                     group by circuitid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimrace',
                (select count(*)
                 from (
                     select raceid
                     from {GOLD_SCHEMA}.dimrace
                     group by raceid
                     having count(*) > 1
                 ) d)

            union all

            select
                'factresult',
                (select count(*)
                 from (
                     select resultid
                     from {GOLD_SCHEMA}.factresult
                     group by resultid
                     having count(*) > 1
                 ) d)

            union all

            select
                'factlap',
                (select count(*)
                 from (
                     select raceid, driverid, lap
                     from {GOLD_SCHEMA}.factlap
                     group by raceid, driverid, lap
                     having count(*) > 1
                 ) d)

            union all

            select
                'factpitstop',
                (select count(*)
                 from (
                     select raceid, driverid, stop
                     from {GOLD_SCHEMA}.factpitstop
                     group by raceid, driverid, stop
                     having count(*) > 1
                 ) d)

            union all

            select
                'factconstructorstandings',
                (select count(*)
                 from (
                     select constructorid, raceid
                     from {GOLD_SCHEMA}.factconstructorstandings
                     group by constructorid, raceid
                     having count(*) > 1
                 ) d)
        )

        select *
        from duplicates;