#!/bin/bash

if [ ! -s "r.parquet" ]; then
  echo "Downloading r.parquet..."
  gdown "https://drive.google.com/uc?id=1EV2rzzgTr0qasj36A07DfzoyNAIkHEyW" -O r.parquet
else
  echo "r.parquet already exists"
fi