# EarthScope download example: Axial Base seismometer + hydrophone

Example of pulling RCA seismic data from EarthScope (FDSN). Downloads 4 hours of OO.AXBA1 (Axial Base, 200 Hz) with the instrument response removed and writes one NetCDF per sensor to `output/`.

| sensor | refdes | channels | units | corrected band |
|---|---|---|---|---|
| seismometer (Guralp CMG-1T) | RS03AXBS-MJ03A-05-OBSBBA303 | HHZ, HHN, HHE | m/s | 0.01–80 Hz |
| hydrophone | RS03AXBS-MJ03A-05-HYDLFA301 | HDH | Pa | 2–80 Hz |

Edit `T1`/`T2` for a different window.

```
uv run python axba1_download.py
```
