# Evalys Execution Engine

Transaction execution engine with privacy-preserving techniques for memecoin launchpads.

## 🎯 Overview

The Execution Engine provides:
- 🔪 **Order Slicing**: Fragment large orders into smaller pieces
- ⏱️ **Timing Randomization**: Add unpredictable delays
- 🛡️ **MEV Protection**: Jito bundling and private routing
- 📊 **Execution Monitoring**: Track transaction status
- 🔄 **Retry Logic**: Automatic retry on failure

## ✨ Features

- 🔪 **Order Slicing**: Break large orders into randomized fragments
- ⏱️ **Timing Jitter**: Gaussian and uniform distribution jitter
- 🛡️ **MEV Protection**: Jito bundle support and private routing
- 📊 **Transaction Building**: Build optimized transactions
- 👀 **Execution Monitoring**: Real-time status tracking
- 🔄 **Automatic Retries**: Retry failed transactions
- 🌐 **REST API**: Full API for integration
- 📦 **Standalone**: Can be used independently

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

```
Execution Engine
├── Order Slicer        # Fragment orders
├── Timing Randomizer   # Add jitter
├── Transaction Builder # Build transactions
├── Execution Monitor   # Monitor status
├── MEV Protection      # Jito & private routing
└── Main Engine         # Coordinates all
```

## 🔧 Configuration

Set environment variables:

```bash
export SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
export JITO_URL=https://mainnet.block-engine.jito.wtf/api/v1/bundles
export USE_MEV_PROTECTION=true
export DEFAULT_TIMING_JITTER_MS=1000
export MIN_SLICE_SIZE=0.01
export MAX_SLICE_SIZE=1.0
export API_HOST=0.0.0.0
export API_PORT=8004
```

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=src --cov-report=html
```

## 📦 Project Structure

```
evalys-execution-engine/
├── src/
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
│   ├── config/         # Configuration
│   └── utils/          # Utilities
├── tests/              # Tests
├── requirements.txt
├── setup.py
└── README.md
```

## 📝 Implementation Status

- ✅ Order slicing with randomization
- ✅ Timing randomization (Gaussian & uniform)
- ✅ Transaction building
- ✅ Execution monitoring
- ⚠️ Jito bundle submission (framework ready, needs implementation)
- ⚠️ Private routing (basic structure, needs enhancement)

**Note**: The execution engine provides the framework. Jito bundle submission and advanced private routing need full implementation based on Jito API specifications.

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

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/evalysfun/evalys-execution-engine/issues)
- **Discord**: [Coming Soon]

---

**Evalys Execution Engine** - Privacy-preserving transaction execution ⚡

