CREATE SCHEMA IF NOT EXISTS gold;

--dim tables with pks

create table if not exists gold.dimdate(
    date_id date primary key not null,
    year smallint,
    month smallint,
    day smallint,
    season varchar(255)
);

create table if not exists gold.dimstatus(
    statusid int primary key not null,
    status varchar(255)
);

create table if not exists gold.dimconstructor(
    constructorid int primary key not null,
    constructorref varchar(255),
    constructor_name varchar(255),
    constructor_nationality varchar(255),
    url_constructors varchar(500)
);

create table if not exists gold.dimdriver(
    driverid int primary key not null,
    driverref varchar(255),
    driver_code varchar(255),
    forename varchar(255),
    surname varchar(255),
    dob date,
    nationality varchar(255),
    usual_number smallint,
    url_driver varchar(500)
);

create table if not exists gold.dimcircuit(
    circuitid int primary key not null,
    circuitref varchar(255),
    circuit_name varchar(255),
    race_location varchar(255),
    country varchar(255),
    lat decimal(10,5),
    lng decimal(10,5),
    alt smallint,
    circuit_url varchar(500)
);


--dimRace has a fk towards dimdate and towards dimcircuit
create table if not exists gold.dimrace(
    raceid int primary key not null,
    circuitid int not null,
    race_year smallint,
    race_round smallint,
    grand_prix_name varchar(255),
    race_date date,
    time_races time,
    gp_url varchar(500),
    quali_date date,

    foreign key (race_date)
    references gold.dimdate(date_id),

    foreign key (circuitid)
    references gold.dimcircuit(circuitid)
);


--fact tables, factresult, fact lap, fact pit stop, fact constructor standings
create table if not exists gold.factlap(
    driverid int not null,
    raceid int not null,
    lap smallint not null,
    position_laptimes smallint,
    time_laptimes time,
    milliseconds_laptimes int,

    primary key (driverid, raceid, lap),

    foreign key (driverid)
    references gold.dimdriver(driverid),

    foreign key (raceid)
    references gold.dimrace(raceid)
);


create table if not exists gold.factpitstop(
    driverid int not null,
    raceid int not null,
    stop smallint not null,
    lap_pitstops smallint,
    time_pitstops time,
    milliseconds_pitstops bigint,

    primary key (driverid, raceid, stop),

    foreign key (driverid)
        references gold.dimdriver(driverid),

    foreign key (raceid)
        references gold.dimrace(raceid)
);


create table if not exists gold.factconstructorstandings(
    constructorstandingsid int primary key,
    constructorid int not null,
    raceid int not null,
    points_constructorstandings double precision,
    position_constructorstandings smallint,
    positiontext_constructorstandings varchar(255),
    wins_constructorstandings smallint,

    foreign key (constructorid)
        references gold.dimconstructor(constructorid),

    foreign key (raceid)
        references gold.dimrace(raceid)
);

--last and biggest fact
create table if not exists gold.factresult(
    resultid int primary key,
    raceid int not null,
    driverid int not null,
    constructorid int not null,
    circuitid int not null,
    statusid int not null,
    race_date date not null,

    number_in_race smallint,
    grid smallint,
    laps_driven smallint,
    position smallint,
    positiontext varchar(255),
    positionorder smallint,
    points decimal(8,2),
    milliseconds bigint,
    fastestlap smallint,
    rank smallint,
    fastestlaptime varchar(255),
    fastestlapspeed decimal(10,5),

    driverstandingsid int,
    points_driverstandings decimal(8,2),
    position_driverstandings smallint,
    positiontext_driverstandings varchar(255),
    wins_up_to_race smallint,

    foreign key (raceid)
        references gold.dimrace(raceid),

    foreign key (driverid)
        references gold.dimdriver(driverid),

    foreign key (constructorid)
        references gold.dimconstructor(constructorid),

    foreign key (circuitid)
        references gold.dimcircuit(circuitid),

    foreign key (statusid)
        references gold.dimstatus(statusid),

    foreign key (race_date)
        references gold.dimdate(date_id)
);