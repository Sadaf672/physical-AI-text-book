# AI Models for Physical AI & Humanoid Robotics Course

This directory contains the AI models used in the robotics course platform. The models are organized by type and include both pre-trained models and model configuration files.

## Directory Structure

```
ai_models/
├── whisper/              # Speech recognition models
│   ├── config.json       # Model configuration
│   ├── model.bin         # Pre-trained model weights
│   └── tokenizer.json    # Tokenizer configuration
├── llm_planning/         # LLM-based planning models
│   ├── config.json
│   ├── model.bin
│   └── tokenizer.json
├── vla/                  # Vision-Language-Action models
│   ├── config.json
│   ├── model.bin
│   └── processor.json
└── model_manager.py      # Model loading and management utilities
```

## Model Specifications

### Whisper Models
- **Purpose**: Speech recognition for voice commands
- **Input**: Audio samples (16kHz, mono)
- **Output**: Text transcriptions
- **Supported languages**: English (base model)

### LLM Planning Models
- **Purpose**: Task planning and reasoning for robotics
- **Input**: Natural language commands, robot state
- **Output**: Action sequences
- **Architecture**: Transformer-based

### VLA (Vision-Language-Action) Models
- **Purpose**: Integrated vision-language-action for robotics
- **Input**: Images, text commands
- **Output**: Robot actions
- **Architecture**: Vision transformer + language model + action head

## Model Management

The `model_manager.py` file provides utilities for:
- Loading models from disk
- Managing model instances
- Handling model inference
- Managing GPU/CPU allocation
- Model versioning and updates

## Usage

Models are loaded dynamically by the backend services when needed. The system automatically manages GPU memory and can load/unload models based on usage patterns.