
import streamlit as st
import json
import tempfile
import os
import uuid

from src.graph import (
    process_purchase_order,
    resume_purchase_order
)


st.set_page_config(
    page_title="Manufacturing PO Intelligence",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Manufacturing PO Intelligence")

st.caption(
    "AI-powered Purchase Order Extraction "
    "and Golden Master Data Validation"
)

st.divider()

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "result" not in st.session_state:
    st.session_state.result = None

if "interrupt_info" not in st.session_state:
    st.session_state.interrupt_info = None


# --------------------------------------------------
# PDF UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Purchase Order PDF",
    type=["pdf"]
)

if uploaded_file:

    st.success(
        "Uploaded: {}".format(uploaded_file.name)
    )

    if st.button(
        "Process Purchase Order",
        type="primary"
    ):

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:

                temp_file.write(
                    uploaded_file.getvalue()
                )

                temp_path = temp_file.name

            with st.spinner(
                "AI Agent is processing the purchase order..."
            ):

                # Create a fresh workflow thread for this PO
                st.session_state.thread_id = str(uuid.uuid4())

                result = process_purchase_order(
                    pdf_path=temp_path,
                    thread_id=st.session_state.thread_id
                )

                st.session_state.result = result

                interrupts = result.get("__interrupt__", [])

                if interrupts:
                    st.session_state.interrupt_info = (
                        interrupts[0].value
                    )
                else:
                    st.session_state.interrupt_info = None

        except Exception as error:
            st.error(
                "Processing failed: {}".format(error)
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)


# --------------------------------------------------
# DISPLAY PROCESSING RESULTS
# --------------------------------------------------

result = st.session_state.result

if result:

    status = result.get("status", "UNKNOWN")

    st.divider()
    st.subheader("Processing Results")

    col1, col2, col3 = st.columns(3)

    po_data = result.get("purchase_order", {})

    col1.metric(
        "PO Number",
        po_data.get("po_number", "N/A")
    )

    col2.metric(
        "Customer",
        po_data.get("customer", "N/A")
    )

    col3.metric(
        "Validation Status",
        status
    )

    st.subheader("Extracted Purchase Order")

    st.json(po_data)

    # --------------------------------------------------
    # VALIDATION ISSUES
    # --------------------------------------------------

    st.subheader("Golden Master Validation")

    issues = result.get("validation_issues", [])

    if not issues:
        st.success(
            "All manufacturing specifications "
            "matched approved master data."
        )
    else:
        st.warning("Validation discrepancies detected.")

        st.dataframe(
            issues,
            use_container_width=True
        )

    # --------------------------------------------------
    # HUMAN REVIEW
    # --------------------------------------------------

    if st.session_state.interrupt_info:

        review_info = st.session_state.interrupt_info

        st.divider()
        st.subheader("Human Review Required")

        st.warning(
            review_info.get(
                "message",
                "Manual approval required."
            )
        )

        st.write(
            "**Please review the validation discrepancies "
            "before making a decision.**"
        )

        reviewer_id = st.text_input(
            "Reviewer ID",
            value="procurement_reviewer_01"
        )

        reviewer_comment = st.text_area(
            "Review Comment",
            placeholder="Explain your decision..."
        )

        action = st.radio(
            "Select Decision",
            [
                "approve_exception",
                "request_clarification",
                "reject"
            ],
            format_func=lambda value: {
                "approve_exception": "Approve Exception",
                "request_clarification": "Request Clarification",
                "reject": "Reject Purchase Order"
            }[value]
        )

        if st.button("Submit Human Review", type="primary"):

            if not reviewer_id.strip():
                st.error("Reviewer ID is required.")

            elif not reviewer_comment.strip():
                st.error("Please provide a review comment.")

            else:
                try:
                    with st.spinner("Resuming workflow..."):

                        final_result = resume_purchase_order(
                            thread_id=st.session_state.thread_id,
                            action=action,
                            comment=reviewer_comment,
                            reviewer_id=reviewer_id
                        )

                        st.session_state.result = final_result
                        st.session_state.interrupt_info = None

                    st.rerun()

                except Exception as error:
                    st.error(
                        "Review submission failed: {}".format(error)
                    )

    # --------------------------------------------------
    # FINAL DECISION
    # --------------------------------------------------

    if not st.session_state.interrupt_info:

        status = result.get("status", "UNKNOWN")

        if status == "APPROVED":
            st.success("Purchase Order Approved!")

        elif status == "APPROVED_WITH_EXCEPTION":
            st.success("Purchase Order Approved with Exception!")

            st.write(
                "**Reviewer:**",
                result.get("reviewer_id", "N/A")
            )

            st.write(
                "**Review Decision:**",
                result.get("review_decision", "N/A")
            )

            st.write(
                "**Reviewer Comment:**",
                result.get("reviewer_comment", "N/A")
            )

        elif status == "REJECTED":
            st.error("Purchase Order Rejected.")

        elif status == "AWAITING_CLARIFICATION":
            st.warning("Purchase Order Awaiting Clarification.")

        final_output = result.get("final_output")

        if final_output:
            st.subheader("Final Manufacturing PO Output")

            st.json(final_output)

            output = json.dumps(
                final_output,
                indent=4
            )

            st.download_button(
                label="Download Manufacturing JSON",
                data=output,
                file_name="validated_purchase_order.json",
                mime="application/json"
            )
