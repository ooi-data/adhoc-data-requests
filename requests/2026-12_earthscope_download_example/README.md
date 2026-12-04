# EarthScope download example: Axial Base seismometer + hydrophone

Example of pulling RCA seismic data from EarthScope (FDSN) instead of
`s3://ooi-data`. Downloads 4 h of OO.AXBA1 (Axial Base, 200 Hz) with the
instrument response removed and writes one NetCDF per sensor to `output/`.

| sensor | refdes | channels | units | corrected band |
|---|---|---|---|---|
| seismometer (Guralp CMG-1T) | RS03AXBS-MJ03A-05-OBSBBA303 | HHZ, HHN, HHE | m/s | 0.01–80 Hz |
| hydrophone | RS03AXBS-MJ03A-05-HYDLFA301 | HDH | Pa | 2–80 Hz |

EarthScope metadata treats the hydrophone response as flat, so pressures read
low at 2–5 Hz. Edit `T1`/`T2` for a different window; `PAD` seconds are fetched
on each side and trimmed after response removal.

```
uv run python axba1_download.py
```
