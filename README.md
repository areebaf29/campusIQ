# CampusIQ

A local-first university knowledge assistant prototype built around retrieval-augmented generation (RAG), Ollama, and evidence-grounded answers.

## Assignment scope

- Windows 11 is the working prototype target.
- Linux and Android are future portability targets; no mobile app is in scope for this assignment.
- macOS and iOS are deferred.
- Local inference uses the existing `qwen2.5:1.5b` Ollama model.

## Current status

The custom Ollama model configuration is defined in `Modelfile`. The application, retrieval pipeline, citation validation, abstention logic, and evaluation suite are under active development. Do not interpret planned capabilities as completed capabilities.

## Hardware constraints

Designed for an 8 GB RAM Windows machine with CPU-compatible execution. AMD GPU acceleration is not assumed.

## Safety and data handling

Do not commit private university documents, credentials, `.env` files, virtual environments, model weights, or generated indexes. Use only documents you are authorized to process.

## Development

The implementation will be added incrementally with tests and measured evaluation results. See the assignment execution plan and evaluation methodology as they are added.
