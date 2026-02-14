# -*- coding: utf-8 -*-
"""
Created on Tue Feb 10 19:24:08 2026

@author: ASHNER_NOVILLA
"""

import pytest
import pandas as pd
import numpy as np
import os
from src.mmm_validator import check_mmm_parameters, MMMColumnMap, MMMThresholds

# --- Fixtures ---
@pytest.fixture
def valid_data():
    """Returns a single row DataFrame with 'perfect' values (Happy Path)."""
    return pd.DataFrame({
        "Channel": ["TV"],
        "p_value": [0.05],          # Valid: < 0.1
        "Elasticity": [1.5],        # Valid: 0 < x < 3
        "contribution_pct": [30.0], # Valid: 1 < x < 60
        "adstock_half_life": [50.0] # Valid: 1 < x < 150
    })

@pytest.fixture
def threshold_config():
    """Standard configuration from the specs."""
    return MMMThresholds()

# --- Test 1: Happy Path ---
# No errors
def test_happy_path_no_flags(valid_data):
    """
    Verifies that a dataset with ideal values triggers NO flags.
    """
    result = check_mmm_parameters(valid_data)
    
    # Assert no specific flags are True
    assert not result['is_low_significance'].any()
    assert not result['is_suspicious_elasticity'].any()
    assert not result['is_over_dominant_contribution'].any()
    assert not result['is_unrealistic_adstock'].any()
    
    # Assert summary flag is False
    assert not result['has_any_issue'].any()

# --- Test 2: Edge Cases ---
def test_boundary_values(threshold_config):
    """
    Tests values exactly ON the cutoffs to ensure strict inequality is respected.
    Expected behavior: 
    - p_value = 0.1 is VALID (Rule is > 0.1)
    - Elasticity = 3.0 is VALID (Rule is > 3)
    """
    edge_df = pd.DataFrame({
        "Channel": ["Social", "Search"],
        "p_value": [0.1, 0.1000001],           # Boundary vs Just Over
        "Elasticity": [3.0, 3.01],             # Boundary vs Just Over
        "contribution_pct": [60.0, 60.1],      # Boundary vs Just Over
        "adstock_half_life": [1.0, 0.9]        # Boundary vs Just Under
    })
    
    result = check_mmm_parameters(edge_df)
    
    # Row 0: Exact boundaries (Should be Valid / False)
    row_ok = result.iloc[0]
    assert row_ok['is_low_significance'] == False, "0.1 p-value should be valid"
    assert row_ok['is_suspicious_elasticity'] == False, "3.0 elasticity should be valid"
    assert row_ok['has_any_issue'] == False
    
    # Row 1: Just over boundaries (Should be Invalid / True)
    row_fail = result.iloc[1]
    assert row_fail['is_low_significance'] == True
    assert row_fail['is_suspicious_elasticity'] == True
    assert row_fail['has_any_issue'] == True

# --- Test 3: Failure / Invalid Input ---
def test_missing_column_schema_failure(valid_data):
    """
    Defensive test: Ensures the utility raises a clear error (KeyError)
    if the input DataFrame lacks required columns.
    """
    # Create invalid input by dropping a required column
    broken_df = valid_data.drop(columns=["p_value"])
    
    # We expect the code to raise a KeyError when it tries to access 'p_value'
    with pytest.raises(KeyError) as excinfo:
        check_mmm_parameters(broken_df)
    
    # Optional: Check that the error message contains the missing column name
    assert "p_value" in str(excinfo.value)

# --- Test 4: Business Rule Verification---
def test_logic_flagging_correctness():
    """
    Verifies that specific "bad" values trigger the correct specific flags.
    """
    bad_df = pd.DataFrame({
        "Channel": ["BadChannel"],
        "p_value": [0.5],             # Bad: > 0.1
        "Elasticity": [-1.0],         # Bad: < 0
        "contribution_pct": [0.5],    # Bad: < 1
        "adstock_half_life": [200.0]  # Bad: > 150
    })
    
    result = check_mmm_parameters(bad_df)
    row = result.iloc[0]
    
    assert row['is_low_significance'] == True
    assert row['is_suspicious_elasticity'] == True
    assert row['is_over_dominant_contribution'] == True
    assert row['is_unrealistic_adstock'] == True
    assert row['has_any_issue'] == True


# --- Test 5: INTEGRATION TEST (Real File)---
def test_integration_real_csv_file():
    """
    Integration Test: Verifies the utility works on the actual 'MMM_dummy_outputs.csv'
    file located in the project root.
    """
    # 1. Locate the file (Assumes pytest is run from root)
    filename = "MMM_dummy_outputs.csv"
    
    # Skip if file doesn't exist (e.g., CI/CD environment)
    if not os.path.exists(filename):
        pytest.skip(f"Integration test skipped: {filename} not found.")

    # 2. Load the file (containing dirty data like 'high', 'sixty')
    try:
        real_df = pd.read_csv(filename)
    except Exception as e:
        pytest.fail(f"Failed to read CSV file: {e}")

    # 3. Run validation
    # This checks if our defensive logic handles the strings correctly
    result_df = check_mmm_parameters(real_df)

    # 4. Assertions
    # We expect the result to have the flag columns
    assert 'has_any_issue' in result_df.columns
    assert 'is_suspicious_elasticity' in result_df.columns

    # 5. Check expected known issues in the dummy file
    # We know 'Radio' has negative elasticity (-0.2)
    radio_row = result_df[result_df['Channel'] == 'Radio']
    if not radio_row.empty:
        # Elasticity -0.2 is < 0, so it should be flagged
        assert radio_row['is_suspicious_elasticity'].values[0] == True

    # We know 'DOOH' has 'high' elasticity, which becomes NaN -> Flagged
    dooh_row = result_df[result_df['Channel'] == 'DOOH']
    if not dooh_row.empty:
        assert dooh_row['is_suspicious_elasticity'].values[0] == True
    
    # Optional: Print found issues to console (visible with pytest -s)
    issues_count = result_df['has_any_issue'].sum()
    print(f"\n[Integration] Successfully processed {filename}. Found {issues_count} issues.")