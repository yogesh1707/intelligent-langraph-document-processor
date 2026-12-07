
import sqlite3
from typing import TypedDict, Optional, Dict, Any, List

from langgraph.graph import StateGraph, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver

from src.pdf_reader import extract_pdf_text
from src.llm_extractor import extract_purchase_order
from src.master_data import load_master_parts
from src.validation import (
    validate_purchase_order,
    determine_status
)
from src.models import PurchaseOrder


# --------------------------------------------------
# 1. SHARED GRAPH STATE
# --------------------------------------------------

class POState(TypedDict, total=False):
    master_data_path: str
    pdf_path: str
    extracted_text: str

    purchase_order: Dict[str, Any]

    validation_issues: List[Dict[str, Any]]

    status: str

    final_output: Optional[Dict[str, Any]]

    review_decision: Optional[str]
    reviewer_comment: Optional[str]
    reviewer_id: Optional[str]


# --------------------------------------------------
# 2. PDF EXTRACTION NODE
# --------------------------------------------------

def pdf_extraction_node(state: POState):

    text = extract_pdf_text(state["pdf_path"])

    return {
        "extracted_text": text
    }


# --------------------------------------------------
# 3. LLM EXTRACTION NODE
# --------------------------------------------------

def llm_extraction_node(state: POState):

    po = extract_purchase_order(
        state["extracted_text"]
    )

    return {
        "purchase_order": po.model_dump()
    }


# --------------------------------------------------
# 4. MASTER DATA VALIDATION NODE
# --------------------------------------------------

def master_validation_node(state: POState):

    po = PurchaseOrder.model_validate(
        state["purchase_order"]
    )

    master_data_path = state.get(
        "master_data_path",
        "data/master_parts.csv"
    )

    master_parts = load_master_parts(
        master_data_path
    )

    issues = validate_purchase_order(
        po,
        master_parts
    )

    status = determine_status(issues)

    return {
        "validation_issues": issues,
        "status": status
    }


# --------------------------------------------------
# 5. CONDITIONAL ROUTING
# --------------------------------------------------

def route_after_validation(state: POState):

    if state["status"] == "APPROVED":
        return "approved"

    return "human_review"


# --------------------------------------------------
# 6. HUMAN-IN-THE-LOOP NODE
# --------------------------------------------------

def human_review_node(state: POState):

    # Pause workflow and wait for human input.
    # LangGraph persists the graph state using SQLite.

    human_decision = interrupt({

        "message": "Human approval required",

        "purchase_order": state["purchase_order"],

        "validation_issues": state["validation_issues"],

        "current_status": state["status"],

        "allowed_actions": [
            "approve_exception",
            "request_clarification",
            "reject"
        ]
    })

    action = human_decision.get("action")

    comment = human_decision.get("comment", "")

    reviewer = human_decision.get(
        "reviewer_id",
        "demo_reviewer"
    )

    if action == "approve_exception":

        if not comment.strip():
            raise ValueError(
                "A justification is required for exception approval."
            )

        return {
            "status": "APPROVED_WITH_EXCEPTION",
            "final_output": state["purchase_order"],
            "review_decision": action,
            "reviewer_comment": comment,
            "reviewer_id": reviewer
        }

    elif action == "request_clarification":

        if not comment.strip():
            raise ValueError(
                "A clarification request must include a comment."
            )

        return {
            "status": "AWAITING_CLARIFICATION",
            "final_output": None,
            "review_decision": action,
            "reviewer_comment": comment,
            "reviewer_id": reviewer
        }

    elif action == "reject":

        return {
            "status": "REJECTED",
            "final_output": None,
            "review_decision": action,
            "reviewer_comment": comment,
            "reviewer_id": reviewer
        }

    raise ValueError("Unsupported human decision.")


# --------------------------------------------------
# 7. AUTOMATIC APPROVAL NODE
# --------------------------------------------------

def automatic_approval_node(state: POState):

    return {
        "final_output": state["purchase_order"]
    }


# --------------------------------------------------
# 8. BUILD LANGGRAPH
# --------------------------------------------------

def build_po_graph():

    workflow = StateGraph(POState)

    workflow.add_node(
        "pdf_extraction",
        pdf_extraction_node
    )

    workflow.add_node(
        "llm_extraction",
        llm_extraction_node
    )

    workflow.add_node(
        "master_validation",
        master_validation_node
    )

    workflow.add_node(
        "automatic_approval",
        automatic_approval_node
    )

    workflow.add_node(
        "human_review",
        human_review_node
    )

    workflow.set_entry_point("pdf_extraction")

    workflow.add_edge(
        "pdf_extraction",
        "llm_extraction"
    )

    workflow.add_edge(
        "llm_extraction",
        "master_validation"
    )

    workflow.add_conditional_edges(
        "master_validation",
        route_after_validation,
        {
            "approved": "automatic_approval",
            "human_review": "human_review"
        }
    )

    workflow.add_edge(
        "automatic_approval",
        END
    )

    workflow.add_edge(
        "human_review",
        END
    )

    # Persistent SQLite checkpointing
    connection = sqlite3.connect(
        "po_checkpoints.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)

    checkpointer.setup()

    return workflow.compile(
        checkpointer=checkpointer
    )


po_graph = build_po_graph()


# --------------------------------------------------
# 9. WORKFLOW EXECUTION
# --------------------------------------------------

def process_purchase_order(
    pdf_path,
    thread_id,
    master_data_path="data/master_parts.csv"
):
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    return po_graph.invoke(
        {
            "pdf_path": pdf_path,
            "master_data_path": master_data_path
        },
        config=config
    )


# --------------------------------------------------
# 10. RESUME AFTER HUMAN DECISION
# --------------------------------------------------

def resume_purchase_order(
    thread_id,
    action,
    comment,
    reviewer_id="demo_reviewer"
):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    decision = {
        "action": action,
        "comment": comment,
        "reviewer_id": reviewer_id
    }

    return po_graph.invoke(
        Command(resume=decision),
        config=config
    )