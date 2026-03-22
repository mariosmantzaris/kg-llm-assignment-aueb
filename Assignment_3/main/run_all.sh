#!/bin/bash

# Run complete entity extraction and evaluation pipeline

python3 entity_extractor.py --dataset
python3 evaluate_extractor.py
python3 llm_judge.py
