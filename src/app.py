import streamlit as st
from fast_pass import run_fast_pass


st.set_page_config(
    page_title="ThreadWise Fast Pass",
    layout="wide"
)


# -----------------------------
# Simple page styling
# -----------------------------
st.markdown(
    """
    <style>
    .top-bar {
        background-color: #eeeeee;
        padding: 12px 30px;
        margin-bottom: 30px;
        text-align: center;
        font-weight: bold;
    }

    .title {
        font-size: 30px;
        font-weight: bold;
        margin-bottom: 25px;
    }

    .preview-box {
        width: 320px;
        height: 250px;
        border: 2px solid #999999;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 60px;
        color: #999999;
        margin-bottom: 10px;
    }

    .recommendation-card {
        border-radius: 12px;
        padding: 20px;
        background-color: #f3f8ef;
        border: 1px solid #b5d6a7;
        margin-top: 20px;
    }

    .warning-card {
        border-radius: 12px;
        padding: 20px;
        background-color: #fff4d6;
        border: 1px solid #e0b94c;
        margin-top: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)



# -----------------------------
# Page title
# -----------------------------
st.markdown(
    '<div class="title">Sustainability OP Shop Management System</div>',
    unsafe_allow_html=True
)


# -----------------------------
# Layout
# -----------------------------
left_col, right_col = st.columns([1, 1])


# -----------------------------
# Left column: Fast Pass form
# -----------------------------
with left_col:
    st.subheader("Fast Pass Intake")

    with st.form("fast_pass_form"):
        garment_id = st.text_input("Garment ID", value="G001")

        category = st.selectbox(
            "Category",
            [
                "t-shirt",
                "shirt",
                "jacket",
                "coat",
                "pants",
                "dress",
                "knitwear",
                "shoes",
                "accessory",
                "children"
            ]
        )

        condition = st.selectbox(
            "Condition",
            [
                "excellent",
                "good",
                "fair",
                "poor",
                "unsafe"
            ]
        )

        season = st.selectbox(
            "Season",
            [
                "current",
                "off-season",
                "all-season",
                "workwear",
                "formal"
            ]
        )

        clean_dry = st.selectbox(
            "Clean and Dry",
            [
                "yes",
                "no",
                "unsure"
            ]
        )

        safety_condition = st.selectbox(
            "Safety Condition",
            [
                "yes",
                "no",
                "unsure"
            ]
        )

        submitted = st.form_submit_button("Log Item")


# -----------------------------
# Run Fast Pass after button click
# -----------------------------
if submitted:
    garment = {
        "garment_id": garment_id,
        "category": category,
        "condition": condition,
        "season": season,
        "clean_dry": clean_dry,
        "safety_condition": safety_condition
    }

    result = run_fast_pass(garment)

    st.markdown("---")
    st.subheader("Fast Pass Result")

    if result["final"] == True:
        st.markdown(
            f"""
            <div class="recommendation-card">
                <h3>Recommendation Generated</h3>
                <p><b>Recommended Pathway:</b> {result["recommended_pathway"]}</p>
                <p><b>Confidence:</b> {result["confidence"]}</p>
                <p><b>Reason:</b> {result["reason"]}</p>
                <p><b>Next Physical Location:</b> {result["next_physical_location"]}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:
        st.markdown(
            f"""
            <div class="warning-card">
                <h3>More Assessment Required</h3>
                <p><b>Next Stage:</b> {result["next_stage"]}</p>
                <p><b>Confidence:</b> {result["confidence"]}</p>
                <p><b>Reason:</b> {result["reason"]}</p>
                <p><b>Next Physical Location:</b> {result["next_physical_location"]}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("**Requested fields for the next stage:**")
        for field in result["requested_fields"]:
            st.write("-", field)

    st.write("### Raw JSON Output")
    st.json(result)