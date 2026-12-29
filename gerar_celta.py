"""Converte o modelo low-poly do Celta para as malhas nativas do Santos3D."""
from io import BytesIO
from pathlib import Path, PurePosixPath
import zipfile

from PIL import Image, ImageOps
from pxr import Usd, UsdGeom, UsdShade

from exportar_malha import salvar

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "referencias/veiculos/low_poly_celta.usdz"
ATLAS = BASE / "dados/celta.png"
MESH = BASE / "dados/celta.bin"
GLB = BASE / "referencias/veiculos/Low-Poly-Celta.glb"
TARGET_WHEELBASE = 2.76
WHEEL_CENTER_HEIGHT = 0.34


def bound_material(prim):
    material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
    return material


def bounds(prim, cache):
    transform = cache.GetLocalToWorldTransform(prim)
    points = [transform.Transform(point) for point in UsdGeom.Mesh(prim).GetPointsAttr().Get()]
    return tuple((min(point[axis] for point in points),
                  max(point[axis] for point in points)) for axis in range(3))


def body_texture(material, archive):
    output = material.GetSurfaceOutput()
    sources, _ = output.GetConnectedSources()
    shader = UsdShade.Shader(sources[0].source.GetPrim())
    diffuse = shader.GetInput("diffuseColor")
    connection = diffuse.GetConnectedSource()
    texture_shader = UsdShade.Shader(connection[0].GetPrim())
    asset = texture_shader.GetInput("file").Get()
    path = PurePosixPath(asset.path)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Caminho de textura inválido: {asset.path}")
    return Image.open(BytesIO(archive.read(path.as_posix()))).convert("RGB")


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
    front_wheels = [prim for prim in meshes if "frente" in prim.GetName()]
    rear_wheels = [prim for prim in meshes if "rodas_de_traz" in prim.GetName()]
    body = next((prim for prim in meshes if prim.GetName().startswith("celta_")), None)
    if len(front_wheels) != 2 or len(rear_wheels) != 1 or body is None:
        raise RuntimeError("Não foi possível identificar carroceria e rodas no USDZ.")

    wheel_bounds = [bounds(prim, cache) for prim in front_wheels + rear_wheels]
    front_z = sum((box[2][0] + box[2][1]) / 2 for box in wheel_bounds[:2]) / 2
    rear_z = (wheel_bounds[2][2][0] + wheel_bounds[2][2][1]) / 2
    wheelbase = (front_z - rear_z) * UsdGeom.GetStageMetersPerUnit(stage)
    scale = TARGET_WHEELBASE / wheelbase
    center_z = (front_z + rear_z) / 2
    center_x = sum((box[0][0] + box[0][1]) / 2 for box in wheel_bounds) / len(wheel_bounds)
    wheel_y = sum((box[1][0] + box[1][1]) / 2 for box in wheel_bounds) / len(wheel_bounds)
    meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)

    with zipfile.ZipFile(SOURCE) as archive:
        material = bound_material(body)
        atlas = ImageOps.flip(body_texture(material, archive))
    primvar = UsdGeom.PrimvarsAPI(body).GetPrimvar("st0")
    if not primvar or not primvar.HasValue():
        raise RuntimeError("A carroceria não contém coordenadas UV st0.")
    uvs = primvar.ComputeFlattened()
    interpolation = primvar.GetInterpolation()
    points = UsdGeom.Mesh(body).GetPointsAttr().Get()
    counts = UsdGeom.Mesh(body).GetFaceVertexCountsAttr().Get()
    indices = UsdGeom.Mesh(body).GetFaceVertexIndicesAttr().Get()
    transform = cache.GetLocalToWorldTransform(body)
    vertices = []
    face_offset = 0
    index_offset = 0
    for face_index, count in enumerate(counts):
        face = indices[index_offset:index_offset + count]
        index_offset += count
        for corner in range(1, count - 1):
            for face_corner in (0, corner, corner + 1):
                point_index = face[face_corner]
                if interpolation == UsdGeom.Tokens.faceVarying:
                    uv = uvs[face_offset + face_corner]
                elif interpolation in (UsdGeom.Tokens.vertex, UsdGeom.Tokens.varying):
                    uv = uvs[point_index]
                elif interpolation == UsdGeom.Tokens.uniform:
                    uv = uvs[face_index]
                else:
                    uv = uvs[0]
                point = transform.Transform(points[point_index])
                game_point = ((point[2] - center_z) * meters_per_unit * scale,
                              (point[0] - center_x) * meters_per_unit * scale,
                              (point[1] - wheel_y) * meters_per_unit * scale +
                              WHEEL_CENTER_HEIGHT)
                vertices.append((*game_point, float(uv[0]), float(uv[1]),
                                 255, 255, 255, 255))
            if len(vertices) > 30_000:
                raise RuntimeError("A malha Celta excede o limite de vértices por peça.")
        face_offset += count

    part = "Celta"
    centers = {part: tuple((min(vertex[axis] for vertex in vertices) +
                            max(vertex[axis] for vertex in vertices)) / 2
                           for axis in range(3))}
    ATLAS.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(ATLAS)
    atlas_bytes = BytesIO()
    atlas.save(atlas_bytes, format="PNG")
    salvar({part: vertices}, centers, atlas_bytes.getvalue(), MESH, GLB)
    print(f"Celta: {len(vertices) // 3} triângulos, entre-eixos normalizado "
          f"para {TARGET_WHEELBASE:.2f} m.")


if __name__ == "__main__":
    main()
