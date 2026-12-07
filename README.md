# Manufacturing Purchase Order Intelligence Agent

An AI-powered LangGraph agent that processes manufacturing purchase orders, extracts structured information, validates it against approved master data, and routes exceptions for human review.

## High-Level Architecture

```mermaid
flowchart TD
    A([START]) --> B["PDF Extraction<br/>PyMuPDF"]
    B --> C["LLM Extraction<br/>GPT + Pydantic"]
    C --> D["Master Data Lookup<br/>Approved CSV / Database"]
    D --> E["Business Validation<br/>Dimensions, Material, Part Number"]
    E --> F{"Conditional Routing<br/>Evaluate Validation Result"}

    F -->|APPROVED| G["Generate JSON"]
    F -->|REVIEW| H["Human Review"]
    F -->|REJECTED| I["Return Errors"]

    H --> J{"Human Decision"}
    J -->|Approve Exception| G
    J -->|Request Clarification| K["Await Clarification"]
    J -->|Reject| I

    G --> L([END])
    K --> L
    I --> L
```
