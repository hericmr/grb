"""Converte o USDZ do Volkswagen Gol para as malhas nativas do Santos3D."""
from io import BytesIO
from math import ceil
from pathlib import Path, PurePosixPath
import zipfile

from PIL import Image, ImageOps
from pxr import Usd, UsdGeom, UsdShade

from exportar_malha import salvar
from reduzir_gol import reduzir

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "referencias/veiculos/Volkswagen_Gol.usdz"
ATLAS = BASE / "dados/volkswagen-gol.png"
MESH = BASE / "dados/volkswagen-gol.bin"
GLB = BASE / "referencias/veiculos/Volkswagen_Gol.glb"

CELL = 128
PADDING = 3
COLUMNS = 8
PART_COUNT = 18
VERTICES_PER_PART = 30_000
TARGET_WHEELBASE = 2.76
WHEEL_MATERIALS = {"Rims", "Mich_CC_18"}


def bound_material(prim):
    material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
    return material


def material_properties(material, archive):
    color = (0.72, 0.72, 0.72)
    texture = None
    if not material:
        return color, texture

    output = material.GetSurfaceOutput()
    if not output:
        return color, texture
    sources, _ = output.GetConnectedSources()
    if not sources:
        return color, texture

    shader = UsdShade.Shader(sources[0].source.GetPrim())
    diffuse = shader.GetInput("diffuseColor") or shader.GetInput("baseColor")
    if diffuse:
        value = diffuse.Get()
        if value is not None:
            color = tuple(float(channel) for channel in value[:3])
        connection = diffuse.GetConnectedSource()
        if connection:
            texture_shader = UsdShade.Shader(connection[0].GetPrim())
            asset = texture_shader.GetInput("file").Get()
            if asset:
                asset_path = PurePosixPath(asset.path)
                if asset_path.is_absolute() or ".." in asset_path.parts:
                    raise ValueError(f"Caminho de textura inválido: {asset.path}")
                texture = Image.open(BytesIO(archive.read(asset_path.as_posix()))).convert("RGB")
    return color, texture


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Modelo USDZ ausente: {SOURCE}")
    stage = Usd.Stage.Open(str(SOURCE))
    if not stage:
        raise RuntimeError(f"Não foi possível abrir o modelo: {SOURCE}")
    if UsdGeom.GetStageUpAxis(stage) != UsdGeom.Tokens.y:
        raise ValueError("O conversor espera um modelo USD com eixo Y para cima.")

    cache = UsdGeom.XformCache(Usd.TimeCode.Default())
    meshes = [prim for prim in stage.Traverse() if prim.IsA(UsdGeom.Mesh)]
    with zipfile.ZipFile(SOURCE) as archive:
        bindings = {prim.GetPath(): bound_material(prim) for prim in meshes}
        wheel_points = []
        for prim in meshes:
            material = bindings[prim.GetPath()]
            if material and material.GetPrim().GetName() == "Mich_CC_18":
                transform = cache.GetLocalToWorldTransform(prim)
                wheel_points.extend(transform.Transform(point)
                                    for point in UsdGeom.Mesh(prim).GetPointsAttr().Get())

        if not wheel_points:
            raise RuntimeError("Não foi possível localizar as rodas no modelo USDZ.")
        min_y = min(point[1] for point in wheel_points)
        max_y = max(point[1] for point in wheel_points)
        min_z = min(point[2] for point in wheel_points)
        max_z = max(point[2] for point in wheel_points)
        tire_radius = (max_y - min_y) / 2
        wheelbase = (max_z - min_z) - 2 * tire_radius
        meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)
        scale = TARGET_WHEELBASE / (wheelbase * meters_per_unit)
        center_z = (min_z + max_z) / 2

        materials = {}
        for prim in meshes:
            material = bindings[prim.GetPath()]
            if material and material.GetPrim().GetName() in WHEEL_MATERIALS:
                continue
            key = material.GetPath() if material else None
            if key not in materials:
                materials[key] = material_properties(material, archive)

        rows = ceil(len(materials) / COLUMNS)
        atlas = Image.new("RGB", (CELL * COLUMNS, CELL * rows))
        material_tiles = {}
        for index, (key, (color, texture)) in enumerate(materials.items()):
            column, row = index % COLUMNS, index // COLUMNS
            left, top = column * CELL, row * CELL
            rgb = tuple(max(0, min(255, round(channel * 255))) for channel in color)
            atlas.paste(rgb, (left, top, left + CELL, top + CELL))
            if texture:
                inner = CELL - 2 * PADDING
                tile = ImageOps.flip(texture.resize((inner, inner), Image.Resampling.LANCZOS))
                atlas.paste(tile, (left + PADDING, top + PADDING))
            material_tiles[key] = (left, top)

        parts = []
        chunk = []

        def finish_chunk():
            nonlocal chunk
            if chunk:
                parts.append(chunk)
                chunk = []

        for prim in meshes:
            material = bindings[prim.GetPath()]
            if material and material.GetPrim().GetName() in WHEEL_MATERIALS:
                continue
            key = material.GetPath() if material else None
            left, top = material_tiles[key]
            points = UsdGeom.Mesh(prim).GetPointsAttr().Get()
            counts = UsdGeom.Mesh(prim).GetFaceVertexCountsAttr().Get()
            indices = UsdGeom.Mesh(prim).GetFaceVertexIndicesAttr().Get()
            transform = cache.GetLocalToWorldTransform(prim)
            primvar = UsdGeom.PrimvarsAPI(prim).GetPrimvar("st")
            uvs = primvar.ComputeFlattened() if primvar and primvar.HasValue() else []
            interpolation = primvar.GetInterpolation() if primvar else ""
            face_offset = 0
            index_offset = 0
            for face_index, count in enumerate(counts):
                face = indices[index_offset:index_offset + count]
                index_offset += count
                for corner in range(1, count - 1):
                    triangle_corners = (0, corner + 1, corner)
                    for face_corner in triangle_corners:
                        point_index = face[face_corner]
                        if not uvs:
                            uv = (0.5, 0.5)
                        elif interpolation == UsdGeom.Tokens.faceVarying:
                            uv = uvs[face_offset + face_corner]
                        elif interpolation in (UsdGeom.Tokens.vertex, UsdGeom.Tokens.varying):
                            uv = uvs[point_index]
                        elif interpolation == UsdGeom.Tokens.uniform:
                            uv = uvs[face_index]
                        else:
                            uv = uvs[0]
                        u = (left + PADDING + max(0, min(1, float(uv[0]))) *
                             (CELL - 2 * PADDING)) / atlas.width
                        v = (top + PADDING + max(0, min(1, float(uv[1]))) *
                             (CELL - 2 * PADDING)) / atlas.height
                        point = transform.Transform(points[point_index])
                        game_point = (-(point[2] - center_z) * meters_per_unit * scale,
                                      point[0] * meters_per_unit * scale,
                                      (point[1] - min_y) * meters_per_unit * scale)
                        chunk.append((*game_point, u, v, 255, 255, 255, 255))
                    if len(chunk) >= VERTICES_PER_PART:
                        finish_chunk()
                face_offset += count
        finish_chunk()

    if len(parts) > PART_COUNT:
        raise RuntimeError(f"A malha exige {len(parts)} partes; atualize PART_COUNT.")
    names = [f"Volkswagen Gol {index + 1:02d}" for index in range(PART_COUNT)]
    vertices = {name: parts[index] if index < len(parts) else []
                for index, name in enumerate(names)}
    centers = {}
    for name, part in vertices.items():
        if not part:
            centers[name] = (0, 0, 0)
            continue
        centers[name] = tuple((min(vertex[axis] for vertex in part) +
                               max(vertex[axis] for vertex in part)) / 2
                              for axis in range(3))

    ATLAS.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(ATLAS)
    atlas_bytes = BytesIO()
    atlas.save(atlas_bytes, format="PNG")
    salvar(vertices, centers, atlas_bytes.getvalue(), MESH, GLB)
    print(f"Volkswagen Gol: {sum(len(part) for part in parts) // 3} triângulos, "
          f"{len(parts)} partes, entre-eixos {TARGET_WHEELBASE:.2f} m.")


if __name__ == "__main__":
    main()
    reduzir()
