# Evalys Execution Engine

Deterministic transaction execution engine with measurable privacy-preserving techniques for Solana launchpads.

## 🎯 Overview

The Execution Engine executes user intents on Solana launchpads following a well-defined pipeline with guaranteed invariants. It separates planning (Privacy Engine) from execution (this engine) and provides measurable privacy techniques.

**What it does**:
- Validates and executes intents with replay protection
- Applies order slicing with configurable slice counts and size bounds
- Adds timing jitter using uniform or Gaussian distributions within specified bounds
- Routes transactions via direct RPC, Jito bundles, or relay networks
- Monitors execution status and provides receipts

**What it doesn't do**:
- Plan execution strategy (handled by Privacy Engine)
- Build launchpad-specific instructions (handled by Launchpad Adapters)
- Manage burner wallets (handled by Burner Swarm)

## ✨ Features

### Implemented (v0.1)

- ✅ **Intent Validation**: Schema validation with Pydantic models
- ✅ **Replay Guard**: Nullifier-based duplicate execution prevention
- ✅ **Order Slicing**: Randomized order fragmentation with configurable bounds
- ✅ **Timing Jitter**: Uniform and Gaussian distribution jitter within bounds
- ✅ **Route Selection**: Direct RPC, Jito bundle, single-hop relay routing
- ✅ **Transaction Building**: Basic transaction construction with priority fees
- ✅ **Execution Monitoring**: Transaction status tracking
- ✅ **Retry Logic**: Exponential backoff with configurable max retries
- ✅ **Invariant Tests**: Replay guard, risk monotonicity, receipt gating, adapter correctness
- ✅ **REST API**: Full API for integration
- ✅ **Health Endpoints**: `/health` for monitoring

### Planned

- ⏳ **Multi-hop Relay Mesh**: n-hop relay routing with uniform random per hop
- ⏳ **Bonk.fun Adapter Integration**: Full Bonk.fun transaction building
- ⏳ **Arcium Receipt Gating**: Full Arcium receipt verification before execution
- ⏳ **Batch Auctions**: Coordinated batch execution across multiple intents
- ⏳ **Persistent Nullifier Store**: Redis/database backend for production
- ⏳ **Metrics Endpoint**: Prometheus-compatible metrics
- ⏳ **Advanced Retry Strategies**: Circuit breakers, adaptive retry

## 🚀 Installation

### From Source (Recommended: Shared Virtual Environment)

For the Evalys ecosystem, use a **shared virtual environment** at the root level:

```bash
# From evalys root directory (if not already set up)
venv\Scripts\Activate.ps1  # Windows PowerShell
$env:PYTHONPATH = "."

# Navigate to component directory
cd evalys-execution-engine

# Install dependencies
pip install -r requirements.txt
pip install -e .
```

**Note**: Using a shared venv at the root avoids duplication. All Evalys components share the same environment.

### Standalone Installation

If using this component independently:

```bash
git clone https://github.com/evalysfun/evalys-execution-engine
cd evalys-execution-engine
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install -e .
```

## 📖 Usage

### As Python Library

```python
import asyncio
from solders.keypair import Keypair
from solders.instruction import Instruction
from src.execution.execution_engine import ExecutionEngine

async def main():
    # Initialize engine
    engine = ExecutionEngine(
        rpc_url="https://api.devnet.solana.com",
        use_mev_protection=True
    )
    
    try:
        # Build instructions (from launchpad adapter)
        instructions = [...]  # Your instructions
        wallet = Keypair()  # Your wallet
        
        # Execute with privacy
        config = {
            "order_slicing": True,
            "timing_jitter_ms": 1500,
            "use_mev_protection": True,
            "priority_fee": 10_000
        }
        
        result = await engine.execute_with_privacy(
            instructions,
            [wallet],
            config
        )
        
        print(f"Success: {result['success']}")
        print(f"Signature: {result['signature']}")
        
    finally:
        await engine.close()

asyncio.run(main())
```

### Order Slicing

```python
from src.execution.order_slicer import OrderSlicer

slicer = OrderSlicer(min_slice_size=0.1, max_slice_size=1.0)
slices = slicer.slice_order(5.0, num_slices=7)
# Returns: [0.8, 0.6, 0.9, 0.7, 0.5, 0.85, 0.45] (randomized)
```

### Timing Randomization

```python
from src.execution.timing_randomizer import TimingRandomizer

randomizer = TimingRandomizer(max_jitter_ms=2000)
delay = randomizer.calculate_delay(1000)  # Returns delay in seconds
await asyncio.sleep(delay)
```

### As REST API

```bash
# Start the API server
python -m src.api.server

# Or use uvicorn directly
uvicorn src.api.server:app --host 0.0.0.0 --port 8004
```

#### API Endpoints

- `POST /api/v1/execution/execute` - Execute transaction with privacy
- `POST /api/v1/execution/slice-order` - Slice an order
- `POST /api/v1/execution/add-jitter` - Calculate timing jitter
- `GET /api/v1/execution/status/{signature}` - Get execution status
- `GET /health` - Health check

#### Example API Request

```bash
# Slice an order
curl -X POST "http://localhost:8004/api/v1/execution/slice-order" \
  -H "Content-Type: application/json" \
  -d '{
    "total_amount": 5.0,
    "num_slices": 7
  }'
```

## 🏗️ Architecture

The execution engine follows a deterministic pipeline (see [Execution Spec](docs/execution-spec.md)):

```
Execution Pipeline
├── Intent Validation      # Schema validation
├── Replay Guard          # Nullifier check
├── Privacy Config        # Fetch from Privacy Engine
├── Route Selection       # Direct/Jito/Relay/Multi-hop
├── Order Slicing         # Fragment orders (if enabled)
├── Timing Jitter         # Apply jitter schedule
├── Transaction Building  # Build via adapter
├── Simulation            # Validate before submit
├── Submission            # Submit via selected route
└── Receipt Generation    # Return execution receipt
```

**Module Structure**:
```
src/
├── intents/              # Intent envelopes, validation, nullifiers
├── routing/              # Route selection, jitter, batching
├── adapters/             # Launchpad adapter interface
├── receipts/             # Receipt models and verification
├── execution/            # Core execution logic
├── mev/                  # MEV protection (Jito, private routing)
├── api/                  # REST API
└── config/               # Configuration
```

## 🔧 Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
# Edit .env with your settings
```

**Key Settings**:
- `SOLANA_RPC_URL`: Solana RPC endpoint
- `USE_MEV_PROTECTION`: Enable MEV protection (Jito/relay)
- `DEFAULT_TIMING_JITTER_MS`: Default timing jitter in milliseconds
- `MIN_SLICE_SIZE` / `MAX_SLICE_SIZE`: Order slicing bounds
- `RELAY_POOL`: Comma-separated relay endpoints

See `.env.example` for all options.

**Configuration Schema**:
```python
{
    "order_slicing": bool,
    "timing_jitter_ms": int,  # Bounded: [0, timing_jitter_ms]
    "use_mev_protection": bool,
    "routing_strategy": "direct" | "jito" | "relay" | "multi_hop",
    "priority_fee": Optional[int]
}
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run invariant tests
pytest tests/test_invariants.py

# With coverage
pytest --cov=src --cov-report=html
```

### Invariant Tests

The engine includes tests that prove invariants always hold:

- **Replay Guard**: Same intent cannot execute twice
- **Risk Monotonicity**: Higher risk → better privacy settings
- **Receipt Gating**: Invalid Arcium receipt → no execution
- **Adapter Correctness**: Slices within bounds, totals correct
- **Timing Jitter Bounds**: Jitter always within specified range

See `tests/test_invariants.py` for details.

### Example: Ghost Buy

Run the end-to-end example:

```bash
python examples/ghost-buy.py
```

This demonstrates the full execution pipeline:
1. Intent creation and validation
2. Replay guard (nullifier check)
3. Privacy config selection
4. Route selection
5. Order slicing and timing jitter
6. Transaction building (simulated)
7. Receipt generation

## 📦 Project Structure

```
evalys-execution-engine/
├── src/
│   ├── intents/        # Intent handling
│   │   ├── envelope.py      # IntentEnvelopeV1 model
│   │   └── nullifier.py      # Replay guard
│   ├── routing/        # Transaction routing
│   │   ├── relay_selector.py # Route selection
│   │   ├── jitter.py         # Timing jitter
│   │   └── batcher.py        # Batch scheduling
│   ├── adapters/       # Launchpad adapters (interface)
│   ├── receipts/       # Receipt management
│   │   ├── models.py        # Receipt models
│   │   └── verify.py         # Arcium receipt verification
│   ├── execution/      # Core execution logic
│   │   ├── order_slicer.py
│   │   ├── timing_randomizer.py
│   │   ├── transaction_builder.py
│   │   ├── execution_monitor.py
│   │   └── execution_engine.py
│   ├── mev/            # MEV protection
│   │   ├── jito_client.py
│   │   └── private_routing.py
│   ├── api/            # REST API
│   ├── config/          # Configuration
│   └── utils/           # Utilities
├── docs/
│   ├── execution-spec.md  # Detailed execution specification
│   └── runbook.md         # Operations guide
├── examples/
│   └── ghost-buy.py       # End-to-end example
├── tests/
│   ├── test_invariants.py  # Invariant tests
│   └── ...
├── .env.example
├── requirements.txt
├── setup.py
└── README.md
```

## 📊 Measurable Behavior

Instead of vague claims, here's what the engine actually does:

**Order Slicing**:
- Fragments orders into `n` slices (configurable)
- Each slice size is randomized within `[min_slice_size, max_slice_size]` bounds
- Total of slices equals original amount (within rounding)

**Timing Jitter**:
- Applies delay using uniform or Gaussian distribution
- Delay is bounded by `[0, timing_jitter_ms / 1000]` seconds
- Jitter is applied per slice with cumulative delays

**MEV Protection**:
- **Direct**: Standard RPC submission (no protection)
- **Jito**: Bundle submission via Jito API (if available)
- **Relay**: Single-hop relay with uniform random selection from relay pool
- **Multi-hop**: n-hop relay mesh with uniform random per hop (planned)

**Replay Protection**:
- Nullifier computed as `SHA256(intent_id + user_id + token_mint + amount_sol + created_at)`
- Nullifier store checked before execution
- Same nullifier = same execution (rejected as replay)

See [Execution Spec](docs/execution-spec.md) for detailed specifications and invariants.

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines first.

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔗 Related Projects

- [evalys-privacy-engine](https://github.com/evalysfun/evalys-privacy-engine) - Privacy mode orchestration
- [evalys-burner-swarm](https://github.com/evalysfun/evalys-burner-swarm) - Burner wallet management
- [evalys-launchpad-adapters](https://github.com/evalysfun/evalys-launchpad-adapters) - Launchpad integrations
- [evalys-curve-intelligence](https://github.com/evalysfun/evalys-curve-intelligence) - Curve analysis

## 📚 Documentation

- **[Execution Spec](docs/execution-spec.md)**: Detailed specification of execution pipeline, inputs/outputs, and invariants
- **[Runbook](docs/runbook.md)**: Operations guide for deployment, monitoring, and troubleshooting
- **[Examples](examples/)**: End-to-end examples demonstrating usage

## 🔒 Security

- **Replay Protection**: Nullifier-based duplicate execution prevention
- **Input Validation**: All inputs validated before processing
- **Safe Logging**: Never logs sensitive data (see runbook)
- **Receipt Verification**: Arcium receipt verification (if using Arcium)

See [Execution Spec](docs/execution-spec.md) for security considerations.

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/evalysfun/evalys-execution-engine/issues)
- **Documentation**: See `docs/` directory
- **Related Projects**: See below

## 🔗 Related Projects

- [evalys-privacy-engine](https://github.com/evalysfun/evalys-privacy-engine) - Privacy mode orchestration
- [evalys-burner-swarm](https://github.com/evalysfun/evalys-burner-swarm) - Burner wallet management
- [evalys-launchpad-adapters](https://github.com/evalysfun/evalys-launchpad-adapters) - Launchpad integrations
- [evalys-curve-intelligence](https://github.com/evalysfun/evalys-curve-intelligence) - Curve analysis

---

**Evalys Execution Engine** - Deterministic transaction execution with measurable privacy techniques ⚡

