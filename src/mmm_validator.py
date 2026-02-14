from dataclasses import dataclass
import pandas as pd
import numpy as np

@dataclass(frozen=True)
class MMMColumnMap:
    """
    Maps internal logic names to the actual CSV column headers.
    Allows the utility to work even if input column names change.
    """
    channel: str = "Channel"
    p_value: str = "p_value"
    elasticity: str = "Elasticity"
    contribution: str = "contribution_pct"
    adstock: str = "adstock_half_life"

@dataclass(frozen=True)
class MMMThresholds:
    """
    Defines the acceptance criteria for MMM parameters based on Product Rules.
    """
    p_value_max: float = 0.1          # Rule 1
    elasticity_min: float = 0.0       # Rule 2
    elasticity_max: float = 3.0       # Rule 2
    contribution_min: float = 1.0     # Rule 3
    contribution_max: float = 60.0    # Rule 3
    adstock_min: float = 1.0          # Rule 4
    adstock_max: float = 150.0        # Rule 4

def check_mmm_parameters(
    df: pd.DataFrame, 
    cols: MMMColumnMap = MMMColumnMap(), 
    rules: MMMThresholds = MMMThresholds()
) -> pd.DataFrame:
    """
    Performs parameter quality checks on MMM outputs.
    
    Args:
        df: Input DataFrame containing MMM metrics.
        cols: Configuration mapping for column names.
        rules: Configuration for validation thresholds.
        
    Returns:
        DataFrame with original data plus boolean flag columns 
        and a 'has_any_issue' summary column.
    """
    # Create a copy to avoid mutating the original dataframe
    out_df = df.copy()

    # --- DEFENSIVE DATA CLEANING ---
    # We must coerce strings like "high" or "sixty" to NaN.
    numeric_targets = [cols.p_value, cols.elasticity, cols.contribution, cols.adstock]
    for col in numeric_targets:
        if col in out_df.columns:
            out_df[col] = pd.to_numeric(out_df[col], errors='coerce')

    # --- APPLY PRODUCT RULES ---

    # 1. Low significance flag
    # Rule: p_value > 0.1 (We also flag NaNs as low significance/invalid)
    out_df['is_low_significance'] = (out_df[cols.p_value] > rules.p_value_max) | out_df[cols.p_value].isna()

    # 2. Suspicious elasticity flag
    # Rule: elasticity < 0 OR > 3
    out_df['is_suspicious_elasticity'] = (
        (out_df[cols.elasticity] < rules.elasticity_min) | 
        (out_df[cols.elasticity] > rules.elasticity_max) |
        out_df[cols.elasticity].isna()
    )

    # 3. Over-dominant contribution flag
    # Rule: contribution_pct > 60 OR < 1
    out_df['is_over_dominant_contribution'] = (
        (out_df[cols.contribution] > rules.contribution_max) | 
        (out_df[cols.contribution] < rules.contribution_min) |
        out_df[cols.contribution].isna()
    )

    # 4. Unrealistic adstock flag
    # Rule: adstock_half_life < 1 OR > 150
    out_df['is_unrealistic_adstock'] = (
        (out_df[cols.adstock] < rules.adstock_min) | 
        (out_df[cols.adstock] > rules.adstock_max) |
        out_df[cols.adstock].isna()
    )

    # 5. Summary flag
    # Checks if any of the specific rule columns are True
    flag_columns = [
        'is_low_significance',
        'is_suspicious_elasticity',
        'is_over_dominant_contribution',
        'is_unrealistic_adstock'
    ]
    out_df['has_any_issue'] = out_df[flag_columns].any(axis=1)

    return out_df