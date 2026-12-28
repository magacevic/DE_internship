insert into gold.dimstatus(
    statusid,
    status
)
select distinct on(statusid)
    statusid,
    status
from silver.formula1_clean
where statusid is not null

on conflict (statusid)
do update set
    status = excluded.status;
