# 🌍 Geospatial Learning Portfolio

Welcome to my learning repository! This project serves as a digital portfolio showcasing my journey in GIS, Spatial Data Engineering, and Automation.

## 🚧 Work in Progress (Self-Learning)

### 🛠️ PyQGIS Practice
* **Status:** 🛠️ Active Self-Learning (in progress)
* **Focus:** Learning PyQGIS scripting for vector data workflows: layer management, attribute filtering, and feature querying in QGIS.
* **Goal:** Building towards automation of repetitive GIS tasks (batch processing, export, reporting) through hands-on practice.  Automation scripts will be added in upcoming days.
  

---

## ✅ Completed Upskilling

* QGIS: Successfully upskilled through independent self-learning.
* Spatial SQL: Gained practical experience in PostgreSQL & PostGIS by writing spatial SQL queries for vector data filtering and basic database workflows.
* Core Python: Built a strong foundation in Python fundamentals, including data structures, control flow, functions, and list operations for GIS scripting.

## 🚀 Future Roadmap

* **ETL & Data Pipelines:** Mastering **FME** for complex spatial data transformation and integration.
* **Advanced Analytics:** Exploring **GeoAI** for spatial machine learning and automated feature extraction.
* **GIS Platforms & Modeling:** Expanding expertise in **ArcGIS** and **QGIS Model Designer** to build end-to-end GIS solutions.

### 📅 PyQGIS Learning Progress & Concepts Covered

Here is the structured breakdown of the PyQGIS concepts practiced across each day:

| Day | Level | Topics Covered | Key Concepts Applied |
| :--- | :--- | :--- | :--- |
| **Day 1** | `Basic` | **Layer Access & Attribute Filtering** | `QgsProject.instance()`, `mapLayersByName()`, `.getFeatures()`, list operations, and attribute filtering |
| **Day 2** | `Intermediate` | **Geometry Extraction & Coordinates** | Spatial geometry handling (`feature.geometry()`), `.isEmpty()` check, `.asPoint()`, and GPS Coordinates (`.x()`, `.y()`) |
| **Day 3** | `Intermediate` | **Layer Metadata & Attribute Inspection** | `QgsWkbTypes` geometry identification, Bounding Box/Extent (`.extent()`), field mapping, `.uniqueValues()`, and sample parsing with `enumerate()` |
| **Day 4** | Intermediate–Advanced | Geoprocessing & Vector Layer Creation (QGIS Console) | processing.run(), native:buffer, creating memory/output vector layers, QgsVectorFileWriter, and basic PostGIS layer loading |
| **Day 5** | Advanced | Standalone Headless PyQGIS Automation (PostGIS to GeoPackage) | QgsApplication.initQgis(), Processing.initialize(), psycopg2 PostGIS fetch, in-memory QgsVectorLayer, native:reprojectlayer (EPSG:32644), native:buffer (500m dissolved .gpkg), and os.getenv() for GitHub security |
| **Day 6** | Advanced | Standalone Headless PyQGIS Automation (Clip & Point Count) |  PostGIS ETL (`psycopg2`), CRS Reprojection (`EPSG:4326` → `EPSG:32644`), Individual 500m Buffers (`native:buffer`), Vector Clipping (`native:clip`), Point-in-Polygon Count (`native:countpointsinpolygon`), Secure Credentials (`os.getenv`) |
