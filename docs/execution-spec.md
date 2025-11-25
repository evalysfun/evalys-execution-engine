# Execution Engine Specification

## Overview

The Evalys Execution Engine is responsible for executing user intents on Solana launchpads while preserving privacy through deterministic, measurable techniques.

## Core Principles

1. **Deterministic Flow**: Every execution follows a well-defined pipeline
2. **Clear Boundaries**: Separation between planning (Privacy Engine) and execution (this engine)
3. **Invariants**: Guaranteed properties that must always hold
4. **Measurable Behavior**: All privacy techniques are quantifiable, not mystical

## Inputs

### IntentEnvelopeV1

```python
{
    "intent_id": str,              # Unique identifier for this intent
    "user_id": str,                 # Anonymized user identifier
    "token_mint": str,              # Target token mint address
    "launchpad": str,               # "pumpfun" | "bonkfun"
    "action": str,                   # "buy" | "sell"
    "amount_sol": float,            # Total amount in SOL
    "max_slippage_bps": int,        # Maximum slippage in basis points
    "deadline": Optional[int],       # Unix timestamp deadline
    "created_at": int               # Unix timestamp
}
```

### PrivacyConfig

```python
{
    "privacy_mode": str,            # "normal" | "stealth" | "max_ghost" | "confidential"
    "order_slicing": bool,          # Whether to slice the order
    "num_slices": Optional[int],    # Number of slices (if slicing)
    "timing_jitter_ms": int,        # Maximum timing jitter in milliseconds
    "use_mev_protection": bool,      # Whether to use MEV protection
    "routing_strategy": str,         # "direct" | "jito" | "relay" | "multi_hop"
    "priority_fee": Optional[int]    # Priority fee in lamports
}
```

### ArciumReceipt (Optional)

If using confidential compute via Arcium:

```python
{
    "receipt_id": str,              # Arcium receipt identifier
    "computation_id": str,          # Arcium computation identifier
    "verified": bool,               # Whether receipt is verified
    "proof": Optional[str]          # Verification proof
}
```

## Execution Pipeline

The execution pipeline follows this exact order:

### Step 1: Validate Intent Schema

- Verify all required fields are present
- Validate data types and ranges
- Check `deadline` is in the future (if provided)
- Validate `amount_sol > 0`
- Validate `max_slippage_bps` is within acceptable range (0-10000)

**Output**: Validated `IntentEnvelopeV1` or raise `ValidationError`

### Step 2: Check Nullifier (Replay Guard)

- Compute nullifier: `hash(intent_id + user_id + token_mint + amount_sol + created_at)`
- Check nullifier store (in-memory or persistent) for existing entry
- If exists: reject with `ReplayError`
- If not exists: add to nullifier store

**Invariant**: An intent with the same nullifier can never be executed twice

**Output**: Nullifier commitment or raise `ReplayError`

### Step 3: Fetch Privacy Config

- If `PrivacyConfig` provided: use as-is
- If not provided: fetch from Privacy Engine API
- Validate privacy config matches intent constraints

**Output**: Validated `PrivacyConfig`

### Step 4: Select Route/Relays

Based on `routing_strategy`:

- **"direct"**: Direct RPC submission
- **"jito"**: Jito bundle submission
- **"relay"**: Single-hop relay (uniform random selection from relay pool)
- **"multi_hop"**: n-hop relay mesh (uniform random per hop)

**Output**: Selected route configuration

### Step 5: Apply Timing Jitter / Batching Rules

- If `order_slicing` is True:
  - Slice order into `num_slices` pieces using `OrderSlicer`
  - Each slice gets randomized size within `[min_slice_size, max_slice_size]`
- Calculate timing jitter:
  - Base delay: `timing_jitter_ms / 1000` seconds
  - Apply Gaussian or uniform distribution jitter
  - Store jitter schedule for each slice

**Output**: Execution schedule (list of slices with timing)

### Step 6: Build Transaction via Adapter

- Load appropriate launchpad adapter (`pumpfun_adapter` or `bonkfun_adapter`)
- For each slice:
  - Build instruction(s) using adapter
  - Include required accounts (PDAs, token accounts, etc.)
  - Set priority fee if provided
  - Set compute budget if needed
- Combine instructions into transaction
- Add recent blockhash
- Sign with provided signers

**Output**: Signed `Transaction` object

### Step 7: Simulate Transaction

- Send `simulateTransaction` RPC call
- Check simulation result:
  - If error: raise `SimulationError` with error details
  - If success: verify compute units, account changes, etc.
- Validate slippage constraints

**Output**: Simulation result (used for validation only)

### Step 8: Submit Transaction

Based on selected route:

- **Direct**: Send via RPC `sendTransaction`
- **Jito**: Submit via Jito bundle API
- **Relay**: Send to selected relay endpoint
- **Multi-hop**: Send to first hop in chain

**Output**: Transaction signature

### Step 9: Return Receipt + Nullifier Commit

- Create execution receipt:
  ```python
  {
      "intent_id": str,
      "signature": str,
      "nullifier": str,
      "route_used": str,
      "slices_executed": int,
      "timestamp": int,
      "status": "pending" | "confirmed" | "failed"
  }
  ```
- Commit nullifier to store (persist if using persistent storage)
- Return receipt

**Output**: Execution receipt

## Outputs

### Execution Result

```python
{
    "success": bool,
    "signature": str,               # Transaction signature
    "intent_id": str,               # Original intent ID
    "nullifier": str,               # Nullifier for replay guard
    "route_used": str,              # Route that was used
    "slices_executed": int,         # Number of slices executed
    "receipt": ExecutionReceipt,    # Full receipt
    "error": Optional[str]          # Error message if failed
}
```

### Execution Receipt

```python
{
    "intent_id": str,
    "signature": str,
    "nullifier": str,
    "route_used": str,
    "slices_executed": int,
    "timestamp": int,
    "status": str,
    "proof_references": Optional[Dict]  # References to Arcium proofs if applicable
}
```

## Invariants

The following invariants must always hold:

### 1. Replay Guard Invariant

**Statement**: An intent with the same nullifier can never be executed twice.

**Enforcement**:
- Nullifier is computed deterministically from intent fields
- Nullifier store is checked before execution
- Nullifier is committed after successful execution

**Test**: `test_replay_guard()` - Execute same intent twice, second should fail

### 2. Risk Monotonicity Invariant

**Statement**: Increasing risk level cannot reduce privacy settings used by executor.

**Enforcement**:
- Privacy config is validated against risk constraints
- Higher risk → more aggressive privacy (more slices, more jitter, better routing)

**Test**: `test_risk_monotonicity()` - Compare privacy configs for different risk levels

### 3. Receipt Gating Invariant

**Statement**: If Arcium receipt is required, invalid receipt → no submit, valid receipt → submit.

**Enforcement**:
- If `ArciumReceipt` provided, verify before execution
- Invalid receipt → raise `ReceiptVerificationError`
- Valid receipt → proceed with execution

**Test**: `test_receipt_gating()` - Test with valid/invalid receipts

### 4. Adapter Correctness Invariant

**Statement**: Transaction built by adapter matches expected parameters.

**Enforcement**:
- Adapter output is validated against expected instruction structure
- Account lists match expected accounts
- Instruction data matches expected format

**Test**: `test_adapter_correctness()` - Mock adapter and verify transaction structure

### 5. Timing Jitter Invariance

**Statement**: Timing jitter is always within specified bounds.

**Enforcement**:
- Jitter is calculated using specified distribution
- Jitter is bounded by `[0, timing_jitter_ms]`

**Test**: `test_timing_jitter_bounds()` - Verify jitter values are within bounds

## Error Handling

### ValidationError

Raised when intent schema validation fails.

**Recovery**: Return error to caller, do not execute.

### ReplayError

Raised when nullifier check detects replay attempt.

**Recovery**: Return error to caller, do not execute.

### SimulationError

Raised when transaction simulation fails.

**Recovery**: Return error to caller, do not execute. Include simulation error details.

### ReceiptVerificationError

Raised when Arcium receipt verification fails.

**Recovery**: Return error to caller, do not execute.

### ExecutionError

Raised when transaction submission fails.

**Recovery**: 
- If retries enabled: retry with exponential backoff
- If retries exhausted: return error to caller

## Retry Logic

- **Max Retries**: Configurable (default: 3)
- **Backoff Strategy**: Exponential backoff with jitter
- **Retry Conditions**: Network errors, timeout errors
- **No Retry**: Validation errors, replay errors, simulation errors

## Idempotency

- Each execution is identified by `intent_id`
- Nullifier ensures no duplicate execution
- Idempotency key: `intent_id` (can be used for external idempotency)

## Telemetry (Safe)

Log the following (no sensitive data):

- Intent ID (not user ID)
- Token mint (public)
- Action type
- Amount (can be logged)
- Route used
- Execution status
- Timing metrics
- Error types (not full error messages with sensitive data)

**Never Log**:
- User IDs (unless anonymized)
- Wallet addresses (unless burner addresses)
- Full transaction data
- Private keys or seeds

## Security Considerations

1. **Nullifier Store**: Should be persistent for production (Redis, database)
2. **Receipt Verification**: Must verify Arcium receipts before execution
3. **Route Selection**: Relay selection should be cryptographically random
4. **Timing Attacks**: Jitter should use cryptographically secure random
5. **Input Validation**: All inputs must be validated and sanitized

