# Building Along the IBX

**Permitting activity and risky construction sites near the future Interborough Express**

🌐 **Project website:** <https://maudeceruso.github.io/ibx-construction-analysis/>

After a building collapse at 1321 Flatbush Avenue in Brooklyn in November 2026, this project analyzes open data on construction permits and job-site violations to see where construction activity, and construction in violation of Department of Buildings (DOB) codes, is concentrated in Brooklyn and Queens. Because the collapse happened just over ½ mile from the MTA's planned Interborough Express (IBX) light rail line, the analysis focuses on the area around the line and asks whether this major transit investment, announced in 2022, is associated with changes in local development and construction practices. The data cover 2017–2025, so the four years before the announcement (2018–2021) can be compared with the four years after (2022–2025).

Maude Ceruso · MUSA 5500: Geospatial Data Science in Python, Fall 2026 · Master of Urban Spatial Analytics, University of Pennsylvania Weitzman School of Design

## Repository contents

| Path | What it is |
|---|---|
| `download_dob_approved_permits.ipynb` | Downloads DOB NOW approved permits (Brooklyn and Queens, 2017 on) from the NYC Open Data API |
| `download_dob_bis_permits.ipynb` | Downloads legacy DOB BIS permit issuance records from the NYC Open Data API |
| `download_dob_ecb_violations.ipynb` | Downloads DOB ECB violations from the NYC Open Data API |
| `merge_dob_datasets.ipynb` | Cleans and combines the three datasets: initial permits only, duplicate removal, construction-related violation types, matching every record to a MapPLUTO tax lot, distance to the IBX and distance bands |
| `analysis_ibx.ipynb` | The analysis: neighborhood and census-tract comparisons, trends by distance band, and DBSCAN clustering of construction violations |
| `data/` | Cleaned datasets and small geographic files (see below) |
| `website/` | Source files for the project website (Quarto) |
| `docs/` | The rendered website, published with GitHub Pages |

## Data

**Included in `data/`:**

| File | Contents |
|---|---|
| `permits_clean.parquet` | Initial permits (DOB BIS + DOB NOW) matched to a MapPLUTO lot, with distance to the IBX and distance band |
| `violations_clean.parquet` | Construction-related ECB violations (Construction, Zoning, Site Safety) matched to a MapPLUTO lot, with distance and band |
| `ibx_line.gpkg` | IBX route traced from OpenStreetMap |
| `tracts_bk_qn_residential.gpkg` | 2020 census tracts in Brooklyn and Queens, residential tracts only |
| `boroughs_bk_qn.gpkg` | Brooklyn and Queens boundaries |

**Not included** (too large for GitHub, or recreated by the notebooks):

| File | How to get it |
|---|---|
| `dob_approved_permits_bk_qn_2017.parquet`, `dob_permit_issuance_bis_bk_qn_2017.parquet`, `dob_ecb_violations_bk_qn_2017.parquet` | Run the three `download_*` notebooks |
| `nyc_mappluto_26v3_shp/` (MapPLUTO 26v3, about 1.1 GB) | Download the MapPLUTO shapefile, version 26v3, from NYC Department of City Planning and unzip it into `data/` |
| `pluto_lots_ibx.gpkg` (Brooklyn and Queens lots with distance band) | Created by `merge_dob_datasets.ipynb` |

**Sources:**

| Dataset | Source |
|---|---|
| DOB NOW: Approved Permits | NYC Open Data, Department of Buildings ([rbx6-tga4](https://data.cityofnewyork.us/d/rbx6-tga4)) |
| DOB Permit Issuance (legacy BIS) | NYC Open Data, Department of Buildings ([ipu4-2q9a](https://data.cityofnewyork.us/d/ipu4-2q9a)) |
| DOB ECB Violations | NYC Open Data, Department of Buildings ([6bgk-3dad](https://data.cityofnewyork.us/d/6bgk-3dad)) |
| MapPLUTO 26v3 | NYC Department of City Planning |
| Interborough Express route | OpenStreetMap, via OSMnx |
| Borough Boundaries | NYC Open Data, Department of City Planning ([gthc-hcne](https://data.cityofnewyork.us/d/gthc-hcne)) |
| 2020 Census Tracts | NYC Open Data, Department of City Planning ([63ge-mke6](https://data.cityofnewyork.us/d/63ge-mke6)) |
| 2020 Neighborhood Tabulation Areas | NYC Open Data, Department of City Planning ([9nt8-h7nd](https://data.cityofnewyork.us/d/9nt8-h7nd)) |

## Reproducing the analysis

**Environment:** Python 3.14 with pandas, geopandas, numpy, matplotlib, requests, osmnx, hvplot, holoviews, folium, xyzservices, scikit-learn and a Parquet engine (fastparquet or pyarrow). The analysis was run with pandas 3.0, geopandas 1.1 and scikit-learn 1.9.

**To run only the analysis**, use the cleaned data already in `data/`. `analysis_ibx.ipynb` also needs `pluto_lots_ibx.gpkg`, which is too large to include: create it by running `merge_dob_datasets.ipynb` once (this requires MapPLUTO, see above).

**To run everything from scratch**, in this order:

1. `download_dob_approved_permits.ipynb`, `download_dob_bis_permits.ipynb`, `download_dob_ecb_violations.ipynb`. An NYC Open Data app token is optional but speeds up the downloads: set it as the environment variable `NYC_APP_TOKEN`.
2. Download MapPLUTO 26v3 into `data/nyc_mappluto_26v3_shp/`.
3. `merge_dob_datasets.ipynb`
4. `analysis_ibx.ipynb`

## Rebuilding the website

The website is built with [Quarto](https://quarto.org/) from the notebooks' saved outputs. From the `website/` folder:

```bash
python build_pages.py    # copy the notebooks' code cells and outputs into the website pages
python verify_pages.py   # check that every code block matches the notebooks
rm -rf ../docs           # clear the old site (Quarto doesn't clean folders outside website/)
quarto render            # render the site into ../docs
touch ../docs/.nojekyll  # GitHub Pages needs this file for Quarto sites
```
