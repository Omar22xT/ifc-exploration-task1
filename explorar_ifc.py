"""
explorar_ifc.py

Descripción:
Script que explora un modelo IFC y muestra:

- Espacios (IfcSpace) agrupados por piso con su área
- Puertas (IfcDoor) y los espacios que conectan

Stack:
Python + IfcOpenShell

Uso:
python explorar_ifc.py
"""
import ifcopenshell
from collections import defaultdict

ifc = ifcopenshell.open("Duplex_A.ifc")


# ---------- FUNCIONES ----------
def get_area(space):
    if not hasattr(space, "IsDefinedBy") or not space.IsDefinedBy:
        return None

    for rel in space.IsDefinedBy:
        if rel.is_a("IfcRelDefinesByProperties"):
            prop_def = rel.RelatingPropertyDefinition

            if prop_def.is_a("IfcElementQuantity"):
                for q in prop_def.Quantities:
                    if q.is_a("IfcQuantityArea"):
                        return q.AreaValue
    return None


def get_storey(space):
    if not hasattr(space, "Decomposes") or not space.Decomposes:
        return "Sin piso"

    for rel in space.Decomposes:
        if rel.is_a("IfcRelAggregates"):
            storey = rel.RelatingObject
            if storey and storey.is_a("IfcBuildingStorey"):
                return storey.Name or "Piso sin nombre"

    return "Sin piso"


# ---------- ESPACIOS AGRUPADOS ----------
print("\n--- ESPACIOS ---")

pisos = defaultdict(list)

for space in ifc.by_type("IfcSpace"):
    name = space.Name or "Sin nombre"
    long_name = space.LongName or ""
    area = get_area(space)
    piso = get_storey(space)

    pisos[piso].append((name, long_name, area))

for piso, espacios in pisos.items():
    print(f"\n{piso}:")
    for name, long_name, area in espacios:
        area_text = f"{area:.2f} m²" if area else "Área no encontrada"
        print(f"- {name} ({long_name}) — {area_text}")


# ---------- PUERTAS CONECTANDO ESPACIOS ----------
print("\n--- PUERTAS ---")

for door in ifc.by_type("IfcDoor"):
    door_name = door.Name or "Puerta sin nombre"

    connected_spaces = []

    if hasattr(door, "ProvidesBoundaries") and door.ProvidesBoundaries:
        for rel in door.ProvidesBoundaries:
            space = rel.RelatingSpace
            if space:
                space_label = f"{space.Name} ({space.LongName})"
                if space_label not in connected_spaces:
                    connected_spaces.append(space_label)

    if len(connected_spaces) >= 2:
        print(f"- {door_name} conecta: {connected_spaces[0]} ↔ {connected_spaces[1]}")
    elif len(connected_spaces) == 1:
        print(f"- {door_name} conecta con: {connected_spaces[0]}")
    else:
        print(f"- {door_name}: no se encontraron espacios conectados")