# **Marketing Science Product Engineer Assessment**

## **Overview**

This repository contains a production-ready Python utility for validating Marketing Mix Modeling (MMM) outputs. It provides a defensive, reusable module to flag parameters that violate product-defined quality rules.

## **Project Structure**

.  
├── src/  
│   ├── \_\_init\_\_.py             
│   └── mmm\_validator.py      \# Core logic (Defensive & Configurable)  
├── tests/  
│   ├── \_\_init\_\_.py             
│   └── test\_mmm\_validator.py \# Unit Tests \+ Integration Test for CSV  
├── docs/  
│   └── reasoning.md          \# Product & Systems Reasoning  
├── MMM\_dummy\_outputs.csv     \# Input file (Make sure this exists\!)  
└── README.md

## **Setup**

1. **Install Dependencies:**  
   pip install pandas pytest

2. **Ensure Data is Present:**  
   Make sure MMM\_dummy\_outputs.csv is in the root folder (same level as this README).

## **Usage & Testing**

We use pytest for all verification. The test suite includes an **Integration Test** that specifically loads and checks the MMM\_dummy\_outputs.csv file.

### **Run All Tests**

Execute this command from the root folder:

python \-m pytest

### **Run and See Output**

To see the print summary of the CSV integration test (e.g., "Found 7 issues"), add the \-s flag:

python \-m pytest \-s

## **Logic Details**

The validation logic in src/mmm\_validator.py is:

* **Defensive:** Automatically handles dirty data (e.g., "high", "sixty") found in the CSV by coercing errors to NaN and flagging them.  
* **Configurable:** Uses dataclasses to define thresholds, preventing accidental runtime modification.

## **Product & Systems Reasoning**

See docs/reasoning.md for the written assessment regarding risks, assumptions, and monitoring.