truncate table gold.factresult;

insert into gold.factresult (
    resultid,
    raceid,
    driverid,
    constructorid,
    statusid,
    number_in_race,
    grid,
    laps_driven,
    position,
    positiontext,
    positionorder,
    points,
    milliseconds,
    fastestlap,
    rank,
    fastestlaptime,
    fastestlapspeed,
    driverstandingsid,
    cumulative_points_driver,
    so_far_position_driver,
    so_far_positiontext_driver,
    wins_up_to_race
)
select distinct on (resultid)
    resultid,
    raceid,
    driverid,
    constructorid,
    statusid,
    number_in_race,
    grid,
    laps_driven,
    position,
    positiontext,
    positionorder,
    points,
    milliseconds,
    fastestlap,
    rank,
    fastestlaptime,
    fastestlapspeed,
    driverstandingsid,
    points_driverstandings,
    position_driverstandings,
    positiontext_driverstandings,
    wins_up_to_race
from silver.formula1_clean
where resultid is not null
order by resultid;
