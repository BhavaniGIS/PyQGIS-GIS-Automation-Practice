"""
Day 6: Standalone Headless PyQGIS Automation (Clip & Point Count)
-----------------------------------------------------------------
Description:
    Connects to a local PostGIS database in headless mode (no GUI),
    loads the Hyderabad hospitals point layer (EPSG:4326), reprojects
    it to UTM Zone 44N (EPSG:32644), generates 500m buffer zones,
    clips points within those zones, and counts the number of points
    inside each hospital buffer polygon.
"""

import os
import sys
import psycopg2
from qgis.core import (
    QgsApplication,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsField,
    QgsCoordinateReferenceSystem
)
from qgis.PyQt.QtCore import QVariant

# 1. Initialize QGIS Headless
QgsApplication.setPrefixPath("/Applications/QGIS.app/Contents/Resources", True)
qgs = QgsApplication([], False)
qgs.initQgis()

for root_dir in ["/Applications/QGIS.app/Contents/Resources", "/Applications/QGIS.app/Contents/Frameworks"]:
    for dirpath, dirnames, _ in os.walk(root_dir):
        if "processing" in dirnames and dirpath not in sys.path:
            sys.path.append(dirpath)
            break

import processing
from processing.core.Processing import Processing
Processing.initialize()

DB_NAME = "gisdb"
DB_USER = "postgres"
DB_PASS = os.getenv("POSTGIS_PASSWORD", "YOUR_POSTGIS_PASSWORD")
OUTPUT_CLIP_GPKG = os.path.expanduser("~/Desktop/day6_clipped_points.gpkg")
OUTPUT_COUNT_GPKG = os.path.expanduser("~/Desktop/day6_hospital_zone_counts.gpkg")

def load_postgis_layer(cur, table_name, geom_col="geom"):
    cur.execute(f"""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = '{table_name}' AND column_name != '{geom_col}';
    """)
    attr_cols = [row[0] for row in cur.fetchall()]
    cols_sql = ", ".join([f'"{c}"' for c in attr_cols])
    cur.execute(f'SELECT {cols_sql + ", " if cols_sql else ""}ST_AsText("{geom_col}") FROM "{table_name}" WHERE "{geom_col}" IS NOT NULL;')
    rows = cur.fetchall()

    # Force EPSG:4326 explicitly
    layer = QgsVectorLayer("Point?crs=EPSG:4326", table_name, "memory")
    layer.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
    provider = layer.dataProvider()
    provider.addAttributes([QgsField(col, QVariant.String) for col in attr_cols])
    layer.updateFields()

    features = []
    for row in rows:
        feat = QgsFeature(layer.fields())
        if attr_cols:
            feat.setAttributes([str(v) if v is not None else "" for v in row[:-1]])
        feat.setGeometry(QgsGeometry.fromWkt(row[-1]))
        features.append(feat)

    provider.addFeatures(features)
    layer.updateExtents()
    print(f"Loaded '{table_name}': {layer.featureCount()} features")
    return layer

try:
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host="localhost", port=5432)
    cur = conn.cursor()
    cur.execute("SELECT f_table_name, f_geometry_column FROM geometry_columns WHERE f_table_schema = 'public';")
    tables = cur.fetchall()
    print("Tables in DB:", tables)

    hosp_table, hosp_geom = next((t for t in tables if t[0] == "hyd_hospitals"), tables[0])
    other_tables = [t for t in tables if t[0] != hosp_table]
    target_table, target_geom = hosp_table, hosp_geom

    hosp_layer = load_postgis_layer(cur, hosp_table, hosp_geom)
    target_layer = hosp_layer if target_table == hosp_table else load_postgis_layer(cur, target_table, target_geom)
    cur.close()
    conn.close()

    # 2. Reproject BOTH to EPSG:32644 (Meters)
    utm_crs = QgsCoordinateReferenceSystem("EPSG:32644")
    hosp_utm = processing.run("native:reprojectlayer", {
        'INPUT': hosp_layer,
        'TARGET_CRS': utm_crs,
        'OUTPUT': 'memory:'
    })['OUTPUT']

    target_utm = hosp_utm if target_table == hosp_table else processing.run("native:reprojectlayer", {
        'INPUT': target_layer,
        'TARGET_CRS': utm_crs,
        'OUTPUT': 'memory:'
    })['OUTPUT']

    # 3. 500 Meter Buffer (now genuinely in meters!)
    buffer_500m = processing.run("native:buffer", {
        'INPUT': hosp_utm,
        'DISTANCE': 500,
        'SEGMENTS': 16,
        'DISSOLVE': False,
        'OUTPUT': 'memory:'
    })['OUTPUT']

    # 4. Clip points inside 500m buffer
    processing.run("native:clip", {
        'INPUT': target_utm,
        'OVERLAY': buffer_500m,
        'OUTPUT': OUTPUT_CLIP_GPKG
    })

    # 5. Count points inside each 500m zone
    processing.run("native:countpointsinpolygon", {
        'POLYGONS': buffer_500m,
        'POINTS': target_utm,
        'FIELD': 'PT_COUNT',
        'OUTPUT': OUTPUT_COUNT_GPKG
    })

    summary = QgsVectorLayer(OUTPUT_COUNT_GPKG, "counts", "ogr")
    counts = [int(f['PT_COUNT']) for f in summary.getFeatures()]
    print(f"DONE! Zones: {len(counts)} | Min: {min(counts)} | Max: {max(counts)}")

except Exception as e:
    print(f"Error: {e}")
finally:
    qgs.exitQgis()
