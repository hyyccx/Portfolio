LLM Generates HLS for eFPGAs
An improved LLM-based High-Level Synthesis (HLS) optimization framework for eFPGA development, building upon the HLSPilot methodology.
Overview
This project presents an enhanced approach to automated hardware acceleration design using Large Language Models (LLMs) to generate optimized HLS code for embedded FPGAs (eFPGAs). Our method improves upon the original HLSPilot framework by introducing advanced code restructuring techniques and more comprehensive optimization strategies.
Based On
This work is an enhanced version based on the research paper:
HLSPilot: LLM-based High-Level Synthesis
Chenwei Xiong et al., 2024
Published at IEEE/ACM International Conference on Computer-Aided Design (ICCAD)
arXiv: 2408.06810
Key Improvements Over HLSPilot
Our framework extends HLSPilot with the following enhancements:
1. Advanced Code Restructuring

Multi-stage dataflow decomposition for complex algorithms
Intelligent function splitting for better parallelization
Enhanced loop transformation strategies

2. Comprehensive Optimization Knowledge Base

14+ HLS optimization strategies (vs. HLSPilot's basic set)
Includes: Loop Pipelining, Loop Unrolling, Array Partitioning, Dataflow Optimization, Interface Optimization, and more
Specialized strategies for memory optimization and resource allocation

3. Improved Design Space Exploration (DSE)

Automated parameter range generation for pragmas
Intelligent parameter tuning based on code analysis
Better handling of pragma parameter precision issues