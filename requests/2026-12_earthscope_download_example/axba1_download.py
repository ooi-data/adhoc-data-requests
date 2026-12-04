"""Download OO.AXBA1 seismometer velocity (m/s) and hydrophone pressure (Pa) from EarthScope
with the constant offset and the full instrument response removed. Each sensor is saved to
its own NetCDF file.

OO.AXBA1 is RCA Axial Base, sampled at 200 Hz:
- seismometer  RS03AXBS-MJ03A-05-OBSBBA303, Guralp CMG-1T, HHZ/HHN/HHE, corrected 0.01-80 Hz
- hydrophone   RS03AXBS-MJ03A-05-HYDLFA301, HDH, corrected 2-80 Hz. The EarthScope metadata
               treats the hydrophone response as flat, so pressures read low at 2-5 Hz

    uv run python axba1_download.py
"""
from pathlib import Path

import xarray as xr
from obspy import UTCDateTime
from obspy.clients.fdsn import Client

NET, STA = "OO", "AXBA1"
T1 = UTCDateTime("2026-05-20T06:00:00")
T2 = UTCDateTime("2026-05-20T10:00:00")
PAD = 900  # extra seconds fetched on each side, trimmed off at the end
OUT = Path(__file__).parent / "output"

# Settings for each sensor.
# output: "VEL" = velocity; "DEF" = the sensor's own input units (Pa for the hydrophone)
# pre_filt (f1, f2, f3, f4): the response is fully corrected between f2 and f3, tapered to
# zero between f1-f2 and f3-f4, and zero outside f1-f4. The bands are set from the EarthScope
# response metadata and the 200 Hz sampling.
SENSORS = [
    {"name": "seismometer", "channels": "HH?", "output": "VEL",
     "pre_filt": (0.005, 0.01, 80, 95), "units": "m s-1"},
    {"name": "hydrophone", "channels": "HDH", "output": "DEF",
     "pre_filt": (1, 2, 80, 95), "units": "Pa"},
]

client = Client(base_url="EARTHSCOPE")
OUT.mkdir(exist_ok=True)

for sensor in SENSORS:
    # Fetch raw counts and the instrument response
    st = client.get_waveforms(network=NET, station=STA, location="", channel=sensor["channels"],
                              starttime=T1 - PAD, endtime=T2 + PAD)
    inv = client.get_stations(network=NET, station=STA, location="", channel=sensor["channels"],
                              starttime=T1, endtime=T2, level="response")

    # Split at any gaps so each continuous piece is processed on its own
    st = st.split()

    # Remove the constant offset
    st.detrend(type="demean")

    # Convert counts to physical units with the full frequency response, within pre_filt
    st.remove_response(inventory=inv, output=sensor["output"], pre_filt=sensor["pre_filt"])

    # Rejoin the pieces and trim off the padding; missing data become NaN
    st.merge(method=1, fill_value=float("nan"))
    st.trim(starttime=T1, endtime=T2, pad=True, fill_value=float("nan"))

    # Save to NetCDF (200 Hz)
    time = xr.date_range(start=st[0].stats.starttime.datetime, periods=st[0].stats.npts, freq="5ms")
    ds = xr.Dataset(data_vars={tr.stats.channel: ("time", tr.data) for tr in st},
                    coords={"time": time})
    for v in ds:
        ds[v].attrs["units"] = sensor["units"]
        ds[v].attrs["band_hz"] = f"{sensor['pre_filt'][1]}-{sensor['pre_filt'][2]}"

    ds.to_netcdf(OUT / f"{NET}.{STA}_{sensor['name']}_{T1.strftime('%Y%m%dT%H%M%S')}.nc")
    print(sensor["name"], "std:", {v: float(ds[v].std()) for v in ds},
          "NaN fraction:", {v: float(ds[v].isnull().mean()) for v in ds})
