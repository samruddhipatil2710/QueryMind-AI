
import requests
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- CONFIGURATION ----------------

API_URL = "http://127.0.0.1:8000/api/v1/questions"

st.set_page_config(
    page_title="QueryMind AI",
    page_icon="🧠",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_clarification" not in st.session_state:
    st.session_state.pending_clarification = None


# ---------------- HELPER FUNCTIONS ----------------

def display_result(data):

    if not data.get("success", False):
        st.error(data.get("message", "Query execution failed."))
        return

    st.success(data.get("message", "Query completed."))

    # Execution metrics
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Rows Returned",
            data.get("row_count", 0)
        )

    with col2:
        st.metric(
            "Execution Time",
            f"{data.get('execution_time_ms', 0):.2f} ms"
        )

    # Generated SQL
    generated_sql = data.get("generated_sql")

    if generated_sql:
        with st.expander("View Generated SQL"):
            st.code(generated_sql, language="sql")

    # SQL explanation
    explanation = data.get("explanation")

    if explanation:
        st.write("**Explanation:**", explanation)

    # Query results
    rows = data.get("rows", [])

    if not rows:
        st.info("The query returned no records.")
        return

    df = pd.DataFrame(rows)

    st.subheader("Query Results")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # ---------------- DATA VISUALIZATION ----------------

    st.subheader("Data Visualization")

    # Preferred label columns
    preferred_labels = [
        "name",
        "customer_name",
        "product_name",
        "category",
        "city"
    ]

    label_column = next(
        (
            column for column in preferred_labels
            if column in df.columns
        ),
        None
    )

    # If no preferred label exists, use a non-numeric column
    if label_column is None:

        non_numeric_columns = df.select_dtypes(
            exclude="number"
        ).columns.tolist()

        if non_numeric_columns:
            label_column = non_numeric_columns[0]

    # Preferred metric columns
    preferred_metrics = [
        "total_spending",
        "total_revenue",
        "total_amount",
        "revenue",
        "quantity_sold",
        "total_orders",
        "order_count",
        "price",
        "amount"
    ]

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    metric_column = next(
        (
            column for column in preferred_metrics
            if column in numeric_columns
        ),
        None
    )

    # Fallback: exclude ID and rank columns
    if metric_column is None:

        usable_columns = [
            column for column in numeric_columns
            if not (
                column.endswith("_id")
                or column.endswith("_rank")
                or column == "rank"
            )
        ]

        if usable_columns:
            metric_column = usable_columns[0]

    # Generate chart only when suitable columns exist
    if (
        label_column is not None
        and metric_column is not None
        and len(df) > 1
    ):

        chart_df = df[
            [label_column, metric_column]
        ].copy()

        chart_df[metric_column] = pd.to_numeric(
            chart_df[metric_column],
            errors="coerce"
        )

        chart_df = chart_df.dropna(
            subset=[metric_column]
        )

        chart_df = chart_df.sort_values(
            by=metric_column,
            ascending=True
        )

        fig = px.bar(
            chart_df,
            x=metric_column,
            y=label_column,
            orientation="h",
            title=(
                f"{metric_column.replace('_', ' ').title()} "
                f"by {label_column.replace('_', ' ').title()}"
            ),
            text=metric_column
        )

        fig.update_traces(
            textposition="outside"
        )

        fig.update_layout(
            xaxis_title=metric_column.replace("_", " ").title(),
            yaxis_title="",
            height=450,
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info(
            "No suitable numeric metric and label columns "
            "were found for visualization."
        )


# ---------------- QUESTION SUBMISSION ----------------

def submit_question(question):

    try:
        response = requests.post(
            f"{API_URL}/execute",
            json={"question": question},
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        if data.get("needs_clarification"):

            st.session_state.pending_clarification = {
                "session_id": data["session_id"],
                "question": question,
                "options": data["clarification_options"]
            }

            st.session_state.messages.append({
                "role": "assistant",
                "content": data["clarification_question"]
            })

        else:

            st.session_state.messages.append({
                "role": "assistant",
                "content": data.get(
                    "message",
                    "Query completed."
                ),
                "result": data
            })

    except requests.RequestException as error:

        st.error(
            f"Backend connection failed: {error}"
        )


# ---------------- CLARIFICATION SUBMISSION ----------------

def submit_clarification(session_id, answer):

    try:
        response = requests.post(
            f"{API_URL}/clarify",
            json={
                "session_id": session_id,
                "answer": answer
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        message = data.get(
            "message",
            "Clarification processed."
        )

        terminal_session = (
            data.get("resolved", False)
            or "already been resolved" in message.lower()
            or "session not found" in message.lower()
        )

        if terminal_session:
            st.session_state.pending_clarification = None

        if data.get("resolved"):

            st.session_state.messages.append({
                "role": "assistant",
                "content": message,
                "result": data
            })

        else:

            st.session_state.messages.append({
                "role": "assistant",
                "content": message
            })

    except requests.RequestException as error:

        st.error(
            f"Clarification request failed: {error}"
        )


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🧠 QueryMind AI")

    st.caption(
        "AI-Powered Text-to-SQL Assistant"
    )

    st.divider()

    st.subheader("How it works")

    st.write("1. Ask a question in English.")
    st.write("2. AI understands your question.")
    st.write("3. Clarification if needed.")
    st.write("4. Gemini generates SQL.")
    st.write("5. Safe query execution.")
    st.write("6. Results and charts.")

    st.divider()

    if st.button(
        "Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.pending_clarification = None

        st.rerun()

    st.caption(
        "Powered by FastAPI, Gemini and PostgreSQL"
    )


# ---------------- MAIN INTERFACE ----------------

st.title("🧠 QueryMind AI")

st.write(
    "Ask questions about your e-commerce database "
    "using natural language."
)

st.divider()


# ---------------- DISPLAY CHAT HISTORY ----------------

for index, message in enumerate(
    st.session_state.messages
):

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if "result" in message:
            display_result(message["result"])


# ---------------- CLARIFICATION INTERFACE ----------------

pending = st.session_state.pending_clarification

if pending:

    st.subheader(
        "Please clarify your question"
    )

    st.write(pending["question"])

    selected_option = st.selectbox(
        "Choose what you mean:",
        pending["options"],
        key="clarification_option"
    )

    if st.button(
        "Submit Clarification",
        type="primary"
    ):

        submit_clarification(
            pending["session_id"],
            selected_option
        )

        st.rerun()


# ---------------- QUESTION INPUT ----------------

if not st.session_state.pending_clarification:

    question = st.chat_input(
        "Example: Show me the top 5 customers by total spending"
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        submit_question(question)

        st.rerun()
