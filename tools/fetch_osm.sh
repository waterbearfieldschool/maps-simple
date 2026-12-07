#!/usr/bin/env bash
# Download the OpenStreetMap data the Hannan farm map is built from.
# Usage: tools/fetch_osm.sh DOWNLOAD_DIR
# Then:  python3 -I tools/build.py DOWNLOAD_DIR hannan-farm/data.js 42.40530,-71.31932
set -euo pipefail
DL=${1:?download directory}
mkdir -p "$DL/rel"
OVERPASS=https://overpass-api.de/api/interpreter
UA="maps-simple/1.0"

# trails, conservation land (ways; relations by id below), hiking routes
Q='[out:json][timeout:60];(way["highway"~"path|footway|track|bridleway|cycleway|steps"](42.392,-71.345,42.420,-71.295);way["leisure"="nature_reserve"](42.392,-71.345,42.420,-71.295);relation["leisure"="nature_reserve"](42.392,-71.345,42.420,-71.295);way["boundary"="protected_area"](42.392,-71.345,42.420,-71.295);relation["boundary"="protected_area"](42.392,-71.345,42.420,-71.295);relation["route"="hiking"](42.392,-71.345,42.420,-71.295););out geom tags;'
curl -sf -m 120 -A "$UA" --data-urlencode "data=$Q" "$OVERPASS" -o "$DL/trails.json"

# named roads, the railroad and named water, for labels
Q='[out:json][timeout:60];(way["highway"~"^(primary|secondary|tertiary|residential|unclassified)$"]["name"](42.394,-71.338,42.417,-71.301);way["railway"="rail"](42.394,-71.338,42.417,-71.301);way["natural"="water"]["name"](42.394,-71.338,42.417,-71.301););out geom tags;'
curl -sf -m 120 -A "$UA" --data-urlencode "data=$Q" "$OVERPASS" -o "$DL/roads.json"

# full geometry of each relation (land boundaries, Bay Circuit Trail) from the OSM API
for id in $(python3 -I -c "import json,sys; print(' '.join(str(e['id']) for e in json.load(open(sys.argv[1]))['elements'] if e['type']=='relation'))" "$DL/trails.json"); do
  curl -sf -m 60 -A "$UA" "https://api.openstreetmap.org/api/0.6/relation/$id/full.json" -o "$DL/rel/$id.json"
  sleep 0.5
done
echo "done: $DL"
