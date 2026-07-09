const fs = require("fs");
const path = require("path");
const shapefile = require("shapefile");
const proj4 = require("proj4");

const ROOT = __dirname;
const SOURCE_DIR = path.join(ROOT, "EnSv8");
const OUT_DIR = path.join(path.dirname(ROOT), "ens_real");

fs.mkdirSync(OUT_DIR, { recursive: true });

const laea =
  "+proj=laea +lat_0=52 +lon_0=10 +x_0=4321000 +y_0=3210000 +ellps=GRS80 +units=m +no_defs";
const wgs84 = "EPSG:4326";

function transformPosition(position) {
  const [x, y] = position;
  const [lon, lat] = proj4(laea, wgs84, [x, y]);
  return [Number(lon.toFixed(6)), Number(lat.toFixed(6))];
}

function transformCoordinates(coordinates) {
  if (typeof coordinates[0] === "number") {
    return transformPosition(coordinates);
  }
  return coordinates.map(transformCoordinates);
}

async function convertLayer(name, outputName) {
  const source = await shapefile.open(
    path.join(SOURCE_DIR, `${name}.shp`),
    path.join(SOURCE_DIR, `${name}.dbf`)
  );
  const features = [];
  while (true) {
    const result = await source.read();
    if (result.done) break;
    const feature = result.value;
    features.push({
      type: "Feature",
      properties: feature.properties,
      geometry: {
        type: feature.geometry.type,
        coordinates: transformCoordinates(feature.geometry.coordinates),
      },
    });
  }

  const collection = {
    type: "FeatureCollection",
    name: outputName.replace(/\.geojson$/, ""),
    crs: {
      type: "name",
      properties: { name: "urn:ogc:def:crs:OGC:1.3:CRS84" },
    },
    metadata: {
      source:
        "Metzger, Marc J. (2018). The Environmental Stratification of Europe, University of Edinburgh, https://doi.org/10.7488/ds/2356",
      original_projection: "ETRS_1989_LAEA",
      converted_to: "WGS84 lon/lat",
    },
    features,
  };

  const outPath = path.join(OUT_DIR, outputName);
  fs.writeFileSync(outPath, JSON.stringify(collection));
  console.log(`${outputName}: ${features.length} features`);
}

(async () => {
  await convertLayer("enz_v8", "ens_environmental_zones_wgs84.geojson");
  await convertLayer("ens_v8", "ens_environmental_strata_wgs84.geojson");
})();
