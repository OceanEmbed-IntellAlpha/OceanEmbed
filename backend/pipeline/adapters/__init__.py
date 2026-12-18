"""
Satellite and Reanalysis Data Adapters.

Harmonizes heterogeneous Earth Observation NetCDF files into canonical
spatial grid (0.25° x 0.25°, 5°N–30°N, 45°E–105°E) and time coordinates.
"""

from backend.pipeline.adapters.sst_ostia import OSTIAAdapter
from backend.pipeline.adapters.sss_cmems import CMEMSAdapter
from backend.pipeline.adapters.ssh_duacs import DUACSAdapter
from backend.pipeline.adapters.currents_oscar import OSCARAdapter
from backend.pipeline.adapters.winds_ccmp import CCMPAdapter
from backend.pipeline.adapters.target_glorys import GLORYSAdapter
from backend.pipeline.adapters.validation_argo import ArgoAdapter
from backend.pipeline.adapters.gridded_argo_incois import INCOISGriddedArgoAdapter

__all__ = [
    "OSTIAAdapter",
    "CMEMSAdapter",
    "DUACSAdapter",
    "OSCARAdapter",
    "CCMPAdapter",
    "GLORYSAdapter",
    "ArgoAdapter",
    "INCOISGriddedArgoAdapter",
]
