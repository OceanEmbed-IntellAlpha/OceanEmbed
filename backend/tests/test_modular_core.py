"""
Comprehensive unit test suite for OceanEmbed modular core components:
- Grid specifications & coordinate systems
- Feature normalization transforms
- Neural network model architectures & forward passes
- Scientific evaluation metrics
- Storage and reachability utilities
"""

from __future__ import annotations

import numpy as np
import pytest
import torch

from ocean_embed.grid import (
    DOMAIN,
    GLORYS_NATIVE_DEPTHS,
    SIH_DEPTHS,
    SIH_STANDARD_DEPTHS,
    make_grid,
    normalize_lat,
    normalize_lon,
    normalize_depth,
)
from ocean_embed.normalization import (
    NormalizationStats,
    Normalizer,
    apply_surface_norm,
    denormalize_target,
    load_normalization_stats,
    SURFACE_VARS,
)
from ocean_embed.models.baseline import BaselineModel
from ocean_embed.evaluation.metrics import rmse, mae, bias, pearson_r, r_squared
from backend.storage.r2 import is_r2_configured, is_r2_reachable


# ── 1. Grid & Coordinate Tests ───────────────────────────────────────────────

def test_grid_specifications():
    """Verify canonical SIH and GLORYS depth levels and domain boundaries."""
    assert len(SIH_STANDARD_DEPTHS) == 15
    assert len(GLORYS_NATIVE_DEPTHS) == 15
    assert SIH_STANDARD_DEPTHS[0] == 0.0
    assert SIH_STANDARD_DEPTHS[-1] == 1000.0

    assert DOMAIN["lat_min"] == 5.0
    assert DOMAIN["lat_max"] == 30.0
    assert DOMAIN["lon_min"] == 45.0
    assert DOMAIN["lon_max"] == 105.0

    lats, lons = make_grid()
    assert len(lats) == 101
    assert len(lons) == 241
    assert np.isclose(lats[0], 5.0)
    assert np.isclose(lats[-1], 30.0)
    assert np.isclose(lons[0], 45.0)
    assert np.isclose(lons[-1], 105.0)


def test_coordinate_normalization():
    """Verify coordinate normalization scales to [-1, 1]."""
    assert normalize_lat(5.0) == -1.0
    assert normalize_lat(30.0) == 1.0
    assert normalize_lon(45.0) == -1.0
    assert normalize_lon(105.0) == 1.0
    assert normalize_depth(0.0) == 0.0
    assert normalize_depth(1000.0) == 1.0


# ── 2. Normalization Tests ───────────────────────────────────────────────────

def test_surface_normalization_applied():
    """Test surface normalization against normalization stats."""
    raw = np.ones((2, 7, 20, 20), dtype=np.float32) * 28.0
    stats = {
        "surface": {v: {"mean": 28.0, "std": 2.0} for v in SURFACE_VARS}
    }
    normalized = apply_surface_norm(raw, stats, channel_names=SURFACE_VARS)
    assert normalized.shape == (2, 7, 20, 20)
    # Since input matches mean, normalized values should be 0.0
    assert np.allclose(normalized, 0.0)


def test_denormalize_target():
    """Verify target denormalization reconstructs physical units."""
    norm_val = np.zeros((15, 2, 2), dtype=np.float32)
    stats = {"target": [{"depth_m": float(i), "mean": 20.0, "std": 5.0} for i in range(15)]}
    denorm = denormalize_target(norm_val, stats, depth_axis=0)
    assert np.allclose(denorm, 20.0)


# ── 3. Neural Network Model Forward Pass ─────────────────────────────────────

def test_baseline_unet_forward_pass():
    """Test 2D U-Net CNN forward pass on canonical grid shape."""
    model = BaselineModel(
        in_channels=7,
        out_depths=15,
        base_channels=16,  # lightweight for fast unit test
        encoder_depth=3,
        dropout=0.0,
    )
    model.eval()

    # Batch of 1 sample on canonical 101 x 241 grid
    dummy_input = torch.randn(1, 7, 101, 241)
    with torch.no_grad():
        output = model(dummy_input)

    assert output.shape == (1, 15, 101, 241)
    assert not torch.isnan(output).any()


# ── 4. Scientific Evaluation Metrics Tests ───────────────────────────────────

def test_evaluation_metrics():
    """Verify RMSE, MAE, Bias, Pearson r, and R^2 computations."""
    obs = np.array([10.0, 12.0, 14.0, 16.0, 18.0], dtype=np.float32)
    pred = np.array([10.5, 11.5, 14.0, 16.5, 17.5], dtype=np.float32)

    err_rmse = rmse(pred, obs)
    err_mae = mae(pred, obs)
    err_bias = bias(pred, obs)
    r = pearson_r(pred, obs)
    r2 = r_squared(pred, obs)

    assert err_rmse > 0.0
    assert np.isclose(err_rmse, np.sqrt(0.2))
    assert np.isclose(err_mae, 0.4)
    assert np.isclose(err_bias, 0.0)
    assert r > 0.98
    assert r2 > 0.95


# ── 5. Storage Utilities Tests ───────────────────────────────────────────────

def test_r2_reachability_utility():
    """Verify that is_r2_reachable executes safely without crashing."""
    result = is_r2_reachable(timeout=0.1)
    assert isinstance(result, bool)
