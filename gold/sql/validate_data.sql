with invalid_records as (

            select
                'dimcircuit' as table_name,
                count(*) as invalid_count
            from {GOLD_SCHEMA}.dimcircuit
            where race_location is null
                or trim(race_location) = ''
                or country is null
                or trim(country) = ''

            union all

            select
                'dimrace',
                count(*)
            from {GOLD_SCHEMA}.dimrace
            where race_date is null
                or race_date < date '2012-01-01'
                or race_date > date '2023-12-31'

            union all

            select
                'dimdriver',
                count(*)
            from {GOLD_SCHEMA}.dimdriver
            where forename is null
                or trim(forename) = ''
                or surname is null
                or trim(surname) = ''
                or dob is null

            union all

            select
                'dimconstructor',
                count(*)
            from {GOLD_SCHEMA}.dimconstructor
            where constructor_name is null
                or trim(constructor_name) = ''
                or constructor_nationality is null
                or trim(constructor_nationality) = ''
        )

        select *
        from invalid_records;