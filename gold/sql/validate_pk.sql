with null_keys as (

            select
                'dimdate' as table_name,
                (select count(*) from {GOLD_SCHEMA}.dimdate
                 where date_id is null) as null_count

            union all

            select
                'dimstatus',
                (select count(*) from {GOLD_SCHEMA}.dimstatus
                 where statusid is null)

            union all

            select
                'dimconstructor',
                (select count(*) from {GOLD_SCHEMA}.dimconstructor
                 where constructorid is null)

            union all

            select
                'dimdriver',
                (select count(*) from {GOLD_SCHEMA}.dimdriver
                 where driverid is null)

            union all

            select
                'dimcircuit',
                (select count(*) from {GOLD_SCHEMA}.dimcircuit
                 where circuitid is null)

            union all

            select
                'dimrace',
                (select count(*) from {GOLD_SCHEMA}.dimrace
                 where raceid is null)

            union all

            select
                'factresult',
                (select count(*) from {GOLD_SCHEMA}.factresult
                 where resultid is null)

            union all

            select
                'factlap',
                (select count(*) from {GOLD_SCHEMA}.factlap
                 where raceid is null
                    or driverid is null
                    or lap is null)

            union all

            select
                'factpitstop',
                (select count(*) from {GOLD_SCHEMA}.factpitstop
                 where raceid is null
                    or driverid is null
                    or stop is null)

            union all

            select
                'factconstructorstandings',
                (select count(*) from {GOLD_SCHEMA}.factconstructorstandings
                 where constructorstandingsid is null)
        )

        select *
        from null_keys;