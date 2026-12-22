# ==============================================================================
# Title       : Day 4 - Attribute Table Editing & Batch Updates
# Description : PyQGIS script demonstrating iterator traversal (next/while),
#               dictionary-based value mapping, and safe batch attribute updates.
# ==============================================================================

# 1. Import required modules
from qgis.core import QgsProject, QgsField, edit
from qgis.PyQt.QtCore import QVariant

# 2. Target configurations
target_layer_name = 'hyd_primary_roads'
source_field = 'highway'
new_field_name = 'road_zone'

category_map = {
    'motorway': 'ZONE-A',
    'trunk': 'ZONE-A',
    'trunk_link': 'ZONE-A',
    'primary': 'ZONE-A',
    'primary_link': 'ZONE-A',
    'secondary': 'ZONE-B'
}

# 3. Access the layer from the current project
layers = QgsProject.instance().mapLayersByName(target_layer_name)

if not layers:
    print(f"Error: Layer '{target_layer_name}' not found. Please load it in QGIS.")
elif source_field not in layers[0].fields().names():
    print(f"Error: Field '{source_field}' not found in this layer.")
else:
    layer = layers[0]
    # 4. Edit session (auto-commits on exit, rolls back on error)
    with edit(layer):
        if new_field_name not in layer.fields().names():
            layer.addAttribute(QgsField(new_field_name, QVariant.String, len=15))
            layer.updateFields()
        target_idx = layer.fields().indexOf(new_field_name)
        # 5. Iterator + while loop traversal
        feature_iterator = layer.getFeatures()
        updated_records = []
        while True:
            feature = next(feature_iterator, None)
            if feature is None:
                break
            raw_val = str(feature[source_field]).strip().lower()
            assigned_zone = category_map.get(raw_val, 'ZONE-GENERAL')
            layer.changeAttributeValue(feature.id(), target_idx, assigned_zone)
            updated_records.append(feature.id())
    print(f"Total records updated via iterator: {len(updated_records)}")
    # 6. Summary: number of roads in each zone
    zone_count = {}
    for feature in layer.getFeatures():
        zone = feature[new_field_name]
        zone_count[zone] = zone_count.get(zone, 0) + 1
    print("Roads per zone:", zone_count)
