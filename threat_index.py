from pathlib import Path
import numpy as np
import xarray as xr
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy
import cartopy.io.shapereader as shpreader
from functools import lru_cache
import warnings

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PRIMARY_CASE = DATA_DIR / "primary_event.nc"
OUTPUT_DIR = BASE_DIR / "website/images"
LEAD_DIM = "step"

def calculate_index(input1, input2, input3, input4):
    #This contribution takes precipitation in inches to determine the contribution.
    precip_cont = np.zeros_like(input1)

    # 0 <= P < 30: increase linearly from 0 to 1
    mask = (input1 >= 0) & (input1 < 30)
    precip_cont[mask] = (input1[mask]) / 30

    # P >= 30: contribution = 1.0
    mask = input1 >= 30
    precip_cont[mask] = 1.0

    #This contribution takes waveheight in feet to determine the contribution.
    waveheight_cont = np.zeros_like(input2)

    # 0 <= WH < 20: increase linearly from 0 to 1
    mask = (input2 >= 0) & (input2 < 20)
    waveheight_cont[mask] = (input2[mask]) / 20

    # WH >= 20: contribution = 1.0
    mask = input2 >= 20
    waveheight_cont[mask] = 1.0

    #This contribution takes windspeed in mph to determine the contribution.
    windspeed_cont = np.zeros_like(input3)

    # 25 <= WSPD < 157: increase linearly from 0 to 1
    mask = (input3 >= 25) & (input3 < 157)
    windspeed_cont[mask] = (input3[mask] - 25) / 132

    # WSPD >= 157: contribution = 1.0
    mask = input3 >= 157
    windspeed_cont[mask] = 1.0

    #This contribution takes pressure in mb to determine the contribution.
    pressure_cont = np.zeros_like(input4)

    mask = (input4 >= 1000)
    pressure_cont[mask] = 0

    # 920 <= T < 1000: increase linearly from 0 to 1
    mask = (input4 >= 920) & (input4 < 1000)
    pressure_cont[mask] = (-(input4[mask] - 1000)) / 80

    # T <= 920: contribution = 1.0
    mask = input4 <= 920
    pressure_cont[mask] = 1.0
    
    """Use four same-shape NumPy arrays to return one index array.

    Add inputs if necessary, then explain your formula in markdown.
    """
    # TODO: Normalize each input to a comparable contribution.
    # TODO: Weight and combine the contributions using NumPy.
    index_values = (precip_cont * 0.3 + waveheight_cont * 0.3 + windspeed_cont * 0.25 + pressure_cont * 0.15) * 10
    # TODO: Return the resulting 2-D index array.
    return index_values


def index_for_frame(frame):
    precip_array = (frame.tp * 39.37).values
    waveheight_array = (frame.swh * 3.28).values
    windspeed_array = (np.sqrt(frame.u10**2 + frame.v10**2) * 2.237).values
    pressure_array = (frame.msl * 0.01).values
    return calculate_index(precip_array, waveheight_array,
                           windspeed_array, pressure_array)


@lru_cache(maxsize=None)
def local_geometries(category, name, alternatives=()):
    """Read cached Natural Earth boundaries without invoking a downloader."""
    roots = (BASE_DIR / "data" / "cartopy",
             cartopy.config["pre_existing_data_dir"],
             cartopy.config["data_dir"],
             cartopy.config.get("repo_data_dir"))
    for scale in ("50m", "110m", "10m"):
        for candidate in (name, *alternatives):
            for root in roots:
                if not root:
                    continue
                filename = f"ne_{scale}_{candidate}.shp"
                paths = (Path(root) / "shapefiles" / "natural_earth" /
                         category / filename, Path(root) / filename)
                for path in paths:
                    if all(path.with_suffix(ext).is_file()
                           for ext in (".shp", ".shx", ".dbf")):
                        reader = shpreader.Reader(str(path))
                        try:
                            geometries = tuple(reader.geometries())
                        finally:
                            reader.close()
                        if geometries:
                            print(f"Loaded geographic layer: {path}")
                            return geometries
    warnings.warn(f"Local boundary data unavailable: {name}. Skipping layer.")
    return ()


def plot_index(frame, index, lead):
    init_time = pd.to_datetime(frame.time.values).strftime("%Y-%m-%d %H:%M")
    valid_time = pd.to_datetime(frame.valid_time.values).strftime("%Y-%m-%d %H:%M")
    fig, ax = plt.subplots(figsize=(12, 8),
                           subplot_kw={"projection": ccrs.PlateCarree()})
    try:
        im = ax.pcolormesh(frame.longitude, frame.latitude, index,
                           transform=ccrs.PlateCarree(), cmap="Reds",
                           vmin=0, vmax=10)
        ax.set_extent([-100, -50, 20, 50], crs=ccrs.PlateCarree())
        # Geographic outlines from local files only (no downloads).
        for category, name, width, color in (
            ("physical", "coastline", 0.9, "black"),
            ("cultural", "admin_0_boundary_lines_land", 0.7, "black"),
            
        ):
            geometries = local_geometries(category, name)
            if geometries:
                ax.add_geometries(geometries, ccrs.PlateCarree(),
                                  facecolor="none", edgecolor=color,
                                  linewidth=width, zorder=3)

        # State boundaries: Cartopy's STATES layer uses the lakes shapefile.
        # Also accept locally installed line or polygon variants.
        states = local_geometries(
            "cultural", "admin_1_states_provinces_lakes",
            ("admin_1_states_provinces_lines", "admin_1_states_provinces")
        )
        if states:
            ax.add_geometries(states, ccrs.PlateCarree(),
                              facecolor="none", edgecolor="black",
                              linewidth=0.65, zorder=4)

        # Latitude and longitude labels require no external data.
        gl = ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=True,
                          xlocs=np.arange(-100, -49, 10),
                          ylocs=np.arange(20, 51, 5),
                          linewidth=0.4, color="gray", alpha=0.5,
                          linestyle="--")
        gl.top_labels = False
        gl.right_labels = False
        gl.xlabel_style = {"size": 9}
        gl.ylabel_style = {"size": 9}
        fig.colorbar(im, ax=ax, shrink=0.7, label="Hurricane Risk Index",
                     ticks=np.arange(0, 11))
        ax.set_title(f"ECMWF Hurricane Risk Assessment\nForecast Hour: {lead:03d}\n"
                     f"Init: {init_time} UTC | Valid: {valid_time} UTC")
        filename = OUTPUT_DIR / f"threat_{lead:03d}.png"
        fig.savefig(filename, dpi=150, bbox_inches="tight")
        return filename
    finally:
        plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not PRIMARY_CASE.is_file():
        raise FileNotFoundError(f"Missing saved dataset: {PRIMARY_CASE.resolve()}")
    saved = []
    with xr.open_dataset(PRIMARY_CASE, engine="netcdf4") as ds:
        hours = ds[LEAD_DIM].values / np.timedelta64(1, "h")
        if not np.all(np.isfinite(hours)) or not np.all(hours == np.floor(hours)):
            raise ValueError("Expected whole-hour forecast leads")
        leads = hours.astype(int)
        if len(set(leads)) != len(leads):
            raise ValueError("Duplicate forecast leads")
        print("Forecast leads (hours):", leads)
        for i in range(ds.sizes[LEAD_DIM]):
            frame = ds.isel({LEAD_DIM: i})
            index = index_for_frame(frame)
            filename = plot_index(frame, index, int(leads[i]))
            saved.append(filename)
            print(f"Saved: {filename}")
    assert len(saved) == len(leads) and all(p.is_file() for p in saved)
    print(f"Saved {len(saved)} maps for {len(leads)} forecast leads.")
    if saved:
        print("Inspect first, middle and last:", saved[0], saved[len(saved)//2], saved[-1])


if __name__ == "__main__":
    main()