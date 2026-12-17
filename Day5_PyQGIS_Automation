"""
Day 5: Standalone Headless PyQGIS Automation (PostGIS to GeoPackage)
--------------------------------------------------------------------
Description:
    Connects to a local PostGIS database, loads the Hyderabad hospitals
    point layer into QGIS in headless mode (no GUI), generates a 500m
    dissolved buffer, and exports the result as a GeoPackage (.gpkg).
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
    QgsProcessingException
)
from qgis.PyQt.QtCore import QVariant

# 1. Initialize QGIS in Headless Mode (No GUI)
QgsApplication.setPrefixPath("/Applications/QGIS.app/Contents/Resources", True)
qgs = QgsApplication([], False)
qgs.initQgis()

# 2. Auto-detect Processing Plugin Path & Initialize
for root_dir in ["/Applications/QGIS.app/Contents/Resources", "/Applications/QGIS.app/Contents/Frameworks"]:
    for dirpath, dirnames, _ in os.walk(root_dir):
        if "processing" in dirnames and dirpath not in sys.path:
            sys.path.append(dirpath)
            break

import processing
from processing.core.Processing import Processing
Processing.initialize()

# 3. Database Configuration
DB_NAME = "gisdb"
DB_USER = "postgres"
DB_PASS = os.getenv("POSTGIS_PASSWORD", "YOUR_POSTGIS_PASSWORD")
output_gpkg_path = os.path.expanduser("~/Desktop/hyd_hospitals_500m_buffer.gpkg")

try:
    # 4. Fetch Spatial Data from PostGIS
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host="localhost", port=5432)
    cur = conn.cursor()

    cur.execute("SELECT f_table_schema, f_table_name, f_geometry_column, srid FROM geometry_columns;")
    tables = cur.fetchall()
    if not tables:
        raise ValueError("No spatial tables found in gisdb.")

    target = next((t for t in tables if t[1] == "hyd_hospitals"), tables[0])
    schema_name, table_name, geom_col, srid = target
    print(f"Fetching PostGIS Table -> {schema_name}.{table_name} ({geom_col}, EPSG:{srid})")

    cur.execute(f"""
        SELECT column_name FROM information_schema.columns 
        WHERE table_schema = '{schema_name}' AND table_name = '{table_name}' AND column_name != '{geom_col}';
    """)
    attr_cols = [row[0] for row in cur.fetchall()]
    cols_sql = ", ".join([f'"{c}"' for c in attr_cols])
    select_sql = f'SELECT {cols_sql + ", " if cols_sql else ""}ST_AsText("{geom_col}") FROM "{schema_name}"."{table_name}" WHERE "{geom_col}" IS NOT NULL;'
    
    cur.execute(select_sql)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    # 5. Build in-memory QGIS Vector Layer
    mem_layer = QgsVectorLayer(f"Point?crs=EPSG:{srid}", table_name, "memory")
    provider = mem_layer.dataProvider()
    provider.addAttributes([QgsField(col, QVariant.String) for col in attr_cols])
    mem_layer.updateFields()

    features = []
    for row in rows:
        feat = QgsFeature(mem_layer.fields())
        if attr_cols:
            feat.setAttributes([str(v) if v is not None else "" for v in row[:-1]])
        feat.setGeometry(QgsGeometry.fromWkt(row[-1]))
        features.append(feat)

    provider.addFeatures(features)
    mem_layer.updateExtents()
    print(f"Loaded {mem_layer.featureCount()} hospital features into QGIS engine.")

    # 6. Reproject from EPSG:4326 (Degrees) to EPSG:32644 (UTM Zone 44N - Meters)
    reprojected = processing.run("native:reprojectlayer", {
        'INPUT': mem_layer,
        'TARGET_CRS': 'EPSG:32644',
        'OUTPUT': 'memory:'
    })
    print("Reprojected layer to EPSG:32644 (Meters).")

    # 7. Execute exact 500m Dissolved Buffer
    result = processing.run("native:buffer", {
        'INPUT': reprojected['OUTPUT'],
        'DISTANCE': 500,
        'SEGMENTS': 16,
        'END_CAP_STYLE': 0,
        'JOIN_STYLE': 0,
        'DISSOLVE': True,
        'OUTPUT': output_gpkg_path
    })
    print(f"Success! Exact 500m dissolved buffer saved to: {result['OUTPUT']}")

except QgsProcessingException as geo_err:
    print(f"Geoprocessing Error: {geo_err}")
except Exception as err:
    print(f"Script Error: {err}")

finally:
    qgs.exitQgis()
    print("QGIS standalone engine closed.")
