## Architecture

The source datapack is located `src/`. It and the mod version are build by `build.py`. The mod version is build with the files of `wrapper/` and metadata provided by `meta.yaml`.

To build use Beet (Python 3.14+ required):
```sh
pip install -r requirements.txt
beet build
```
All datapack and mod artifacts are to be found in `build/`.