# FilterHero - Project Description (From Code Analysis)

## What The System Actually Does

Based on deep code analysis, FilterHero is a **production-oriented document filtering pipeline** that solves a specific technical problem: extracting targeted information from large documents where LLMs cannot output all the relevant content due to token limitations.

### Core Functionality

The system performs **semantic-aware content filtering** through two distinct operational modes:

1. **Extractive Filtering** - The LLM reads the document and outputs the filtered content directly
2. **Subtractive Filtering** - The LLM identifies what to delete, and the system removes those sections

### The Real Innovation: Semantic Section Mapping (SSM)

The code reveals that subtractive filtering isn't just about line deletion - it implements a sophisticated **document understanding system**:

```python
# From myllmservice.py - The actual data structure used
class TocSection(BaseModel):
    name: str           # Human-readable section identifier
    category: str       # Semantic type: content, code, navigation, footer, header
    start_line: int     # Line boundaries
    end_line: int
    is_content: bool    # Does this match extraction criteria?
    is_navigation: bool # Is this UI/navigation element?
```

The system **semantically categorizes every part of a document** before deciding what to keep or remove.

### Actual Processing Pipeline

1. **Document Ingestion**: Accepts HTML, JSON, or plain text
2. **Line Numbering**: Adds line numbers for precise tracking
3. **LLM Analysis**: 
   - In extractive mode: Direct content generation
   - In subtractive mode: Semantic section mapping + deletion decisions
4. **Content Reconstruction**: Applies deletions or extractions
5. **Metrics Tracking**: Detailed cost, time, and reduction analytics

### Real-World Optimizations Found in Code

1. **Token Management**: 
   - Line truncation for LLM viewing (default 200 chars)
   - Preserves full content in output despite truncation

2. **Multi-Model Support**:
   - Supports 5 different GPT models with fallbacks
   - Model-specific prompt optimizations

3. **Concurrent Processing**:
   - Async support with up to 200 concurrent requests
   - Batch processing capabilities

4. **Chain Filtering**:
   - Multi-stage filtering with different strategies
   - Progressive refinement of content

## Current User Base and Use Cases

### Primary Use Cases (Inferred from Code)

1. **Technical Documentation Processing**:
   - API documentation extraction (explicit in benchmarks)
   - Code example preservation
   - Authentication/setup instructions

2. **E-commerce/Product Data**:
   - Product specifications extraction (voltage example in prompts)
   - Technical specifications from semiconductor datasheets
   - Filtering "main product" vs "related products"

3. **Web Content Extraction**:
   - HTML content reduction via `domreducer`
   - Navigation/footer removal
   - Content vs. UI element discrimination

### Evidence of Production Usage

1. **Sophisticated Error Handling**:
   - Graceful fallbacks for parsing failures
   - Structured error reporting
   - Success/failure tracking per operation

2. **Cost Optimization Focus**:
   - Detailed token usage tracking
   - Cost calculations per operation
   - Benchmarking infrastructure comparing costs

3. **Performance Metrics**:
   - Elapsed time tracking
   - Line retention ratios
   - Token reduction percentages

## Actual Problems Being Solved

### 1. The Token Asymmetry Problem
**Problem**: LLMs can read 50K+ tokens but only output 8K tokens
**Solution**: Instead of outputting content, output deletion instructions (150-500 tokens)

### 2. The Precision Problem
**Problem**: Traditional extraction loses formatting and structure
**Solution**: Line-level preservation maintains exact original formatting

### 3. The Cost Problem
**Problem**: Extractive filtering costs scale with output size
**Solution**: Subtractive filtering costs are nearly constant regardless of retained content

### 4. The Consistency Problem
**Problem**: LLMs produce variable outputs across runs
**Solution**: Structured output schemas (Pydantic) enforce consistent responses

### 5. The Context Preservation Problem
**Problem**: Extracted snippets lose surrounding context
**Solution**: Semantic section mapping preserves logical document units

### 6. The Transparency Problem
**Problem**: Black-box filtering doesn't explain decisions
**Solution**: Detailed deletion records with categories and reasoning

## System Boundaries and Limitations

### What It Does NOT Do

1. **Content Generation**: Never creates new content, only filters
2. **Summarization**: Preserves content as-is, no condensation
3. **Translation**: No language conversion capabilities
4. **Format Conversion**: Maintains original format (except JSON validation)

### Technical Constraints

1. **LLM Dependency**: Requires OpenAI API access
2. **Token Limits**: Still bound by model context windows
3. **Line-Based**: Operates on line boundaries, not sub-line precision
4. **Synchronous Bottleneck**: Some operations lack async implementations

## Real-World Performance Characteristics

From the benchmark implementation:

- **Document Sizes**: Tested on 500-1000 line documents
- **Retention Rates**: 30-85% content retention typical
- **Processing Time**: 25-100 seconds per document
- **Cost Range**: $0.005-$0.43 per document (model dependent)
- **Consistency**: 5 runs per test for statistical validity

## Integration Points

The system is designed as a **library**, not a service:

1. **Python Package**: Installable via pip
2. **Simple API**: Single class (`FilterHero`) with one main method (`run()`)
3. **Flexible Input**: Accepts strings or dictionaries
4. **Structured Output**: Returns `FilterOp` objects with comprehensive metadata

## Conclusion

FilterHero is a **specialized document processing tool** that solves a real problem in the LLM ecosystem. It's not a general-purpose text processor but a targeted solution for extracting specific information from large documents while preserving structure and minimizing costs. The code reveals a production-ready system with sophisticated optimizations, comprehensive error handling, and a clear focus on reliability and cost-effectiveness.