# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Setup Shared Virtual Environment (Recommended)

Since Evalys uses multiple components, use a **shared virtual environment** at the root level:

```bash
# From evalys root directory (if not already set up)
venv\Scripts\Activate.ps1  # Windows PowerShell
$env:PYTHONPATH = "."

# Navigate to execution engine directory
cd evalys-execution-engine

# Install dependencies
pip install -r requirements.txt
```

**Note**: The shared venv approach avoids duplication. All Evalys components share the same environment.

### 2. Run Example

```bash
# Make sure you're in evalys-execution-engine directory
# and venv is activated with PYTHONPATH set
python example.py
```

This will demonstrate order slicing and timing randomization.

### 3. Use as Python Library

```python
import asyncio
from src.execution.execution_engine import ExecutionEngine
from src.execution.order_slicer import OrderSlicer

async def main():
    engine = ExecutionEngine(rpc_url="https://api.devnet.solana.com")
    
    try:
        # Slice an order
        slicer = engine.order_slicer
        slices = slicer.slice_order(5.0, num_slices=7)
        print(f"Slices: {slices}")
    finally:
        await engine.close()

asyncio.run(main())
```

### 4. Run as API Server

```bash
# Start the API server
python -m src.api.server

# Or use uvicorn directly
uvicorn src.api.server:app --host 0.0.0.0 --port 8004 --reload
```

Then visit:
- API Docs: http://localhost:8004/docs
- Health Check: http://localhost:8004/health

### 5. Test API

```bash
# Slice an order
curl -X POST "http://localhost:8004/api/v1/execution/slice-order" \
  -H "Content-Type: application/json" \
  -d '{
    "total_amount": 5.0,
    "num_slices": 7
  }'

# Calculate jitter
curl -X POST "http://localhost:8004/api/v1/execution/add-jitter?jitter_range_ms=1000"
```

### 6. Run Tests

```bash
# Install test dependencies (if not already installed)
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest

# With coverage
pytest --cov=src --cov-report=html
```

## 📚 Next Steps

- Read the [README.md](README.md) for detailed documentation
- Check out the [example.py](example.py) for more usage examples
- Explore the API at http://localhost:8004/docs when server is running

## 🐛 Troubleshooting

### Import Errors
Make sure:
1. Virtual environment is activated
2. PYTHONPATH is set (see step 1)
3. You're in the evalys-execution-engine directory

### Execution Errors
Actual transaction execution requires:
- Real Solana instructions (from launchpad adapters)
- Funded wallets
- Proper network connection

### Module Not Found
Make sure:
1. Virtual environment is activated
2. PYTHONPATH is set (see step 1)
3. You're in the evalys-execution-engine directory

```bash
# Verify PYTHONPATH is set
echo $env:PYTHONPATH  # Windows PowerShell
# or
echo $PYTHONPATH      # Linux/Mac

# Run from component directory
python -m src.api.server
```

## 📝 Implementation Notes

The execution engine provides:
- ✅ Order slicing (fully functional)
- ✅ Timing randomization (fully functional)
- ✅ Transaction building (framework ready)
- ⚠️ Jito bundle submission (needs Jito API implementation)
- ⚠️ Private routing (basic structure, needs enhancement)

