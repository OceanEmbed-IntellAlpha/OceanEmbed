"""
OceanEmbed Data Harmonization & ETL Pipeline.

Converts multi-source satellite products and ocean reanalysis NetCDF files
into standardized, analysis-ready daily Zarr stores.
"""

from backend.pipeline.downloader import DataDownloader
from backend.pipeline.processor import GridProcessor
from backend.pipeline.generator import TensorGenerator

__all__ = [
    "DataDownloader",
    "GridProcessor",
    "TensorGenerator",
]
