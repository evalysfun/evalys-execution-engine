# Execution Engine Runbook

## Overview

This runbook provides operational procedures for running, deploying, and troubleshooting the Evalys Execution Engine.

## Local Development

### Prerequisites

- Python 3.9+
- Virtual environment (shared at evalys root)
- Solana RPC access
- (Optional) Jito API access for MEV protection

### Setup

1. **Activate shared virtual environment**:
   ```bash
   # From evalys root
   venv\Scripts\Activate.ps1  # Windows PowerShell
   # or
   source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies**:
   ```bash
   cd evalys-execution-engine
   pip install -r requirements.txt
   pip install -e .
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

### Running Locally

**As API Server**:
```bash
# Start the server
python -m src.api.server

# Or with uvicorn
uvicorn src.api.server:app --host 0.0.0.0 --port 8004 --reload
```

**As Python Library**:
```python
from src.execution.execution_engine import ExecutionEngine

engine = ExecutionEngine(
    rpc_url="https://api.devnet.solana.com",
    use_mev_protection=True
)
```

**Run Examples**:
```bash
# Ghost buy example
python examples/ghost-buy.py

# Basic example
python example.py
```

## Deployment

### Standalone Deployment

1. **Build Docker image** (if Dockerfile exists):
   ```bash
   docker build -t evalys-execution-engine:latest .
   ```

2. **Run container**:
   ```bash
   docker run -d \
     --name evalys-execution-engine \
     -p 8004:8004 \
     --env-file .env \
     evalys-execution-engine:latest
   ```

### Integration with Evalys Stack

The execution engine integrates with:

- **Privacy Engine** (port 8003): Fetches privacy configuration
- **Arcium Bridge Service** (port 8010): Optional Arcium receipt verification
- **Launchpad Adapters**: For building transactions

**Deploy together**:
```bash
# From evalys root
docker-compose up -d
```

## Health Checks

### Health Endpoint

```bash
curl http://localhost:8004/health
```

**Response**:
```json
{
  "status": "healthy"
}
```

### Metrics Endpoint (if implemented)

```bash
curl http://localhost:8004/metrics
```

## Monitoring

### Logging

Logs are output to stdout/stderr. Configure log level via `LOG_LEVEL` environment variable:

- `DEBUG`: Detailed debugging information
- `INFO`: General information (default)
- `WARNING`: Warning messages
- `ERROR`: Error messages

### Safe Logging Rules

**Always Log**:
- Intent ID (not user ID)
- Token mint (public)
- Action type
- Amount (can be logged)
- Route used
- Execution status
- Timing metrics
- Error types (not full error messages)

**Never Log**:
- User IDs (unless anonymized)
- Wallet addresses (unless burner addresses)
- Full transaction data
- Private keys or seeds
- Sensitive configuration

### Key Metrics to Monitor

- Execution success rate
- Average execution time
- Replay detection rate
- Route selection distribution
- Error rates by type

## Troubleshooting

### Common Issues

**Issue: "Replay detected" errors**

- **Cause**: Same intent being executed twice
- **Solution**: Check nullifier store. If using in-memory store, restart clears it. For production, use persistent store (Redis, database).

**Issue: Transaction simulation fails**

- **Cause**: Invalid instructions, insufficient funds, or RPC issues
- **Solution**: 
  - Check instruction validity
  - Verify wallet has sufficient funds
  - Check RPC endpoint is accessible

**Issue: Jito bundle submission fails**

- **Cause**: Jito API unavailable or invalid bundle
- **Solution**: 
  - Check Jito URL is correct
  - Verify Jito API is accessible
  - Engine will fallback to direct RPC

**Issue: Relay selection fails**

- **Cause**: No relays in pool or relay endpoints unreachable
- **Solution**: 
  - Check `RELAY_POOL` environment variable
  - Verify relay endpoints are accessible
  - Engine will fallback to direct RPC

### Debugging

**Enable debug logging**:
```bash
export LOG_LEVEL=DEBUG
python -m src.api.server
```

**Test nullifier store**:
```python
from src.intents.nullifier import NullifierStore

store = NullifierStore()
# Test operations
```

**Test route selection**:
```python
from src.routing.relay_selector import select_route

route = select_route("relay", relay_pool=["relay1", "relay2"])
print(route)
```

## Configuration

### Environment Variables

See `.env.example` for all configuration options.

**Key Settings**:
- `SOLANA_RPC_URL`: Solana RPC endpoint
- `USE_MEV_PROTECTION`: Enable MEV protection (Jito/relay)
- `DEFAULT_TIMING_JITTER_MS`: Default timing jitter
- `MIN_SLICE_SIZE` / `MAX_SLICE_SIZE`: Order slicing bounds

### Configuration Schema

The execution engine uses the following configuration structure:

```python
{
    "order_slicing": bool,
    "timing_jitter_ms": int,
    "use_mev_protection": bool,
    "routing_strategy": "direct" | "jito" | "relay" | "multi_hop",
    "priority_fee": Optional[int]
}
```

## Testing

### Run Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_invariants.py

# With coverage
pytest --cov=src --cov-report=html
```

### Test Invariants

```bash
# Test replay guard
pytest tests/test_invariants.py::TestReplayGuard

# Test risk monotonicity
pytest tests/test_invariants.py::TestRiskMonotonicity

# Test receipt gating
pytest tests/test_invariants.py::TestReceiptGating
```

## Backup and Recovery

### Nullifier Store

If using persistent nullifier store (Redis, database):

- **Backup**: Export nullifier set periodically
- **Recovery**: Restore nullifier set from backup
- **Note**: Losing nullifier store allows replays (security risk)

### Execution Receipts

Execution receipts should be stored for audit:

- Store in database or file system
- Include: intent_id, signature, nullifier, timestamp
- Retention: Keep for audit period (e.g., 90 days)

## Security

### Best Practices

1. **Never log sensitive data** (see Safe Logging Rules)
2. **Use persistent nullifier store** in production
3. **Verify Arcium receipts** before execution (if using Arcium)
4. **Validate all inputs** before processing
5. **Use secure RPC endpoints** (HTTPS)
6. **Rotate API keys** regularly (if using API keys)

### Threat Model

See execution spec (`docs/execution-spec.md`) for security considerations.

## Support

- **Issues**: [GitHub Issues](https://github.com/evalysfun/evalys-execution-engine/issues)
- **Documentation**: See `README.md` and `docs/execution-spec.md`
- **Related Projects**: See `README.md` for related Evalys components

