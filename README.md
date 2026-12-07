# Manufacturing Purchase Order Intelligence Agent

An AI-powered manufacturing purchase order (PO) processing application
built with **Python, LangGraph, LangChain, OpenAI, Pydantic, SQLite, and
Streamlit**.

The application transforms an unstructured purchase order PDF into
structured manufacturing data, validates the extracted specifications
against approved master data, and routes exceptions to a human reviewer
before a final decision is recorded.

> **Project status:** Demonstration / proof of concept (POC). This
> project demonstrates structured extraction, deterministic validation,
> conditional routing, and human-in-the-loop (HITL) review.

## Table of Contents

-   [Overview](#overview)
-   [Key Capabilities](#key-capabilities)
-   [Architecture](#architecture)
-   [How the Agent Works](#how-the-agent-works)
-   [Human-in-the-Loop Workflow](#human-in-the-loop-workflow)
-   [Technology Stack](#technology-stack)
-   [Project Structure](#project-structure)
-   [Getting Started](#getting-started)
-   [Configuration](#configuration)
-   [Sample Scenario](#sample-scenario)
-   [Current Scope and Limitations](#current-scope-and-limitations)
-   [Potential Enhancements](#potential-enhancements)

## Overview

Manufacturing purchase orders often arrive as PDFs containing commercial
information and technical specifications. Manually reviewing each
document against approved part data can be time-consuming and
susceptible to errors.

This project demonstrates an AI agent that automates the initial
processing and validation stages:

1.  Reads a purchase order PDF.
2.  Extracts its contents into a structured manufacturing PO schema
    using an LLM.
3.  Validates part numbers, dimensions, material, and quantity against a
    trusted master-parts CSV.
4.  Determines whether the PO can be automatically approved or requires
    human review.
5.  Pauses the workflow for a human decision when an exception is
    detected.
6.  Resumes the workflow using the reviewer's decision and captures
    reviewer details in the workflow state.

The LLM is used for document understanding and structured extraction.
Deterministic Python validation rules and human approval govern
exception handling.

## Key Capabilities

  -----------------------------------------------------------------------
  Capability                          Description
  ----------------------------------- -----------------------------------
  PDF ingestion                       Accepts text-based purchase order
                                      PDFs through Streamlit.

  LLM-based extraction                Uses an OpenAI chat model with
                                      structured output and a Pydantic PO
                                      schema.

  Manufacturing data validation       Compares extracted line-item
                                      details with approved master-parts
                                      data.

  Conditional workflow routing        Uses LangGraph to route valid POs
                                      and exceptions through different
                                      paths.

  Human-in-the-loop review            Interrupts execution when review is
                                      required and waits for a human
                                      decision.

  Persistent workflow state           Uses SQLite checkpointing to
                                      preserve state while the workflow
                                      is paused.

  Review metadata                     Captures the review decision,
                                      reviewer ID, and comment in graph
                                      state.

  JSON output                         Makes the final PO output available
                                      for download from the Streamlit
                                      interface.
  -----------------------------------------------------------------------

## Architecture

### High-level architecture

The agent follows a straightforward processing pipeline, with conditional routing based on the validation outcome.

```mermaid
flowchart TD
    A([START]) --> B[PDF Extraction<br/>PyMuPDF]
    B --> C[LLM Extraction<br/>GPT + Pydantic]
    C --> D[Master Data Lookup<br/>Approved CSV / database]
    D --> E[Business Validation<br/>Dimensions, material, part number]
    E --> F{Conditional Routing<br/>Evaluate validation result}

    F -->|APPROVED| G[Generate JSON]
    F -->|REVIEW| H[Human Review]
    F -->|REJECTED| I[Return Errors]

    H --> J{Human Decision}
    J -->|Approve exception| G
    J -->|Request clarification| K[Awaiting Clarification]
    J -->|Reject| I
```

### Component responsibilities

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Streamlit UI (`app.py`)             PDF upload, processing, validation
                                      display, human review controls, and
                                      JSON download.

  PDF reader (`pdf_reader.py`)        Extracts text from PDF pages using
                                      PyMuPDF.

  LLM extractor (`llm_extractor.py`)  Uses an OpenAI model to convert
                                      document text into structured PO
                                      data.

  Pydantic models (`models.py`)       Defines the structured purchase
                                      order and line-item schema.

  Master data (`master_data.py`)      Loads approved manufacturing part
                                      specifications from CSV.

  Validation (`validation.py`)        Applies deterministic checks and
                                      determines validation status.

  LangGraph (`graph.py`)              Orchestrates nodes, conditional
                                      routing, interrupts, and workflow
                                      resumption.

  SQLite checkpointer                 Persists graph checkpoints using a
                                      thread ID so an interrupted
                                      workflow can resume.
  -----------------------------------------------------------------------

## How the Agent Works

The LangGraph workflow is organized as a sequence of focused nodes.

### 1. PDF extraction

The PDF reader extracts text from each page of the uploaded purchase
order using PyMuPDF. The extracted text is passed to the LLM extraction
node.

### 2. LLM-based structured extraction

The extraction component uses an OpenAI chat model through LangChain and
requests structured output conforming to the Pydantic `PurchaseOrder`
schema.

The schema captures:

-   PO number and customer
-   Part number and description
-   Width, thickness, and length
-   Material
-   Quantity and delivery date
-   Unit price and extended amount
-   Freight, total amount, and currency
-   Additional notes

The extraction prompt is designed to use information present in the
document rather than invent missing values.

### 3. Master-data validation

The extracted PO is checked against the approved master-parts CSV.

The current demonstration validates:

-   Whether the part number exists in the approved master data
-   Whether dimensions are within the configured tolerance
-   Whether the material matches
-   Whether required quantity information is present and valid

The validation rules are deterministic Python logic. The LLM does not
decide whether a part is approved.

### 4. Conditional routing

After validation, LangGraph evaluates the result and routes execution:

-   `APPROVED`: validation passes and the PO follows the automatic
    approval path.
-   `NEEDS_REVIEW`: a discrepancy or incomplete information requires
    human review.

An unknown part number is treated as a validation failure and results in
a rejected outcome through the human-review decision process.

### 5. Human review and workflow resumption

For a PO requiring review, the graph reaches a LangGraph `interrupt`.

The application presents the extracted PO and validation issues to the
reviewer. The reviewer supplies an ID, comment, and decision.

The graph resumes using the same thread ID and a LangGraph
`Command(resume=...)`.

Supported decisions:

-   `approve_exception`
-   `request_clarification`
-   `reject`

The resulting workflow state includes the decision and reviewer
metadata.

### 6. Final output

When the PO is approved automatically or approved with an exception, the
application displays the final structured PO and provides a JSON
download.

## Human-in-the-Loop Workflow

Human review is a central part of the design. The agent does not
silently accept a manufacturing discrepancy.

``` mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Graph as LangGraph
    participant Validator as Master Data Validator
    participant DB as SQLite Checkpointer
    participant Reviewer

    User->>UI: Upload purchase order PDF
    UI->>Graph: Start workflow with thread ID
    Graph->>Validator: Validate extracted PO
    Validator-->>Graph: NEEDS_REVIEW + issues
    Graph->>DB: Save checkpoint
    Graph-->>UI: Interrupt for human review
    UI-->>Reviewer: Display PO and discrepancies
    Reviewer->>UI: Submit decision, ID, and comment
    UI->>Graph: Resume using same thread ID
    Graph->>DB: Restore checkpoint
    Graph->>Graph: Apply reviewer decision
    Graph-->>UI: Return final workflow state
    UI-->>User: Display outcome and JSON when approved
```

### Demonstrated exception scenario

The sample PO contains the following dimensional requirement:

  Field           Extracted PO   Test master data
  ------------- -------------- ------------------
  Part number        PRT-10045          PRT-10045
  Width                1200 mm            1250 mm
  Thickness             2.5 mm             2.5 mm
  Length               2500 mm            2500 mm
  Tolerance                ---             0.5 mm

The width discrepancy exceeds the configured tolerance. The graph pauses
with `NEEDS_REVIEW`.

A reviewer can approve the exception with a justification, request
clarification, or reject the PO.

Demonstrated approval outcome:

``` text
Initial status: NEEDS_REVIEW
Decision: approve_exception
Reviewer: procurement_reviewer_01
Final status: APPROVED_WITH_EXCEPTION
```

## Technology Stack

  -----------------------------------------------------------------------
  Technology                          Purpose
  ----------------------------------- -----------------------------------
  Python 3.9                          Application development

  LangGraph                           Stateful orchestration, conditional
                                      routing, and interrupts

  LangChain                           LLM integration and structured
                                      output

  OpenAI API                          Document information extraction

  Pydantic                            Typed data models and structured
                                      validation

  PyMuPDF                             PDF text extraction

  SQLite                              LangGraph checkpoint persistence

  Streamlit                           Interactive web application

  CSV                                 Demonstration master-parts
                                      reference data
  -----------------------------------------------------------------------

## Project Structure

``` text
documentprocessingagent/
│
├── app.py                       # Streamlit application
├── .env                         # Local environment variables (not committed)
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
├── po_checkpoints.sqlite        # Local LangGraph checkpoint database
│
├── data/
│   ├── master_parts.csv         # Demonstration approved master data
│   └── master_parts_test.csv    # Test data for validation exceptions
│
└── src/
    ├── __init__.py
    ├── graph.py                 # LangGraph workflow and HITL logic
    ├── models.py                # Pydantic PO models
    ├── pdf_reader.py            # PDF text extraction
    ├── llm_extractor.py         # LLM structured extraction
    ├── master_data.py           # Master-parts CSV loading
    └── validation.py            # Deterministic business validation
```

The SQLite database is created locally when the workflow initializes. It
should not be committed to the repository.

## Getting Started

### Prerequisites

-   Python 3.9
-   An OpenAI API key
-   Git
-   A text-based purchase order PDF for testing

### 1. Clone the repository

``` bash
git clone https://github.com/<your-username>/documentprocessingagent.git
cd documentprocessingagent
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

Ensure `requirements.txt` includes the packages used by the application:

-   `langgraph`
-   `langchain-openai`
-   `langgraph-checkpoint-sqlite`
-   `pydantic`
-   `pymupdf`
-   `streamlit`
-   `python-dotenv`

### 4. Configure environment variables

Copy `.env.example` to `.env` and provide your own API key.

Example `.env`:

``` dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
```

Do not commit `.env` or expose API keys in source code.

### 5. Run the application

From the project root directory:

``` bash
streamlit run app.py
```

Open the local URL displayed by Streamlit, typically:

``` text
http://localhost:8501
```

Upload a PDF purchase order and select **Process Purchase Order**.

## Configuration

### Master-parts data

The demonstration master data is stored in:

``` text
data/master_parts.csv
```

The CSV contains approved part specifications:

-   `part_number`
-   `description`
-   `width_mm`
-   `thickness_mm`
-   `length_mm`
-   `material`
-   `tolerance_mm`

The test dataset, `data/master_parts_test.csv`, can deliberately
introduce a mismatch and demonstrate the human-review path.

Use the approved master dataset for normal processing. The test dataset
is intended only for demonstrations and testing.

### Workflow persistence

LangGraph uses SQLite checkpointing and a `thread_id` to associate a
workflow execution with its saved state.

For a human-review scenario, the application must resume the workflow
using the same thread ID that was used to start it.

## Sample Scenario

A useful end-to-end demonstration:

1.  Upload a manufacturing PO containing part `PRT-10045`.
2.  Process it against the test master data.
3.  Observe the dimensional mismatch and `NEEDS_REVIEW` status.
4.  Review the discrepancy in the Streamlit interface.
5.  Enter a reviewer ID and justification.
6.  Select **Approve Exception**.
7.  Observe `APPROVED_WITH_EXCEPTION`.
8.  Download the final PO JSON.

To demonstrate automatic approval, process a PO whose part
specifications match the approved master data.

## Current Scope and Limitations

This repository is a demonstration POC, not a production procurement
platform.

-   PDF extraction currently targets text-based PDFs; scanned documents
    require OCR.
-   Master data is loaded from a local CSV file rather than an
    enterprise ERP or MDM system.
-   The sample data is fictional and intended for demonstration.
-   Validation rules are limited to the fields implemented in the
    project.
-   Reviewer identity is supplied through the demo interface; enterprise
    authentication and role-based authorization are not implemented.
-   SQLite checkpointing supports workflow persistence for this local
    demonstration; production deployment requires an appropriately
    managed persistence strategy.
-   A formal, tamper-resistant audit service, duplicate-PO detection,
    production monitoring, and deployment hardening are outside the
    current POC scope.

## Potential Enhancements

-   OCR support for scanned purchase orders
-   ERP and enterprise master-data integration
-   Duplicate PO detection and idempotent processing
-   Field-level confidence scores and extraction evidence
-   Field-specific dimensional tolerances
-   Formal audit logging and reviewer authorization
-   Automated tests for approval, review, rejection, and failure paths
-   Production-grade persistence, secrets management, observability, and
    deployment
-   Support for multiple PO formats, suppliers, and manufacturing
    categories

## Design Principles

1.  **LLMs for unstructured information:** Use language models to
    interpret documents and extract structured information.
2.  **Deterministic business rules:** Keep critical manufacturing
    validation in explicit, testable Python logic.
3.  **Stateful orchestration:** Use LangGraph to manage workflow state
    and conditional execution.
4.  **Human oversight:** Pause for human judgment when business
    exceptions require approval.
5.  **Resumable execution:** Persist workflow checkpoints so interrupted
    processes can continue.
6.  **Separation of concerns:** Keep the UI, extraction, data models,
    master-data access, validation, and orchestration in separate
    modules.

## License

Add a license before publishing if you intend to grant others permission
to use, modify, or distribute this project.
#   i n t e l l i g e n t - d o c u m e n t - p r o c e s s i n g  
 #   i n t e l l i g e n t - l a n g r a p h - d o c u m e n t - p r o c e s s o r  
 