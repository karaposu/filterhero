# FilterHero - Design Philosophy (Extracted from Code)

## Core Design Principles

### 1. Preservation Over Transformation

The code consistently shows a philosophy of **preserving original content** rather than transforming it:

```python
# From prompts.py - repeated pattern across all prompts
"Do NOT add or remove or normalize information. Your job is parsing."
"NEVER impute new fields if related corpus dont have them."
```

This isn't just a preference - it's a fundamental principle. The system acts as a **faithful filter**, not an interpreter.

### 2. Structured Reliability Through Schema Enforcement

Heavy use of Pydantic models throughout reveals a core belief:

```python
# From myllmservice.py - 8 different Pydantic schemas defined
class TocSection(BaseModel):
    name: str = Field(description="Name/title of the section")
    category: str = Field(description="Type of content...")
    # Extensive validation and documentation
```

**Philosophy**: Unstructured LLM outputs are unreliable. Force structure through schemas.

### 3. Cost-Consciousness as a First-Class Concern

Cost tracking is deeply embedded, not an afterthought:

```python
# From schemas.py FilterOp - cost metrics are core fields
usage: Optional[Dict[str, Any]]  # Always tracked
filtered_data_token_size: Optional[Any]  # Token counting built-in

# From benchmark.py - cost is a primary metric
"total_cost", "input_cost", "output_cost"  # Tracked separately
```

**Philosophy**: Every operation has a cost. Make it visible.

### 4. Defensive Programming with Graceful Degradation

The code shows extensive defensive patterns:

```python
# From filterhero.py - pattern repeated throughout
try:
    filtered_data_token_size = len(encoding.encode(content))
except Exception:
    filtered_data_token_size = None  # Don't fail, degrade gracefully
```

**Philosophy**: External dependencies (LLMs) are unreliable. Always have fallbacks.

### 5. Measurement and Observability

Everything is measured and tracked:

```python
# From FilterOp schema - comprehensive metrics
elapsed_time: float
original_line_count: Optional[int]
retained_line_count: Optional[int]
lines_removed: Optional[int]
deletions_applied: Optional[List[Dict]]  # Detailed tracking
```

**Philosophy**: You can't optimize what you don't measure.

## Architectural Patterns

### 1. Strategy Pattern Implementation

Multiple filtering strategies with consistent interface:

```python
# From myllmservice.py
if filter_strategy == "relaxed":
    user_prompt = prompts.PROPMT_filter_via_llm_RELAXED
elif filter_strategy == "contextual":
    user_prompt = prompts.PROPMT_filter_via_llm_contextual
# ... continues for all strategies
```

**Pattern**: Behavior variation through strategy selection, not configuration flags.

### 2. Builder Pattern for Complex Objects

The `WhatToRetain` class acts as a specification builder:

```python
# From schemas.py
def compile(self) -> str:
    parts: List[str] = [f"INTERESTED Target INFORMATION: {self.name}"]
    if self.desc:
        parts.append(...)
    # Builds prompt progressively
```

**Pattern**: Complex objects built through incremental specification.

### 3. Result Object Pattern

Every operation returns a result object, never raw values:

```python
# Consistent pattern across codebase
def operation() -> FilterOp:  # Always returns result object
    return FilterOp.from_result(...)  # Factory method
```

**Pattern**: Rich return types that carry metadata, errors, and results.

### 4. Separation of Concerns

Clear architectural layers:

```
FilterHero (Orchestration) 
    ↓
FilterEngine (Execution)
    ↓
MyLLMService (LLM Interface)
    ↓
External LLM Service
```

**Pattern**: Each layer has a single responsibility.

## Coding Patterns Consistently Used

### 1. Optional Parameters with Defaults

```python
def run(self,
    filter_strategy: str = "relaxed",  # Always has sensible default
    filter_mode: str = "extractive",
    max_line_length_for_indexing: Optional[int] = 200
):
```

**Pattern**: Make the simple case simple, allow complexity when needed.

### 2. Type Hints Everywhere

```python
def _build_deletion_ranges(
    self, 
    lines_to_keep: set, 
    total_lines: int, 
    ssm_output: Optional[TocOutput] = None
) -> List[Dict]:
```

**Pattern**: Types are documentation. Use them liberally.

### 3. Private Methods for Internal Logic

```python
def run(self, ...):  # Public interface
    return self._run_subtractive(...)  # Delegates to private

def _run_subtractive(self, ...):  # Implementation detail
def _prepare_numbered_content(self, ...):  # Internal helper
```

**Pattern**: Public API is minimal, complexity is hidden.

### 4. Dataclasses for Data Objects

```python
@dataclass
class FilterOp:
    success: bool
    content: Any
    # Clean data structure
```

**Pattern**: Data objects are simple containers, behavior lives elsewhere.

## Implicit Design Decisions

### 1. Line-Based Processing

The entire system operates on line boundaries:

```python
# Universal pattern
lines = text.split('\n')
for i, line in enumerate(lines, 1):  # 1-indexed consistently
```

**Decision**: Lines are the atomic unit. This simplifies everything.

### 2. Synchronous First, Async as Optimization

```python
def run(self, ...):  # Sync is primary
async def run_async(self, ...):  # Async is secondary
    # Often just wraps sync version
```

**Decision**: Correctness over performance. Add speed later.

### 3. JSON as Universal Exchange Format

```python
# From multiple files
result.content = json.loads(...)
json.dumps(data, indent=2)  # Always pretty-printed
```

**Decision**: JSON is the lingua franca for structured data.

### 4. Stateless Operations

No class maintains conversation state:

```python
class FilterHero:
    def __init__(self, llm=None):
        self.llm = llm  # Only configuration, no state
    
    def run(self, text, ...):  # Each call is independent
```

**Decision**: Statelessness simplifies reasoning and testing.

## Philosophy of Prompting

### 1. Explicit Instructions Over Implicit Understanding

```python
# From prompts.py
"Your job is to parse the text into pure markdown format"
"Do NOT add or remove or normalize information"
"IF there is no information... you must put it's value as None"
```

**Philosophy**: Never assume the LLM understands intent. Be explicit.

### 2. Structured Output Through Natural Language

```python
# From TOC prompt
"Output a JSON list of sections from line 1 to line {max_line}"
"Each section must include: name, category, start_line, end_line..."
```

**Philosophy**: Describe the structure in natural language, enforce it through schemas.

### 3. Examples Over Explanations

```python
# From prompts
"Record: 'Jumper Cable'\nlvl1: interconnectors"
"Record: 'STM32'\nlvl1: microcontrollers"
```

**Philosophy**: Show, don't tell.

## Performance Philosophy

### 1. Measure First, Optimize Second

The benchmark.py file shows extensive measurement infrastructure before any optimizations.

### 2. Batch When Possible

```python
# From async implementations
tasks = []
for doc in documents:
    tasks.append(filter_hero.run_async(...))
results = await asyncio.gather(*tasks)
```

**Philosophy**: Concurrency through batching, not threading.

### 3. Cache Nothing (Explicitly)

No caching layer found in the codebase.

**Philosophy**: Freshness over speed. LLM outputs change, don't cache them.

## Error Handling Philosophy

### 1. Errors Are Data

```python
@dataclass
class FilterOp:
    error: Optional[str] = None  # Errors are first-class
    success: bool  # Explicit success flag
```

### 2. Fail Fast, Report Clearly

```python
if not filter_op.success:
    break  # Stop on first failure in chains
```

### 3. Never Swallow Exceptions Silently

```python
except Exception as e:
    logging.error(f"Failed to parse: {e}")  # Always log
    result.success = False
    result.error_message = f"Failed: {e}"  # Always report
```

## Conclusion

The codebase reveals a philosophy of **pragmatic engineering** with clear priorities:

1. **Reliability** over features
2. **Transparency** over magic
3. **Structure** over flexibility
4. **Measurement** over assumption
5. **Simplicity** over cleverness

This is production code written by someone who has dealt with real-world LLM systems and their failure modes. Every design decision shows awareness of the challenges of working with non-deterministic external services while maintaining predictable system behavior.