# **Product & Systems Reasoning**

## **1\. Risks and Failure Modes at Scale**

If this test were deployed across different brands and diverse datasets, the main risks would be **schema drift**, **contextual rigidity**, and **data volume**.

* **Schema Drift:** Brands often use old naming conventions, like media\_spend vs. spend\_usd. If the hard-coded column names are used, it will often fail. My implementation (MMMColumnMap) uses the configuration injection pattern to lessen this problem, but it would be better to strictly enforce a standard input schema upstream (for example, using Pandera or Pydantic).  
* **Threshold Rigidity:** A global p-value \>0.1 rule might be too strict for a brand with few data points (like when it first enters a new market) or too loose for a brand that has been around for a while. If you use the same static configuration for all brands, users might get "alert fatigue," which means they ignore flags that don't apply to their situation.  
* **Data Volume:** The current implementation uses vectorized Pandas operations, which work well for most MMM outputs. However, very large datasets (like row-level data that was accidentally passed instead of aggregated channel data) could cause memory spikes.

## **2\. What Users Should Expect**

Users need to know that this tool is not a statistical fix, but a quality gate for post-processing. We need to document the following:

* **Data Integrity:** The utility assumes that the input data has already been cleaned (there are no NaNs, Inf, or mixed types) and that it has been combined at the channel level. It doesn't clean up or fill in missing data.  
* **Business Context:** the flags (like "Suspicious Elasticity") are not absolute truths; they are heuristics. A flag means that a human needs to look at it, but it doesn't mean that the model is wrong. For instance, a high elasticity (\>3) could be real for a viral campaign.  
* **Scope:** The tool checks the outputs, not the method used to get them. Even if the MMM model passes these tests, that doesn't mean it's statistically sound or causal. It just means that its parameters are within the expected engineering limits.

## **3\. Monitoring After the Release**

I would use observability on three levels to make sure it works:

* **Operational Health:** Keeping an eye on how often things go wrong or right and how long it takes to do them. If there is a sudden rise in KeyError exceptions, it means that the data schemas in the upstream have changed.  
* **Data Quality (Drift):** Monitoring on how the flags are spread out over time. If the "Low Significance" flag goes from 5% to 50% of runs, it means that there is a problem with the modelling pipeline as a whole, not just with one model.  
* **Usage Metrics:** Keeping track of which configurations get changed the most. If users keep lowering the adstock\_max limit, the default product rule may need to be changed.