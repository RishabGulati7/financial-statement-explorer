# Statements Insights Extractor

## Overview

Statements Insights Extractor is an interactive dashboard for analyzing annual financial statements from multiple companies. Users will be able to upload PDF statements, review extracted financial metrics, and explore company-specific insights.

## Planned capabilities

### Financial metric extraction

The system will extract key performance indicators, including:

- Revenue
- Net income
- Operating income
- Operating cash flow
- Total assets
- Total liabilities

### Company insights

Each company will have a dedicated deep-dive view highlighting bullish and bearish factors identified from its statements.

### Statement Q&A

Users will be able to ask questions about an uploaded statement through an integrated chat interface.

## To Do

### Experiments

#### Selecting the embedding model based on recall@5 MRR Latency
 - BGE-base
 - BGE-M3
 - E5-base

#### Changing the Chunker to Structural splitting
 - Item
 - Selection
 - Heading
 - Table
  And then feeding it to a semantic chunker


#### Setup Benchmarking for chunker algos
 Will take into account the following criteria:
 - Document size
 - Number of chunks created
 - Max length of each chunk
 - Highest chunk similarity score
 - Time taken
 
