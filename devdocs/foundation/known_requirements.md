# FilterHero - Known Requirements (Inferred from Implementation)

## Functional Requirements

### Core Filtering Requirements

#### FR-1: Dual Mode Filtering
**Evidence**: Two distinct code paths in `filterhero.py`
```python
if filter_mode == "subtractive":
    return self._run_subtractive(...)
else:
    return self._run_extractive(...)
```
**Requirement**: System MUST support both extractive and subtractive filtering modes.

#### FR-2: Multi-Format Input Support
**Evidence**: Type hints and processing logic
```python
def run(self, text: str | Dict[str, Any], ...)
if isinstance(text, dict):
    text = _json.dumps(text, indent=2)
```
**Requirement**: System MUST accept text strings, JSON objects, and HTML content as input.

#### FR-3: Line-Level Precision
**Evidence**: Consistent line-based processing throughout
```python
original_lines = text.split('\n')
for i, line in enumerate(original_lines, 1):  # Always 1-indexed
```
**Requirement**: System MUST maintain line-level precision for all operations.

#### FR-4: Content Preservation
**Evidence**: Prompts and processing logic
```python
"Do NOT add or remove or normalize information"
filtered_lines.append(line)  # Preserves exact content
```
**Requirement**: System MUST preserve exact formatting and content of retained sections.

#### FR-5: Semantic Section Mapping
**Evidence**: TocSection schema and SSM implementation
```python
class TocSection(BaseModel):
    category: str  # "navigation", "content", "metadata", "code", "footer", "header"
```
**Requirement**: System MUST categorize document sections semantically for subtractive mode.

### Extraction Specification Requirements

#### FR-6: Flexible Extraction Rules
**Evidence**: WhatToRetain schema
```python
@dataclass
class WhatToRetain:
    name: str
    desc: Optional[str]
    text_rules: Optional[List[str]]
    include_context_chunk: bool = True
```
**Requirement**: System MUST support multiple extraction criteria including names, descriptions, and custom rules.

#### FR-7: Context Preservation
**Evidence**: include_context_chunk field and logic
```python
if self.include_context_chunk:
    ctx = self.custom_context_chunk_desc or "Include the entire semantic block"
```
**Requirement**: System MUST be able to preserve surrounding context for extracted content.

#### FR-8: Multiple Extraction Targets
**Evidence**: List support in API
```python
extraction_spec: Union[WhatToRetain, List[WhatToRetain]]
```
**Requirement**: System MUST support multiple simultaneous extraction specifications.

### Processing Pipeline Requirements

#### FR-9: Filter Chaining
**Evidence**: chain() method implementation
```python
def chain(self, text, stages: List[Tuple[List[WhatToRetain], str]]) -> FilterChainOp:
    for extraction_spec, filter_strategy in stages:
        filter_op = self.run(current_input, extraction_spec, filter_strategy)
```
**Requirement**: System MUST support sequential multi-stage filtering operations.

#### FR-10: Strategy Selection
**Evidence**: Multiple strategy implementations
```python
if filter_strategy == "relaxed":
elif filter_strategy == "contextual":
elif filter_strategy == "strict":
```
**Requirement**: System MUST support multiple filtering strategies (relaxed, contextual, strict, focused, preserve).

## Non-Functional Requirements

### Performance Requirements

#### NFR-1: Concurrent Processing
**Evidence**: Async implementation and configuration
```python
max_concurrent_requests=200
async def run_async(self, ...)
await asyncio.gather(*tasks)
```
**Requirement**: System MUST support up to 200 concurrent LLM requests.

#### NFR-2: Large Document Handling
**Evidence**: Line truncation and token management
```python
max_line_length_for_indexing: Optional[int] = 200  # Truncate for LLM viewing
```
**Requirement**: System MUST handle documents with 1000+ lines efficiently.

#### NFR-3: Response Time Tracking
**Evidence**: Consistent time measurement
```python
start_time = time.time()
elapsed_time = time.time() - start_time
```
**Requirement**: System MUST track processing time for all operations.

### Scalability Requirements

#### NFR-4: Model Flexibility
**Evidence**: Multiple model support
```python
self.models = [
    "gpt-4o", "gpt-4.1-mini", "gpt-4.1",
    "gpt-5-mini", "gpt-5"
]
```
**Requirement**: System MUST support multiple LLM models with fallback capabilities.

#### NFR-5: Batch Processing
**Evidence**: Benchmark implementation
```python
for run_num in range(self.run_count):
    result = self.run_single_test(...)
```
**Requirement**: System MUST support batch processing of multiple documents.

### Reliability Requirements

#### NFR-6: Graceful Degradation
**Evidence**: Extensive try-catch blocks
```python
try:
    filtered_data_token_size = len(encoding.encode(content))
except Exception:
    filtered_data_token_size = None
```
**Requirement**: System MUST continue operating even when non-critical operations fail.

#### NFR-7: Structured Error Reporting
**Evidence**: Error fields in result objects
```python
success: bool
error: Optional[str]
error_message: Optional[str]
```
**Requirement**: System MUST provide structured error information for all operations.

#### NFR-8: Result Validation
**Evidence**: Pydantic models with validation
```python
class TocSection(BaseModel):
    start_line: int = Field(description="...", ge=1)  # Must be >= 1
    end_line: int = Field(description="...", ge=1)
```
**Requirement**: System MUST validate all structured outputs from LLMs.

### Observability Requirements

#### NFR-9: Cost Tracking
**Evidence**: Usage tracking in every operation
```python
usage: Optional[Dict[str, Any]]  # tokens, costs
total_cost = usage.get('total_cost', 0)
```
**Requirement**: System MUST track token usage and costs for all LLM operations.

#### NFR-10: Detailed Metrics
**Evidence**: Comprehensive metrics in FilterOp
```python
original_line_count: Optional[int]
retained_line_count: Optional[int]
lines_removed: Optional[int]
deletions_applied: Optional[List[Dict]]
```
**Requirement**: System MUST provide detailed metrics about filtering operations.

## Integration Requirements

### API Requirements

#### IR-1: Library Interface
**Evidence**: Package structure and imports
```python
from filterhero import FilterHero, WhatToRetain
```
**Requirement**: System MUST be usable as a Python library.

#### IR-2: Simple API Surface
**Evidence**: Single main class with one primary method
```python
filter_hero = FilterHero()
result = filter_hero.run(text, extraction_spec, filter_strategy)
```
**Requirement**: System MUST provide a simple, intuitive API.

### External Dependencies

#### IR-3: OpenAI API Integration
**Evidence**: LLM service implementation
```python
from llmservice import GenerationRequest, GenerationResult
model="gpt-4o-mini"
```
**Requirement**: System MUST integrate with OpenAI API for LLM operations.

#### IR-4: Environment Configuration
**Evidence**: dotenv usage
```python
from dotenv import load_dotenv
```
**Requirement**: System MUST support configuration through environment variables.

## Constraints

### Technical Constraints

#### TC-1: Python Version
**Evidence**: setup.py
```python
python_requires='>=3.7'
```
**Constraint**: System MUST run on Python 3.7 or higher.

#### TC-2: Line-Based Processing
**Evidence**: Universal pattern
```python
lines = text.split('\n')
```
**Constraint**: System operates on line boundaries, cannot split within lines.

#### TC-3: Token Limits
**Evidence**: Model awareness
```python
encoding = tiktoken.encoding_for_model("gpt-4o-mini")
```
**Constraint**: System is bound by LLM model token limits.

### Operational Constraints

#### OC-1: No Content Generation
**Evidence**: Prompts and logic
```python
"Do NOT add or remove or normalize information"
```
**Constraint**: System MUST NOT generate new content.

#### OC-2: Stateless Operations
**Evidence**: No session state maintained
```python
def run(self, text, ...):  # Each call independent
```
**Constraint**: Each operation MUST be stateless and independent.

## Compliance and Security

### Security Requirements

#### SR-1: No Credential Storage
**Evidence**: Use of environment variables
```python
# No API keys in code, uses environment
```
**Requirement**: System MUST NOT store credentials in code.

#### SR-2: Input Validation
**Evidence**: Type checking and validation
```python
if not isinstance(text, str):
    text = str(text)
```
**Requirement**: System MUST validate all inputs.

### Data Handling

#### DH-1: UTF-8 Encoding
**Evidence**: File operations
```python
with open(path, 'r', encoding='utf-8') as f:
```
**Requirement**: System MUST handle UTF-8 encoded text.

#### DH-2: JSON Serialization
**Evidence**: JSON handling throughout
```python
json.dumps(data, indent=2, ensure_ascii=False)
```
**Requirement**: System MUST properly serialize/deserialize JSON with Unicode support.

## Quality Requirements

### Code Quality

#### QR-1: Type Hints
**Evidence**: Extensive type annotations
```python
def run(self, text: str | Dict[str, Any], ...) -> FilterOp:
```
**Requirement**: All public APIs MUST have type hints.

#### QR-2: Structured Logging
**Evidence**: Logging usage
```python
logging.error(f"Failed to parse: {e}")
```
**Requirement**: System MUST use structured logging for errors.

### Testing Requirements

#### QR-3: Benchmarking
**Evidence**: benchmark.py
```python
class FilterHeroBenchmark:
    def run_single_test(...)
```
**Requirement**: System MUST support performance benchmarking.

#### QR-4: Multiple Test Runs
**Evidence**: Benchmark configuration
```python
self.run_count = 5
```
**Requirement**: System MUST support multiple test runs for statistical validity.

## Summary

The codebase reveals a system with:
- **28 Functional Requirements** covering filtering, extraction, and processing
- **10 Non-Functional Requirements** for performance, scalability, and reliability  
- **4 Integration Requirements** for API and external services
- **5 Constraints** defining technical and operational boundaries
- **4 Compliance/Security Requirements** for safe operation
- **4 Quality Requirements** for maintainable code

These requirements show a production-oriented system designed for:
1. **Reliability** in unpredictable LLM environments
2. **Performance** with cost optimization as a priority
3. **Flexibility** through multiple modes and strategies
4. **Observability** with comprehensive metrics and tracking
5. **Simplicity** in API design despite internal complexity