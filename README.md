# maps-simple

## Hannan Healthy Foods Farm trail and grid map

`hannan-farm/` is a self-contained static web page: a spring 2025 aerial photo of the
Umbrello hay field in Lincoln, MA, with local trails, conservation land, and a UTM grid
for calling positions over the radio. It also makes printable grid sheets.

### Serve it as a web page

Any static web server works; nothing needs building.

```sh
python3 -m http.server 8000 --directory hannan-farm
# then open http://localhost:8000/
```

To let others on the same Wi-Fi open it, add `--bind 0.0.0.0` and give them
`http://<this computer's IP>:8000/`.

For a permanent public address, publish the `hannan-farm/` folder with GitHub Pages,
Netlify or any static host (about 18 MB, mostly photo tiles).

Opening `index.html` straight from disk shows the map, but browsers block reading the
photo tiles from `file://` pages, so print sheets need it served as above. The page
loads Leaflet, jsPDF and fonts from public CDNs, so the viewer needs internet access.

### Print sheets

1. The yellow box is exactly what prints, grid north up. It keeps the shape of the
   paper's map area: drag a corner to change the scale, drag the middle handle to move
   it, or press **Draw a new area** (portrait or landscape follows the shape you drag).
2. Choose paper and layout; changing either reshapes the box around its centre. Pick a
   standard scale, or keep the one the box sets.
   Sheets print in **black and white** by default: greyscale photo, trails as black lines
   with white edges, Drumlin Farm trails dashed, woods roads as white lines with black
   edges, the Bay Circuit Trail as a grey band, closed paths dotted, conservation land as
   a dash-dot outline. Switch **Colour** to *Colour* for a colour printer.
3. Under **Grid and labels**, set the spacing (1 km to 10 m; on screen and paper the grid steps up to the finest spacing that stays readable) and label style:
   - **Grid ref** `091 973`: same digits as MGRS `19T CG 091 973`, good to 100 m
   - **Short local** `91 73`: drops the 10 km digit; unique only within 10 km
   - **Full metres** `309100 E 4697300 N`
   - **Kilometres** `309.1 E 4697.3 N`
4. **Make print sheet**, then **Print** (when served) or **Save PDF**. Print at
   actual size (100%) so the scale bar is true.

Read references across, then up: the line to your left from the top or bottom edge,
then the line below you from a side edge. The farm hoop houses are at grid `091 973`
("zero niner one, niner seven three").

Grid: UTM zone 19T on WGS 84, grid north up on sheets (true north is 1.6° east of it).

### Data and rebuilding

- Photo: MassGIS Massachusetts Aerial Imagery 2025 (15 cm, leaf-off, March to April 2025),
  stitched into 1024 px tiles at zooms 15 to 18, plus 19 over the farm.
- Trails, land boundaries, roads: © OpenStreetMap contributors (ODbL), downloaded
  7 December 2026. Trails inside Drumlin Farm Wildlife Sanctuary are marked as
  admission-only.

To refresh:

```sh
tools/fetch_osm.sh /tmp/osm
python3 -I tools/build.py /tmp/osm hannan-farm/data.js 42.40530,-71.31932
python3 -I tools/tiles.py hannan-farm/tiles /tmp/tile-cache   # re-download photo tiles
```
