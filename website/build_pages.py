"""
Build the website's code pages from the project notebooks.

Each page gets the original code cells, unchanged and with their saved outputs,
one block per notebook cell, under title-only headings.

Cells are found by Jupyter's hidden cell ID, so you can edit anything in a
cell (comments included) or move cells around without touching this file.
The comment after each entry is only a label to tell you which cell it is.
A cell gets a new ID if it is split, merged, copied or cut-and-pasted; the
script then stops and says which entry to update.

Usage (from the website folder, after running and saving the notebooks):

    python build_pages.py                        # rebuild every page
    python build_pages.py --list analysis_ibx    # list a notebook's code cells and IDs
    quarto render                                # then re-render the site

To add a new cell to the site: run --list on its notebook, copy the ID of the
cell (marked "not on site"), and paste a new entry where it belongs below.
"""
import sys
from pathlib import Path

import nbformat

site = Path(__file__).resolve().parent
project = site.parent

AP = "download_dob_approved_permits.ipynb"
BIS = "download_dob_bis_permits.ipynb"
ECB = "download_dob_ecb_violations.ipynb"
MERGE = "merge_dob_datasets.ipynb"
AN = "analysis_ibx.ipynb"


# ---------------------------------------------------------------------------
# Page contents: pages[path] = (title, code_fold, [items])
#   code_fold                    True = code hidden behind "Show Code"
#   ("h", level, "Title")        heading
#   ("todo", "text")             reminder box for something not done yet
#   ("interpret", "prompt")      box under a figure for your own interpretation
#   ("md", "text")               plain Markdown (text, tables, links)
#   ("describe", "prompt")       "To write" box for describing a method step
#   ("intro", None)              "In this section" heading with a box to fill in;
#                                replace None with your text, e.g. ("intro", "This page ...")
#   ("preview", notebook, "cell ID", "Title")   a cell's output table only (no code), in a box
#   ("preview", notebook, "cell ID", "Title", "legend")   same, with a legend (Markdown) under the table
#   (notebook, "cell ID"),  # first line of the cell (label only)
# ---------------------------------------------------------------------------

pages = {}

DATASETS_TABLE = """\
| Dataset | Source | Retrieval method |
|---|---|---|
| **DOB NOW: Approved Permits** | NYC Open Data, Department of Buildings ([rbx6-tga4](https://data.cityofnewyork.us/d/rbx6-tga4)) | Open Data API (`query.json`) with `requests`: Brooklyn and Queens permits issued from 2017 on, downloaded 50,000 rows per page and saved as Parquet |
| **DOB Permit Issuance** (legacy BIS system) | NYC Open Data, Department of Buildings ([ipu4-2q9a](https://data.cityofnewyork.us/d/ipu4-2q9a)) | Open Data API with `requests`: Brooklyn and Queens permits issued from 2017 on, selected columns, paged and saved as Parquet |
| **DOB ECB Violations** | NYC Open Data, Department of Buildings ([6bgk-3dad](https://data.cityofnewyork.us/d/6bgk-3dad)) | Open Data API with `requests`: Brooklyn and Queens violations issued from 2017 on, paged and saved as Parquet |
| **MapPLUTO 26v3** (tax lot boundaries) | NYC Department of City Planning | Shapefile downloaded manually and read with `gpd.read_file()` |
| **Interborough Express route** | OpenStreetMap | OSMnx `features_from_place()` with railway tags; Bay Ridge Branch and Fremont Industrial Track kept, clipped at Roosevelt Ave and merged into one line; saved as GeoPackage |
| **Borough Boundaries** | NYC Open Data, Department of City Planning ([gthc-hcne](https://data.cityofnewyork.us/d/gthc-hcne)) | GeoJSON read directly from the Open Data URL with `gpd.read_file()` |
| **2020 Census Tracts** | NYC Open Data, Department of City Planning ([63ge-mke6](https://data.cityofnewyork.us/d/63ge-mke6)) | GeoJSON read from the Open Data URL with `gpd.read_file()`; residential tracts in Brooklyn and Queens saved as GeoPackage |
| **2020 Neighborhood Tabulation Areas** | NYC Open Data, Department of City Planning ([9nt8-h7nd](https://data.cityofnewyork.us/d/9nt8-h7nd)) | GeoJSON read from the Open Data URL with `gpd.read_file()`; used to identify residential tracts |
| **Building collapse site** (1321 Flatbush Ave) | OpenStreetMap geocoding | Coordinates looked up once and entered in the code as a single point |
"""

pages["methods/data-collection.ipynb"] = ("Data Collection", False, [
    ("intro", """This page lists every dataset used in the project and demonstrates how each was retrieved. The three Department of Buildings datasets (two permit record systems and ECB violations) were downloaded through the NYC Open Data API for Brooklyn and Queens from 2017 on, a page of 50,000 records at a time, and saved locally so each download only has to run once."""),
    ("h", 2, 'Datasets'),
    ("md", DATASETS_TABLE),
    ("h", 2, 'What are ECB Violations?'),
    ("md", """This analysis employs ECB violation data to measure the prevalence of risky construction activity. ECB violations are either Class I DOB violations – the most immediately hazardous class – or other violations that have not been resolved in a timely manner. ECB violations were selected for this study to focus on the construction sites that may pose the greatest immediate risk to health and safety of those around them, like that of the site next door to the building collapse. A civil summons for this type of violation is issued when a property breaks the NYC Construction Codes or Zoning Resolution, which may include unsafe work conditions, work without a permit, or failing to protect the public at a job site. When a development project receives an ECB violation, the developers are required to attend a hearing, formerly held by the Environmental Control Board (ECB) but now adjudicated by the Office of Administrative Trials and Hearings (OATH). Furthermore, a violation can often result in financial penalties.

This analysis focuses on the dataset’s three violation types that are most related to construction and development, which include ‘Construction’, ‘Zoning’, and ‘Site Safety’. The project drops types related to routine building operations such as elevators, boilers, and signs. ‘Construction’ violations made up 97% of the total remaining violations in the dataset."""),
    ("h", 3, 'What Does a Risky Construction Site Look Like?'),
    ("md", """These are some examples of what a construction-related violation might consist of:

> MISSING OVERHEAD PROTECTION. AT TIME OF INSPECTION OF AN OPEN SITE OBSERVED NO OVERHEAD PROTECTION AT EXP# 4 FOR THE ADJOINING PROPERTY CREATING A POTENTIAL SAFETY HAZARDOUS CONDITION.

> FAILURE TO PROVIDE UNOBSTRUCTED EXIT PASSAGEWAY. FIRE ESCAPE OBSTRUCTED WITH FIXED PARK BENCH EXPOSURE 2 AND TREE LEAVES AND BRANCHES OBSTRUCTING AT EXPOSURE 3. POTENTIAL HAZARD., REMOVE

> AT THE TIME OF MY INSPECTION OF A 14-STORY ACTIVE JOB SITE, I OBSERVED DEBRIS PILE THROUGHOUT THE SITE CREATING A POTENTIAL FIRE HAZARD. STOP ALL WORK ON THE ENTIRE SITE AND MAINTAIN ADEQUATE HOUSEKEEP"""),
    ("h", 2, 'Environment Setup'),
    (AP, "1b1e9b5d-68db-41dc-9a0a-f3a39181918c"),  # import os
    (AP, "d9a49115-3d84-463e-ad8b-a00f12855ae4"),  # import requests
    (AP, "02f29839-c462-497b-a9ac-748f2e4a4bb5"),  # # Folder to save downloads in so we only download once
    ("h", 3, 'NYC Open Data API token and header'),
    (AP, "561f5794-8bdf-411c-86a0-aa39a9d37084"),  # # Retrieve token from environment
    (AP, "43230e5c-baca-4bc9-ab23-fd6504889056"),  # # Header for request
    ("h", 2, 'DOB NOW: Approved Permits'),
    ("h", 3, 'API endpoint'),
    (AP, "938410d4-48c2-4294-b11f-3c8f4fdd8dfb"),  # # API endpoint
    ("h", 3, 'Previewing the first 5 records'),
    (AP, "f41d619c-8cd4-4c10-9d77-d133a51f59ac"),  # # Display the first 5 records
    ("h", 3, 'Counting records of interest'),
    (AP, "5b924348-65e9-4048-8e1b-82d5e95d2c79"),  # # Count permits issued after January 1, 2017 in Brooklyn and Queens
    ("h", 3, 'Downloading records one page at a time'),
    (AP, "6c35703b-8a60-4c65-a97a-f0e39d33c9bc"),  # import time
    ("h", 3, 'Loading the saved records'),
    (AP, "14e4cdd4-f30a-4255-a4c8-802dc2e5209f"),  # permits = pd.read_parquet(data_dir / "dob_approved_permits_bk_qn_2017.parquet")
    ("h", 2, 'DOB BIS: Approved Permits (legacy system)'),
    ("h", 3, 'API endpoint'),
    (BIS, "8172328b-6899-4bd9-8e32-c46e55f26a20"),  # # API endpoint
    ("h", 3, 'Downloading records one page at a time'),
    (BIS, "6236f69c-bc4a-4429-8cbb-49bd30e97c4f"),  # # Legacy BIS permits for Brooklyn and Queens, issued 2017 onward
    ("h", 3, 'Loading the saved records'),
    (BIS, "da089bd3-2889-41d3-8c2e-f2f078f19696"),  # bis = pd.read_parquet(data_dir / "dob_permit_issuance_bis_bk_qn_2017.parquet")
    ("h", 2, 'DOB ECB Violations'),
    ("h", 3, 'API endpoint'),
    (ECB, "938410d4-48c2-4294-b11f-3c8f4fdd8dfb"),  # # API endpoint
    ("h", 3, 'Previewing the first 5 records'),
    (ECB, "f41d619c-8cd4-4c10-9d77-d133a51f59ac"),  # # Display the first 5 records
    ("h", 3, 'Counting records of interest'),
    (ECB, "5b924348-65e9-4048-8e1b-82d5e95d2c79"),  # # Count violations issued on or after January 1, 2017 in Brooklyn (3) and Queens (4)
    ("h", 3, 'Downloading records one page at a time'),
    (ECB, "6c35703b-8a60-4c65-a97a-f0e39d33c9bc"),  # import time
    ("h", 3, 'Loading the saved records'),
    (ECB, "14e4cdd4-f30a-4255-a4c8-802dc2e5209f"),  # # Load the saved violations; dates and dollar amounts keep their types from the Parquet file
])

pages["methods/data-preparation.ipynb"] = ("Data Preparation", False, [
    ("intro", """The Data Preparation section documents how the final datasets for building permits and construction-related violations were assembled. First, the two permits datasets were combined, and duplicated permit records were dropped. Only initial permits were kept ensuring that the analysis does not count renewed permits for the same job. Then, the violations data was filtered for construction-related violations only.

This page further shows how all permit and violation records were joined to their respective parcels. To accomplish this, each record must have a BBL – a unique tax lot identifier in NYC. With this value, the records can be joined to the Department of City Planning’s MapPLUTO tax lot geometries. The raw permit and violation datasets began with incomplete or no BBL values. Some were reconstructed from the individual components: the Borough, Block, and Lot numbers. For the remaining records whose constructed or original BBLs did not match the MapPLUTO records or were still missing, the analysis used the BIN – a unique ID for buildings in NYC – to find the most common BBL associated with the BIN based on the already matched pairs. For the records still missing a BBL, a lookup table was built and used to find the record’s BIN and assign the BBL."""),
    ("preview", MERGE, "d2aa6150-affd-4841-a5a8-6245f901f8b4", "Permit records at each cleaning step"),
    ("preview", MERGE, "d728d930-9276-4b8f-b436-5c9c2ce80a9a", "Violation records at each cleaning step"),
    ("h", 2, 'Building the Baseline Datasets'),
    ("h", 3, 'Environment setup'),
    (MERGE, "e3934c59-4d1f-4760-96f7-c3941d066b75"),  # import os
    (MERGE, "b5d2c9ba-5733-4782-8e1b-0e46783a9f3e"),  # # Folder to save downloads in so we only download once
    ("h", 3, 'Read datasets'),
    (MERGE, "96954d56-e606-4c97-ae2c-ae9803c6df33"),  # # DOB NOW approved permits
    (MERGE, "f2498f6c-5589-47eb-9271-e0775f8bc1d2"),  # # DOB BIS approved permits
    (MERGE, "f592716d-78da-4587-8380-7065f35c0826"),  # # DOB ecb violations
    ("h", 3, 'Check for duplicate permit records'),
    (MERGE, "afaaf2d0-ce56-4da1-a623-cfa26a39696e"),  # # 1. No duplicate rows from downloading: every row's Open Data ID should be unique
    ("h", 3, 'Drop duplicate permit records'),
    (MERGE, "a7e69409-8bbb-4815-b7f4-ec165adfbeeb"),  # # Drop the duplicate initial permits counted above
    (MERGE, "a555cb72-6f48-4f38-8012-312ebe2e10c4"),  # # Rows before and after dropping duplicates
    ("h", 3, "Add 'boro' code for DOB permits"),
    (MERGE, "0b7984b9-0d4f-4dc0-b88b-73e3c1c43cfb"),  # # Change borough code to match the ECB violations 'boro' column (stored as text: '3' = Brooklyn, '4' = Queens)
    (MERGE, "522fbfed-6832-41b5-a0ec-d0ec39f405bd"),  # # Change borough code to match the ECB violations 'boro' column (stored as text: '3' = Brooklyn, '4' = Queens)
    ("h", 3, "Building a common 'BBL'"),
    (MERGE, "36594fba-544e-4719-ada7-519a043d5076"),  # # BBL = boro (1 digit) + block (5 digits) + lot (4 digits); pad with leading zeros so every BBL is 10 digits
    (MERGE, "1d883bc3-02b7-4feb-a7a4-f7a7ac823382"),  # # BBL = boro (1 digit) + block (5 digits) + lot (4 digits); pad with leading zeros so every BBL is 10 digits
    (MERGE, "8b3868e9-1d3f-4168-b3a5-9aa5709ef905"),  # # BBL = boro (1 digit) + block (5 digits) + lot (4 digits); pad with leading zeros so every BBL is 10 digits
    ("h", 2, 'Measures of Permitting Activity and Construction Violations'),
    ("h", 3, 'Initial permits only (BIS + DOB NOW)'),
    (MERGE, "405d570f-470a-4bcf-8e41-36e2cd965581"),  # # Keep only initial permits (exclude renewals for the same job), then remove duplicate rows
    ("h", 3, 'Construction-related violation types'),
    (MERGE, "70899306-3091-4628-9bb1-f47780e13dd4"),  # # Keep violation types tied to construction and development
    ("h", 2, 'Assigning Each Record One MapPLUTO BBL'),
    ("h", 3, 'MapPLUTO lots for Brooklyn and Queens'),
    (MERGE, "751548f1-b9b2-4297-9d61-9990667ac850"),  # # Load the MapPLUTO shapefile
    (MERGE, "b77ba44f-16c6-486e-8f7c-db9c4b4ae6cf"),  # # Match BBL to DOB format (string)
    (MERGE, "068f183b-e548-4c94-ac96-e45d2cfac54e"),  # # List of MapPLUTO BBLs to test DOB bbls against with .isin()
    ("h", 3, 'Address placeholder values for missing BIN or BBL data'),
    (MERGE, "929c1506-5722-4497-b8fb-eb0d3cedd79e"),  # # Blank out placeholder values so they can't match anything
    ("h", 3, 'Sequential BBL matching'),
    (MERGE, "70efa984-9fc5-4843-a53b-2e062462e4aa"),  # # Start both tables with empty bbl and bbl_source columns
    ("h", 3, 'Fill in remaining empty BBL records using BIN'),
    (MERGE, "0c249702-9d32-4c83-881f-7636ad28bce0"),  # # Step 3: building (BIN) -> most common matched BBL, using both datasets together
    (MERGE, "7802fcec-6d1b-4cdd-b4f1-ccc357637d9c"),  # # Lookup table: keep the most common BBL for each BIN (ties go to the lower BBL)
    (MERGE, "5fc31cae-b9e7-40e5-a928-1ca9db56a5c4"),  # # Permits: replace missing BBLs with the BBL their BIN is paired with in the lookup table
    (MERGE, "c9686cef-b5da-4b2d-8907-e1d8112183f5"),  # # Look at counts of each bbl_source in both DOB dataframes
])

pages["methods/feature-engineering.ipynb"] = ("Feature Engineering", False, [
    ("intro", """This page builds the measures used in the analysis. The distance between each tax lot and the future IBX line was measured and the lots were re-classified into three distance bands (Near, within ½ mile; Middle, ½ to 1½ miles; Far, beyond 1½ miles). The analysis seeks to uncover how activity has changed over time, so two study periods were defined: the four-year period prior to the announcement in 2022 (2018-2021) and the four-year period after (2022-2025). Lastly, the permits and violations were spatially joined to census tracts to enable comparison across neighborhoods."""),
    ("preview", AN, "fa3410fe-f4dc-4fea-ae9a-8e5187ce7a64", "Permits and violations by distance band",
     "**Distance from the IBX line**\n\n"
     "- **Near:** within ½ mile\n"
     "- **Middle:** ½ to 1½ miles\n"
     "- **Far:** more than 1½ miles\n\n"
     "Complete years only (2017–2025)."),
    ("preview", AN, "d49d90cf-accb-444b-8220-02080be2e734", "Permits and violations before and after the IBX announcement",
     "**Study periods**\n\n"
     "- **Pre-announcement:** 2018–2021, the four years before the IBX was announced\n"
     "- **Post-announcement:** 2022–2025, the four years from the announcement on"),
    ("h", 2, 'Distance Bands'),
    ("h", 3, 'IBX route from OpenStreetMap'),
    (MERGE, "8954938d-5dd5-4cff-a35d-d89bf22c90db"),  # # Cache OpenStreetMap downloads so rerunning doesn't query the server again
    (MERGE, "ff726c5e-9d49-4f4b-8286-78f06dc2ce39"),  # # Brooklyn and Queens boundaries from NYC Open Data, for reference
    ("h", 3, 'Distance from each lot to the IBX and band assignment'),
    (MERGE, "48973d7c-d6bd-4def-bc61-c58da0e65aa1"),  # # Distance (feet, EPSG:2263) from each lot's centroid to the line
    (MERGE, "8d90c061-ed61-4636-8b95-8cc43d0a2792"),  # # Group distances into bands: Near (within 1/2 mile), Middle (1/2 to 1 1/2 miles), Far (beyond)
    (MERGE, "03296a0e-d169-416c-9977-4397b14d807f"),  # # Attach distance and band to every matched event by looking up each event's BBL
    ("h", 3, 'Save the cleaned files'),
    (MERGE, "5be99c5d-c7a2-4c58-94b9-fc9e026db3d2"),  # permits_clean = permit_events.dropna(subset=["bbl"]).reset_index(drop=True)
    ("h", 3, 'Permit records at each cleaning step'),
    (MERGE, "d2aa6150-affd-4841-a5a8-6245f901f8b4"),  # # Permit records at each cleaning step, by system
    ("h", 3, 'Violation records at each cleaning step'),
    (MERGE, "d728d930-9276-4b8f-b436-5c9c2ce80a9a"),  # # Violation records at each cleaning step
    ("h", 2, 'Time Scope'),
    ("h", 3, 'Study periods'),
    (AN, "742438ed-32a8-40b2-a12e-8900f55be054"),  # announce_year = 2022
    (AN, "39bb3b42-6d45-436e-a566-4eb38dd6fecc"),  # # Keep complete years records only
    ("h", 3, 'Records by distance band'),
    (AN, "fa3410fe-f4dc-4fea-ae9a-8e5187ce7a64"),  # # Permits and violations in each distance band (complete years only)
    ("h", 3, 'Records before and after the announcement'),
    (AN, "d49d90cf-accb-444b-8220-02080be2e734"),  # # Permits and violations before and after the announcement
    ("h", 2, 'Census Tracts'),
    ("h", 3, 'Census tract and neighborhood boundaries'),
    (AN, "10adf7c7-ddca-4ff9-a7c0-0040d20df96e"),  # tracts_path = data_dir / "tracts_bk_qn_residential.gpkg"
    ("h", 3, 'Put each permit and violation in its census tract'),
    (AN, "2cd201a8-fec1-4951-8f46-3067adc102ea"),  # # Attach each permit's lot coordinates, then make points
    (AN, "b832e1d0-9973-480c-8746-c95aa05162d6"),  # # Spatial join permits to census tracts (only the ID is needed here)
    (AN, "6aaee5ec-1c2b-48b8-b2ba-65f67ec7d62d"),  # # Label the two equal-length periods
    (AN, "4f94cb83-acdf-4f39-ba89-ec3f0e7a7799"),  # # Same three steps for violations: lot coordinates, spatial join to tracts, period labels
    ("h", 3, 'Count permits, violations and lots per tract'),
    (AN, "ad3b1dad-fdee-4930-9887-29d31473181a"),  # # Permits per tract in "pre" period
    (AN, "8292d7f0-d497-4888-ba33-628fb71c68f0"),  # # Permits per tract in "post" period
    (AN, "a88c4cba-7742-43ba-ac8e-f69b16a6a12e"),  # # Violations per tract in each period
    (AN, "1a4f9d4f-31d1-465a-9485-29be03ffba92"),  # # Lots per tract, to compare permit activity per 1,000 lots
    ("h", 3, 'Merge the counts onto the tracts'),
    (AN, "1d09409e-c49e-4da1-a6e2-b79c0edf9bf8"),  # # Merge onto the tract polygons with how="left" to keep tracts with no permits
    (AN, "1e15a660-73d8-4d84-af2c-1777405da131"),  # # Same merge for violations, with the lots per tract from above
])

pages["analysis/permits.ipynb"] = ("Permitting Activity and Risky Construction: Exploratory Analysis", True, [
    ("intro", """This page includes the initial exploration of construction activity and construction-related violations across space and time. It begins with a look at the total permit and violation counts per 1,000 lots issued post-announcement 2022-2025 in each neighborhood in Brooklyn and Queens. This gives an initial sense of which neighborhoods rank highest for general development activity and risky construction activity. Two choropleth maps then demonstrate the percent change in total permits, and violations within each census tract. Finally, the analysis explores how permitting and construction violation trends differ based on their distance to the IBX line."""),
    ("h", 2, 'Setup'),
    ("h", 3, 'Imports'),
    (AN, "016ee67b-c06d-4a7d-9f7f-cfa4cd168193"),  # from pathlib import Path
    ("h", 3, 'Color palette'),
    (AN, "647f08a4-e155-45bc-a3ff-e5a0b163020a"),  # # Distance band colors: copper (Near), plum (Middle), warm grey (Far)
    ("h", 3, 'Load the cleaned data'),
    (AN, "3cb0063e-17fd-4bff-8249-c6e8914ac6f8"),  # data_dir = Path("data")
    ("h", 3, 'Convert PLUTO lots from polygons to points'),
    (AN, "36aade25-b76b-4a04-bb74-47ea7e9338b4"),  # # One point per lot: the center of the lot, in feet (EPSG:2263)
    (AN, "79a4625c-f766-41d3-9db6-31d3169caea2"),  # lot_points.head()
    (AN, "484e6aca-dd0c-4525-9ab7-cd46dca2a9a2"),  # print(permits.shape, violations.shape, lots.shape, lots.crs)
    ("h", 2, 'Where Was Construction Activity Concentrated After the Announcement?'),
    ("h", 3, 'Which neighborhoods issued the most permits per lot during the post-announcement period?'),
    (AN, "ea3b8c82-6ee4-4661-ba89-737557a0ea73"),  # # Post-announcement permits per 1,000 lots, by neighborhood
    ("interpret", """The neighborhoods with the most initial permits per 1,000 lots in 2022–2025 are established development hotspots far from the IBX: Downtown Brooklyn-DUMBO-Boerum Hill (about 2,070 per 1,000 lots), Long Island City-Hunters Point (about 1,960) and Brooklyn Heights (about 1,840). Meanwhile, none of the 30 neighborhoods along the IBX, shaded in copper, falls in the top 10, so the IBX corridor doesn’t stand out for permitting activity."""),
    ("h", 3, 'Which neighborhoods had the most construction violations per lot?'),
    (AN, "b4612b6f-f46c-492b-8d22-2929ce88f8ec"),  # # Post-announcement violations per 1,000 lots, by neighborhood
    ("interpret", """Some of the same neighborhoods with high permitting activity are similarly represented in the top ranks for construction violations per 1,000 lots. Nevertheless, the neighborhoods along the IBX corridor appear higher in the list, with Flatbush notably being in the top 10. The corridor isn't building more than the rest of Brooklyn and Queens, but it appears to draw slightly more construction violations relative to its size."""),
    ("h", 2, 'Where Did Permits and Violations Rise or Fall After the Announcement?'),
    ("h", 3, 'How is change between the two periods measured?'),
    (AN, "0630999c-8fd5-41da-9f4e-5732973af19e"),  # # Percent change, permits per 1,000 lots, and distance to the IBX (miles)
    (AN, "463abbca-d5f5-42a9-a7b5-e864329a0eb2"),  # # Percent change, violations per 1,000 lots, and distance to the IBX (miles)
    ("h", 3, 'Where did permitting grow or decline?'),
    (AN, "85a9516d-b4ba-4822-b4ed-6a2ac13f381c"),  # # Location of the building collapse at 1321 Flatbush Ave, Brooklyn
    ("interpret", """Across Brooklyn and Queens, permitting appears to be mostly in decline, with some larger pockets of growth in Eastern Queens, Downtown and Northern Brooklyn, as well as the middle region of the IBX corridor. This area includes the neighborhoods of Brownsville, and East New York. The area where the building collapsed saw around a 16% decline in permitting in the last four years compared to the 2018-2021 period."""),
    ("h", 3, 'Where did construction violations grow or decline?'),
    (AN, "a8d266b6-bb73-4a09-ab2a-826ac4d7d62c"),  # # Same choropleth for violations
    ("interpret", """Construction violations appear to have declined at an even steeper rate than permitting across the two boroughs. Only three census tracts that fall within a ½ mile of the IBX line saw above a 25% growth in violations issued. Meanwhile, the area of the collapse site saw a 66% decline."""),
    ("h", 2, 'Did Activity Change More Near the IBX Than Farther Away?'),
    (AN, "b0b27cd7-22a3-4b3a-96d9-6739a023d1bd"),  # map_year = 2025
    ("h", 3, 'How many permits and violations were recorded each year in each band?'),
    (AN, "43f49d1e-834f-44eb-bd2e-36cf65f968ce"),  # # Number of events per year in each band
    ("h", 3, 'How can bands of very different sizes be compared?'),
    ("md", """Each distance band occupies vastly different total areas. To compare the permit or violations counts within them against each other, the counts must be standardized. This analysis does so by turning each year’s count into an index. In effect, the count is divided by the pre-2022 average for its respective distance band (far, middle, near). Thus, an index of 100 means a typical pre-announcement year for that band, while an index of 120 means the band is 20% more active."""),
    (AN, "08cd91b1-d528-4d11-a575-2d1c70ee2bf9"),  # # Average yearly count before the announcement, per band
    (AN, "d24fa38e-c89a-454e-b805-0a1d950824fa"),  # permit_counts = permit_counts.merge(permit_base, on="band")
    (AN, "bcc69a07-ad98-487a-9576-718ee9b0ba00"),  # # Repeat the three steps for violation_counts (violation_base, merge, index)
    (AN, "a1990624-39f5-401d-8d3d-91dae3914095"),  # violation_counts = violation_counts.merge(violation_base, on="band")
    ("h", 3, 'Did the Near band pull ahead after 2022?'),
    (AN, "26aa6db4-ec8e-4439-a948-04de6d3a7cfd"),  # permit_chart = permit_counts.hvplot.line(
    (AN, "d8329c7a-cc36-4f01-8f30-f3eb6d68fac9"),  # # Build violation_final the same way
    (AN, "e4d3529b-b58d-40ab-b4e5-d72a98f71bc5"),  # # Side by side
    ("interpret", """The initial permits that fall in the Near band did not outpace its neighbors after the 2022 announcement. Permits across all distances fell drastically during the COVID years of 2020-2021 and have all since struggled to catch up to the past levels. Violations exhibit a similar pattern, with a big drop in 2020. They spike back up, however, in 2021, to nearly reach each bands’ pre-2022 average, only to drop back down again. Still, the graph shows that construction sites in violation of city construction codes in the Near band are slightly more prevalent in the post-2022 announcement period than in other distance bands, though the gap is small."""),
    ("h", 3, 'Does the result hold without the COVID years in the baseline?'),
    (AN, "71e26327-8e96-4b6f-8d39-ea7840ae5727"),  # # Pre-COVID baseline: average yearly count in 2017-2019, per band
    (AN, "8bace476-8551-4ea0-9be0-1ff3bcb266bd"),  # # Same y-axis for all four trend charts (pre-2022 and 2017-2019 baselines)
    ("interpret", """Yes. Using 2017–2019 as the baseline lowers every band's index, because those years were busier than 2020–21, but the comparison between bands stays the same. The permits in the Near band still follow the other bands, and violations in the Near band stay a few points above the others."""),
])

pages["analysis/violations.ipynb"] = ("Risky Construction Sites: Cluster Analysis", True, [
    ("intro", """While the previous exploratory analysis revealed few signs that the IBX has had any influence in changing patterns of development and violation-drawing construction, this section performs a cluster analysis, using DBSCAN, to identify any potential hotspots of risky construction and how they have shifted over time. The analysis seeks to answer whether sites near the IBX were more likely to be part of a hotspot cluster after the line was announced."""),
    ("h", 2, 'Setup'),
    ("h", 3, 'Imports'),
    (AN, "016ee67b-c06d-4a7d-9f7f-cfa4cd168193"),  # from pathlib import Path  (its output loads the library for the interactive charts)

    # 1. Why clusters

    # 2. How the clusters were found
    ("h", 2, 'How Were the Clusters Found?'),
    ("h", 3, 'Which violations are clustered?'),
    ("md", """The analysis remains focused on the area around the corridor by clustering only construction violations that occur within the Near and Middle bands or 1½ miles of the future line.  The analysis clusters lots that have at least one construction violation tied to them rather than counting each individual violation event. This ensures that one lot does not form a cluster itself if it has several violation records."""),
    (AN, "1c7b2c66-b891-484d-a581-f08ffb10ac51"),  # # Construction violations in the study area (Near + Middle: within 1 1/2 miles of the IBX)
    ("h", 3, 'How close do sites need to be to form a cluster?'),
    ("md", """The two parameters in DBSCAN are ‘eps’, or the distance and ‘min_samples’. Here, ‘eps’ is set to 500 feet, meaning that lots within 500 ft of each other may count as neighbors. The minimum number of neighboring lots required to create a core point is set by ‘min_samples’. In this analysis, ‘min_samples’ is 15, so a lot can be the core of a cluster if it is within 500 ft of 15 other lots, including itself. Lots that are not captured by these parameters and fall outside of a cluster are labeled as noise."""),
    (AN, "f8e7147c-af05-4075-833c-7a866ff38a45"),  # eps = 500  # feet: about two short blocks
    (AN, "c59cf9ed-26b1-4000-8a69-c41809fd55e2"),  # # Same settings for both periods, so the results are comparable

    # 3. What changed
    ("h", 2, 'Did Hotspots of Risky Construction Shift Toward the IBX?'),
    ("h", 3, 'Where were the clusters in each period?'),
    (AN, "54cc840c-ad7c-45cd-8721-df9c4502f3c8"),  # fig, axes = plt.subplots(1, 2, figsize=(14, 8))
    ("interpret", """For violations issued between 2018-2021, DBSCAN identified 116 clusters, while for those issued between 2022-2025, DBSCAN located 110 clusters. In this later period, the clusters were smaller and scattered, and lots labeled as noise increased from 36% to 45%. Generally, risky construction sites became less concentrated around the IBX corridor after the announcement."""),
    ("h", 3, 'Are violation sites near the IBX more likely to be part of a hotspot?'),
    (AN, "f5365234-21b4-432f-bf72-82bcff9eb69e"),  # # Clustered lots only (drop noise)
    (AN, "28b7a89e-fe90-4f0e-841b-342d36235410"),  # # Share of violation lots in a cluster, Near vs. Middle band, paired by period
    ("interpret", """This cluster analysis reveals that, post-announcement, violation sites near the IBX are not more likely to be part of a cluster or hotspot of other violation sites. In fact, this likelihood has decreased over time, with only 56% of Near-band violation sites making up the total sites within a cluster in 2022-2025, compared to 63% in 2018-2021. Similarly, while 65% of Middle band violation sites fell inside clusters in 2018-2021, this share fell to 54% in 2022-2025."""),
    ("h", 3, 'Do the results depend on the cluster settings?'),
    (AN, "874e06a8-0b37-444d-b652-6085ee1c2113"),  # # Try several parameter combinations on each period and collect the results in one table
    (AN, "7838395f-5cfc-4466-aaa8-976f7f5047fc"),  # # The four measures side by side
    ("interpret", """The results of the DBSCAN analysis can vary according to the parameter settings. Testing two other parameter settings for eps and min_samples revealed a similar pattern of greater noise and smaller, scattered clusters. Across all settings, the share of Near and Middle band violation lots in a cluster decreases by a similar degree, which further confirms that the earlier observations did not depend on the choice of eps and min_samples."""),

    ("h", 2, 'Where Did Clusters Appear, Persist or Disappear Along the Line?'),
    ("h", 3, 'Preparing the map layers'),
    (AN, "23baa24b-0978-4489-b781-7ff4af6a4443"),  # # Clustered lots as points
    (AN, "91d02159-45bc-4a69-96f3-978f96f8d3cf"),  # # IBX route first: it sets the map's starting view
])


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

notebooks = {}


def read_notebook(name):
    if name not in notebooks:
        notebooks[name] = nbformat.read(project / name, as_version=4)
    return notebooks[name]


def find_cell(name, cell_id):
    """Return the code cell in `name` with this cell ID."""
    for cell in read_notebook(name).cells:
        if cell.cell_type == "code" and cell.get("id") == cell_id:
            return cell
    sys.exit(f"\nNo code cell with ID {cell_id} in {name}.\n"
             f"It was probably split, merged, copied or deleted. Run\n"
             f"    python build_pages.py --list {name}\n"
             f"and replace the ID in build_pages.py with the cell's new one.")


def todo(text):
    return f"::: {{.callout-tip}}\n## To add\n{text}\n:::"


def intro(text):
    if text is None:
        text = '::: {.callout-tip}\n## To write\nShort description of what this section does.\n:::'
    return f"## In this section\n\n{text}"


def describe(prompt):
    return f"::: {{.callout-tip}}\n## To write\n{prompt}\n:::"


def interpret(prompt):
    return f'::: {{.callout-note appearance="simple"}}\n## Interpretation\n{prompt}\n:::'


def preview(name, cell_id, title, legend=None):
    """Box with a cell's output table (no code), or a reminder if the cell hasn't been run.
    An optional legend (Markdown) goes in a smaller box under the table."""
    cell = find_cell(name, cell_id)
    tables = [o["data"]["text/html"] for o in cell.outputs
              if o.get("output_type") in ("execute_result", "display_data") and "text/html" in o.get("data", {})]
    if tables:
        body = "```{=html}\n" + "".join(tables[-1]) + "\n```"
    else:
        body = f"Run `{name}` and save it to fill in this table, then rebuild."
    if legend:
        body += f"\n\n::: {{.table-legend}}\n{legend}\n:::"
    return f'::: {{.callout-note appearance="simple"}}\n## {title}\n\n{body}\n:::'


def build(path, title, code_fold, spec):
    nb = nbformat.v4.new_notebook()
    nb.metadata = read_notebook(MERGE).metadata  # Python kernel info
    front_matter = f'---\ntitle: "{title}"\ncode-fold: {str(code_fold).lower()}\n---'
    nb.cells.append(nbformat.v4.new_raw_cell(front_matter))
    for item in spec:
        if item[0] == "h":
            nb.cells.append(nbformat.v4.new_markdown_cell("#" * item[1] + " " + item[2]))
        elif item[0] == "todo":
            nb.cells.append(nbformat.v4.new_markdown_cell(todo(item[1])))
        elif item[0] == "interpret":
            nb.cells.append(nbformat.v4.new_markdown_cell(interpret(item[1])))
        elif item[0] == "intro":
            nb.cells.append(nbformat.v4.new_markdown_cell(intro(item[1])))
        elif item[0] == "describe":
            nb.cells.append(nbformat.v4.new_markdown_cell(describe(item[1])))
        elif item[0] == "md":
            nb.cells.append(nbformat.v4.new_markdown_cell(item[1]))
        elif item[0] == "preview":
            nb.cells.append(nbformat.v4.new_markdown_cell(preview(*item[1:])))
        else:
            cell = find_cell(*item)
            new = nbformat.v4.new_code_cell(cell.source, outputs=cell.outputs,
                                            execution_count=cell.get("execution_count"))
            new.metadata = cell.metadata
            nb.cells.append(new)
    nbformat.validate(nb)
    nbformat.write(nb, site / path)
    n_code = sum(c.cell_type == "code" for c in nb.cells)
    print(f"wrote {path}: {n_code} code cells")


def list_cells(name):
    """Print every code cell in a notebook with its ID, marking those already on the site."""
    if not name.endswith(".ipynb"):
        name += ".ipynb"
    used = {}
    for path, (title, code_fold, spec) in pages.items():
        for item in spec:
            if item[0] == name:
                used[item[1]] = path
    for cell in read_notebook(name).cells:
        if cell.cell_type == "code" and cell.source.strip():
            where = used.get(cell.get("id"), "not on site")
            first = cell.source.splitlines()[0][:70]
            print(f'"{cell.get("id")}"  [{where}]  {first}')


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--list":
        list_cells(sys.argv[2])
    else:
        for path, (title, code_fold, spec) in pages.items():
            build(path, title, code_fold, spec)
