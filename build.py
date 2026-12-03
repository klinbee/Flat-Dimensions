import shutil
import zipfile
import yaml
from pathlib import Path
from string import Template
from beet import Context, DataPack, TextFile
from beet.contrib.worldgen import (
    WorldgenDensityFunction,
    WorldgenFeature,
    WorldgenConfiguredFeature,
    WorldgenPlacedFeature,
    WorldgenNoiseSettings,
    WorldgenMaterialRule,
    WorldgenStructure,
    WorldgenTemplatePool,
    WorldgenProcessorList
)


ROOT = Path(__file__).parent
BUILD = ROOT / "build"
SOURCE = ROOT / "src"
WRAPPER = ROOT / "wrapper"


def beet_default(ctx: Context):

    Flat_Dimensions = DataPack(path=SOURCE / "flat_dimensions", extend_namespace=[
        WorldgenDensityFunction,
        WorldgenFeature,
        WorldgenConfiguredFeature,
        WorldgenPlacedFeature,
        WorldgenNoiseSettings,
        WorldgenMaterialRule,
        WorldgenStructure,
        WorldgenTemplatePool,
        WorldgenProcessorList
    ], extend_extra={"LICENSE": TextFile})
    Flat_Dimensions.name = "Flat-Dimensions"


    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir(parents=True, exist_ok=True)


    with open(ROOT / "meta.yaml") as f:
        metadata: dict = yaml.load(f, Loader=yaml.SafeLoader)

    Flat_Dimensions.name += f"-{metadata["version"]}"
    Flat_Dimensions.save(BUILD)
    Flat_Dimensions.save(BUILD, zipped=True)


    with (
        zipfile.ZipFile(BUILD / (Flat_Dimensions.name + ".zip"), "r") as datapackbuild,
        zipfile.ZipFile(BUILD / (Flat_Dimensions.name + ".jar"), "w", compression=zipfile.ZIP_DEFLATED) as modbuild
        ):

        for item in datapackbuild.infolist():
            modbuild.writestr(item, datapackbuild.read(item.filename))

        for file in WRAPPER.rglob("*"):
            if file.is_file():
                rel_path = file.relative_to(WRAPPER).as_posix()
                template = file.read_text(encoding="utf-8")
                rendered = Template(template).safe_substitute(metadata | {
                    "id": "_".join(Flat_Dimensions.name.lower().split("-")[:-1]),
                    "name": " ".join(Flat_Dimensions.name.split("-")[:-1]),
                    "description": Flat_Dimensions.mcmeta.data["pack"]["description"][0]["text"].replace("*", ""), # TODO: Formatting-wise this is very unsafe
                })
                modbuild.writestr(rel_path, rendered.encode("utf-8"))