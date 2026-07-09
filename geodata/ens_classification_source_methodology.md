# Environmental Stratification of Europe (EnS)

This note documents the source, methodology, projection, and provenance of the real Europe-wide environmental classification currently used in the local verification map:

- [Real EnS verifier](/Users/neon/Documents/AgriDots/output/geodata/verify_ens_real_map.html)

## What This Classification Is

The current map is based on the **Environmental Stratification of Europe (EnS)**, a statistically derived environmental classification of Europe developed by Marc J. Metzger and collaborators.

It is organized at two levels:

- **84 environmental strata**: fine-grained classes
- **13 environmental zones**: broader aggregated groups

This is a **real GIS dataset**, not a raster traced from a publication figure.

## Main Source Links

- European Environment Agency datahub record:
  [Environmental zones in Europe](https://www.eea.europa.eu/en/datahub/datahubitem-view/c8c4144a-8c0e-4686-9422-80dbf86bc0cb)
- University of Edinburgh DataShare archive:
  [Environmental Stratification of Europe](https://datashare.ed.ac.uk/handle/10283/3091)
- Dataset DOI:
  [10.7488/ds/2356](https://doi.org/10.7488/ds/2356)

## Core Methodology References

- Metzger, M. J., Bunce, R. G. H., Jongman, R. H. G., Mucher, C. A., & Watkins, J. W. (2005):
  [A climatic stratification of the environment of Europe](https://doi.org/10.1111/j.1466-822X.2005.00190.x)
- Jongman, R. H. G., Bunce, R. G. H., Metzger, M. J., Mucher, C. A., Howard, D. C., & Mateus, V. L. (2006):
  [Objectives and applications of a statistical environmental stratification of Europe](https://doi.org/10.1007/s10980-005-6428-0)
- Summary of methodology:
  [A statistical stratification of the environment of Europe (PDF)](https://www.pik-potsdam.de/ateam/QASA27_annex2.pdf)

## Methodology Summary

The 84 strata were created by **statistical clustering of environmental similarity across Europe**, not by country boundaries and not by hand drawing.

The method described in the published sources is:

1. Select the most relevant environmental variables across Europe.
2. Use **Principal Components Analysis (PCA)** to compress the variation into a smaller number of major dimensions.
3. Cluster those PCA dimensions using **ISODATA clustering**.
4. Produce **84 environmental strata**.
5. Aggregate the strata into **13 environmental zones** using the mean first principal component values and a consistent naming scheme.

The WUR research portal summary states that:

- **20 relevant environmental variables** were selected
- PCA explained **88%** of the variation in **3 dimensions**
- those dimensions were clustered into the final classes using **ISODATA**

## Variables Used

Across the methodological sources, the EnS is described as being based mainly on climate, with topographic and location variables included. The commonly cited inputs include:

- minimum temperature
- maximum temperature
- precipitation
- sunshine
- altitude
- slope
- latitude
- oceanicity / continentality proxy

The PIK summary PDF describes representative monthly climate inputs and geomorphology-related inputs, including:

- minimum temperature
- maximum temperature
- precipitation
- sunshine
- altitude
- slope
- annual temperature range divided by latitude
- latitude / northing

## Projection and Spatial Framework

According to the packaged dataset readme in `readme_EnSv8.pdf`, version 8 of the dataset:

- was converted to **ETRS89-LAEA 52N 10E**
- was resampled to the **EEA 1 km reference grid**
- was aligned better to the CORINE / LEAC land mask
- added Cyprus in version 8

Projection details from the source `.prj`:

- CRS name: `ETRS_1989_LAEA`
- Projection: `Lambert_Azimuthal_Equal_Area`
- Central meridian: `10`
- Latitude of origin: `52`
- False easting: `4321000`
- False northing: `3210000`

## Why This Is Better Than the 2002 Paper Figure

The 2002 paper figure you originally shared is a **raster image embedded in a PDF**, not a georeferenced GIS layer. That means it cannot be precisely overlaid on a web basemap without the original source grid.

The EnS dataset is better for coordinate plotting because it is:

- a real vector GIS source
- georeferenced
- recognized in peer-reviewed literature
- redistributed through the EEA data ecosystem

## Important Distinction From the 2002 Paper

The EnS dataset is **not exactly the same thing** as the older Figure 1 classification in:

- Bunce et al. (2002), *A comparison of different biogeographical classifications of Europe, Great Britain and Spain*

That older figure refers to a **0.5 degree European classification** and appears to come from earlier or unpublished digital classification work.

So:

- If the goal is **precise GIS overlay**, use EnS.
- If the goal is **exact replication of Figure 1 in the 2002 paper**, EnS is the closest strong public replacement we have found, but not the exact original layer.

## Local Files Used In This Workspace

Downloaded archive:

- [EnSv8.zip](/Users/neon/Documents/AgriDots/output/geodata/source_data/EnSv8.zip)

Original shapefile contents:

- `EnSv8/ens_v8.shp` = 84 strata
- `EnSv8/enz_v8.shp` = 13 zones

Local conversion script:

- [convert_ens_to_geojson.cjs](/Users/neon/Documents/AgriDots/output/geodata/source_data/convert_ens_to_geojson.cjs)

Converted GeoJSON outputs:

- [ens_environmental_strata_wgs84.geojson](/Users/neon/Documents/AgriDots/output/geodata/ens_real/ens_environmental_strata_wgs84.geojson)
- [ens_environmental_zones_wgs84.geojson](/Users/neon/Documents/AgriDots/output/geodata/ens_real/ens_environmental_zones_wgs84.geojson)

## Current Browser Map

The local browser map currently uses the converted EnS data here:

- [verify_ens_real_map.html](/Users/neon/Documents/AgriDots/output/geodata/verify_ens_real_map.html)

By default it now shows:

- **84 strata**

Optional overlays available in the layer control:

- **13 zones**
- **country check points**

## Recognition and Use

This classification is well recognized in European environmental research and monitoring contexts, but it is not the only classification system used in Europe.

Its strengths are:

- continent-wide consistency
- statistical/objective construction
- suitability for monitoring design, stratified analysis, and ecological comparison

It is especially useful when the task is:

- assigning points to broad environmental classes
- building a Europe-wide ecological sampling framework
- comparing regions using a common environmental basis

