# api incident handover

**Decision** · page

| Window | Requests | Errors | Error % | p95 ms | State |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 2500 | 9 | 0.36 | 310 | healthy |
| 2 | 2520 | 72 | 2.857 | 810 | breach |
| 3 | 2500 | 120 | 4.8 | 960 | breach |

## Operator checks

- Check customer impact and pause promotion for review.
- Compare old and new revisions. Check dependency health before rollback.
