# Hurricane Threat Index — Meteo 473

## Team

| Group member | Role and specific contributions |
|---|---|
| Matt Nickles | Index coding, validation, data plotting, data processing, repository creation, website composition |
| Chris Meyer | Event testing, project idea creation, data processing, determined index variables and weight |
| Michael Clark | JS interaction, image upload, threat image saving, offline code creation |
8.2
## Purpose and audience

Our threat index is made mainly for people on the East/Gulf coasts of America who are at risk for hurricanes. People can use the model to track hurricane movement as it makes landfall. It answers the question of where hurricane effects are most prominent in the ocean at any given timestep.  It can also track the reminents of hurricanes as they go into the Atlantic.

## Method

- **Model / dataset:** We used the ECMWF model with the euro initialization from October 10th 2026 at 00z. We used this time because our target event, hurricane Isaias, made landfall at 8:30 PM Central time on the 9th and 00z euro takes place at 7pm CST 
- **Variables and units:** Total Precipitation (Inches), Wave Height (Feet), Wind Speed (Miles Per Hour), Mean Sea Level Pressure (Millibars)
- **Index function:** The path to the index function is `path/threat_index.py`. The formula weighs total precipitation and waveheight at 30% each as they are most indicative of a hurricane.  Windspeed is weighed at 25% as it is a very important variable in detecting hurricanes, but can also be picked up by inland storms irrelevant to our model. Mean sea level pressure is weighed at 15% because it is most variable across the atmosphere, yet still important for hurricane detection.
- **Scale interpretation:** Small Values demonstrate a low risk scenario such as a tropical storm or a mild thunderstorm.  High values mean a high risk scenario where a hurricane is most likely present.
- **Limitations:** The index does not work well for inland indexing as waveheight becomes irrelevant on land.  The other main limitation is that total precipitation takes time to increase so index values can be under reported until multiple timesteps pass.

## Results
For the High end event we used Hurricane Helene, while for the low end event we used tropical storm Edouard. as expected, the average index value for Edouard was very low since the storm was a relatively low impact landfalling tropical storm. We expected Helene to be on the high end of the scale, but the values ended up being very similar to our primary event, Hurricane Isaias, instead. This was due to Helene's impacts being more catostrophic inland, while we found out our index worked best right on the coast due to the waveheigh variable in the index. These images are historical since they are from model runs right before these storms made landfall. 

## How to reproduce

1. Set up Set up Python 3.13.11 using the METEO 473 conda environment. Activate the environment in the terminal using conda activate meteo473
The required libraries include NumPy (2.4.1), Xarray (2025.12.0), Pandas (2.3.3), Matplotlib (3.10.8), Cartopy (0.25.0), NetCDF4 (1.7.4), Herbie (2025.12.0), cfgrib (0.9.15.1), and ecCodes (2.44.0). Local Cartopy geographic boundary data is also needed to reproduce the state borders and coastlines.
2. Obtain The ecmwf model, source, initialization time of 2026-10-9 00:00, the variables total precipitation, waveheight, windspeed, and mean sea level pressure, access instructions] and save to `data/` locally. **Do not upload large GRIB/NetCDF data.** 
3. Run MS1.ipynb to create local data outputs.
4. Run `threat_index.py` to create images for all forecast lead times.
5. Place images at `website/images/` and open `website/index.html` in a browser.

## Repository organization

| Path | Purpose |
|---|---|
| `website/` | HTML / CSS / JavaScript and final displayed PNGs |
| `scripts/` | Code for calculating the index and exporting plots |
| `notebooks/` | Explanatory and evaluation notebooks |
| `docs/` | Methods, evaluation, accessibility and disclosures |
| `data/` | Local model files only; ignored by GitHub |

## Collaboration and AI use

- See `AI_DISCLOSURE_AND_CONTRIBUTIONS.md` for individual responsibilities, examples of tests performed, and use of AI tools.
- Each member contributed through their own GitHub account using the repository web interface. https://github.com/min5227/Meteo-473-FA26-G2/commits/main/

## Site / code links

- Website: https://www.meteo.psu.edu/meteo473/fa26/group2/
- GitHub repository: https://github.com/min5227/Meteo-473-FA26-G2

## License
Copyright (c) 2026 Meteo 473 FA26 Group 2.

This project is licensed under the MIT License. See the LICENSE file for details.
