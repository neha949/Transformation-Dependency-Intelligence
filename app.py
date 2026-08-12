import copy
import json
import os
from pathlib import Path

import networkx as nx
import streamlit as st
from dotenv import load_dotenv


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

APP_TITLE = "Transformation Dependency Intelligence"
DATA_PATH = Path("data/initiatives.json")

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🔗",
    layout="wide"
)


# ============================================================
# DATA
# ============================================================

def load_original_portfolio():
    """Load the original portfolio from JSON."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


# ============================================================
# GRAPH
# ============================================================

def build_graph(items):
    """
    Create a directed dependency graph.

    If Initiative B depends on Initiative A:

        A -> B
    """

    graph = nx.DiGraph()

    for item in items:
        graph.add_node(
            item["id"],
            label=item["name"]
        )

    for item in items:

        for dependency in item.get("depends_on", []):

            if dependency in graph:

                graph.add_edge(
                    dependency,
                    item["id"]
                )

    return graph


# ============================================================
# RESOURCE ANALYSIS
# ============================================================

def find_resource_collisions(items):
    """Find resources shared by multiple initiatives."""

    resource_map = {}

    for item in items:

        for resource in item.get("resources", []):

            resource_map.setdefault(
                resource,
                []
            ).append(
                item["name"]
            )

    return {
        resource: initiatives
        for resource, initiatives in resource_map.items()
        if len(initiatives) > 1
    }


# ============================================================
# OFFLINE TRANSFORMATION INTELLIGENCE
# ============================================================

def analyze_portfolio(items):

    graph = build_graph(items)

    by_id = {
        item["id"]: item
        for item in items
    }

    collisions = find_resource_collisions(items)

    result = []

    # --------------------------------------------------------
    # 1. Dependencies
    # --------------------------------------------------------

    result.append("## 1. Dependencies")

    for item in items:

        dependencies = item.get(
            "depends_on",
            []
        )

        if dependencies:

            dependency_names = []

            for dependency in dependencies:

                if dependency in by_id:

                    dependency_names.append(
                        by_id[dependency]["name"]
                    )

            result.append(
                f"- **{item['name']}** depends on "
                f"**{', '.join(dependency_names)}**."
            )

        else:

            result.append(
                f"- **{item['name']}** has no recorded prerequisite."
            )

    # --------------------------------------------------------
    # 2. Conflicts
    # --------------------------------------------------------

    result.append("\n## 2. Conflicts")

    if collisions:

        for resource, initiatives in collisions.items():

            result.append(
                f"- **{resource}** is shared by "
                f"**{', '.join(initiatives)}**. "
                f"This may create scheduling and capacity pressure."
            )

    else:

        result.append(
            "- No direct resource collisions were detected."
        )

    # --------------------------------------------------------
    # 3. Sequencing
    # --------------------------------------------------------

    result.append(
        "\n## 3. Recommended Sequencing"
    )

    try:

        sequence = list(
            nx.topological_sort(graph)
        )

        for number, node_id in enumerate(
            sequence,
            start=1
        ):

            result.append(
                f"{number}. {by_id[node_id]['name']}"
            )

    except nx.NetworkXUnfeasible:

        result.append(
            "- A dependency cycle was detected. "
            "Resolve the cycle before implementation."
        )

    # --------------------------------------------------------
    # 4. Risks
    # --------------------------------------------------------

    result.append("\n## 4. Risks")

    risk_found = False

    for item in items:

        downstream = len(
            nx.descendants(
                graph,
                item["id"]
            )
        )

        if downstream >= 2:

            risk_found = True

            result.append(
                f"- **{item['name']}** is a high-impact "
                f"dependency with {downstream} downstream "
                f"initiative(s). A delay may propagate."
            )

    if not risk_found:

        result.append(
            "- No major dependency propagation risks detected."
        )

    if collisions:

        result.append(
            "- Shared specialist resources should be "
            "capacity-planned before parallel delivery."
        )

    # --------------------------------------------------------
    # 5. Resource Collisions
    # --------------------------------------------------------

    result.append(
        "\n## 5. Resource Collisions"
    )

    if collisions:

        for resource, initiatives in collisions.items():

            result.append(
                f"- **{resource}** → "
                f"{', '.join(initiatives)}"
            )

    else:

        result.append(
            "- None detected."
        )

    # --------------------------------------------------------
    # 6. Bottlenecks
    # --------------------------------------------------------

    result.append(
        "\n## 6. Bottlenecks"
    )

    candidates = []

    for node_id in graph.nodes():

        direct_dependents = graph.out_degree(
            node_id
        )

        total_downstream = len(
            nx.descendants(
                graph,
                node_id
            )
        )

        if direct_dependents > 0:

            candidates.append(
                (
                    node_id,
                    direct_dependents,
                    total_downstream
                )
            )

    candidates.sort(
        key=lambda value: (
            value[1],
            value[2]
        ),
        reverse=True
    )

    if candidates:

        for node_id, direct_dependents, total_downstream in candidates:

            result.append(
                f"- **{by_id[node_id]['name']}** is a "
                f"potential bottleneck because "
                f"{direct_dependents} initiative(s) directly "
                f"depend on it and {total_downstream} "
                f"initiative(s) are downstream."
            )

    else:

        result.append(
            "- No major bottleneck candidates detected."
        )

    return "\n".join(result)


# ============================================================
# OPTIONAL OPENAI LLM
# ============================================================

def try_llm_analysis(items):
    """
    Optional LLM analysis.

    The application does not depend on the API.
    If credits are unavailable, local analysis is used.
    """

    api_key = os.getenv(
        "OPENAI_API_KEY"
    )

    model = os.getenv(
        "OPENAI_MODEL",
        "gpt-5.6-luna"
    )

    if not api_key:
        return None

    if api_key == "your_api_key_here":
        return None

    try:

        from openai import OpenAI

        client = OpenAI(
            api_key=api_key
        )

        portfolio = json.dumps(
            items,
            indent=2,
            ensure_ascii=False
        )

        prompt = f"""
You are a transformation program intelligence assistant.

Analyze this fictional transformation portfolio:

{portfolio}

Provide a concise business analysis with exactly these sections:

1. Dependencies
2. Conflicts
3. Recommended Sequencing
4. Risks
5. Resource Collisions
6. Bottlenecks

Explain why important dependencies exist.

Identify resource pressure.

Identify initiatives that could become bottlenecks.

If a new initiative has been added, clearly explain
how it changes the existing transformation landscape.

Use only the information provided.
Do not invent dates, budgets, employees, or business facts.

Use simple professional language.
"""

        response = client.responses.create(
            model=model,
            input=prompt
        )

        output = response.output_text

        if output and output.strip():
            return output

        return None

    except Exception:
        # API errors are intentionally hidden from the
        # normal interview demonstration.
        return None


# ============================================================
# DEPENDENCY TABLE
# ============================================================

def show_dependency_network(items):

    st.subheader(
        "🔗 Dependency Network"
    )

    graph = build_graph(items)

    names = {
        item["id"]: item["name"]
        for item in items
    }

    if graph.number_of_edges() == 0:

        st.info(
            "No dependency relationships recorded."
        )

        return

    rows = []

    for source, target in graph.edges():

        rows.append(
            {
                "From": names[source],
                "Relationship": "depends on →",
                "To": names[target]
            }
        )

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# SESSION STATE
# ============================================================

if "initiatives" not in st.session_state:

    st.session_state.initiatives = copy.deepcopy(
        load_original_portfolio()
    )

if "latest_analysis" not in st.session_state:

    st.session_state.latest_analysis = None


# ============================================================
# CURRENT DATA
# ============================================================

items = st.session_state.initiatives


# ============================================================
# SUCCESS MESSAGE AFTER ADDING INITIATIVE
# ============================================================

if "add_success_message" in st.session_state:

    st.success(
        st.session_state.add_success_message
    )

    del st.session_state.add_success_message


# ============================================================
# HEADER
# ============================================================

st.title(
    "🔗 Transformation Dependency Intelligence"
)

st.caption(
    "AI-assisted transformation portfolio analysis for "
    "dependencies, conflicts, sequencing, risks, resources, "
    "and bottlenecks."
)

st.divider()


# ============================================================
# METRICS
# ============================================================

graph = build_graph(items)

collisions = find_resource_collisions(items)

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "Initiatives",
    len(items)
)

metric2.metric(
    "Dependencies",
    graph.number_of_edges()
)

metric3.metric(
    "Shared Resources",
    len(collisions)
)

metric4.metric(
    "Potential Bottlenecks",
    sum(
        1
        for node in graph.nodes()
        if graph.out_degree(node) > 0
    )
)


# ============================================================
# TABS
# ============================================================

portfolio_tab, add_tab, analysis_tab = st.tabs(
    [
        "📋 Portfolio",
        "➕ Add Initiative",
        "🤖 Analysis"
    ]
)


# ============================================================
# PORTFOLIO
# ============================================================

with portfolio_tab:

    st.subheader(
        "Current Transformation Portfolio"
    )

    if not items:

        st.warning(
            "No initiatives are currently available."
        )

    else:

        columns = st.columns(3)

        for index, item in enumerate(items):

            with columns[index % 3]:

                with st.container(
                    border=True
                ):

                    st.markdown(
                        f"### {item['name']}"
                    )

                    st.write(
                        item["description"]
                    )

                    st.write(
                        "**Resources:** "
                        + ", ".join(
                            item["resources"]
                        )
                    )

                    dependencies = item.get(
                        "depends_on",
                        []
                    )

                    if dependencies:

                        dependency_names = []

                        for dependency in dependencies:

                            dependency_name = next(
                                (
                                    x["name"]
                                    for x in items
                                    if x["id"] == dependency
                                ),
                                dependency
                            )

                            dependency_names.append(
                                dependency_name
                            )

                        st.write(
                            "**Depends on:** "
                            + ", ".join(
                                dependency_names
                            )
                        )

                    else:

                        st.write(
                            "**Depends on:** None"
                        )

    st.divider()

    show_dependency_network(items)


# ============================================================
# ADD INITIATIVE
# ============================================================

with add_tab:

    st.subheader(
        "➕ Add a New Initiative"
    )

    st.write(
        "Add an initiative during the evaluator's live test. "
        "The application will immediately update the portfolio."
    )

    with st.form(
        "initiative_form",
        clear_on_submit=True
    ):

        initiative_name = st.text_input(
            "Initiative Name",
            placeholder="AI Fraud Detection"
        )

        initiative_description = st.text_area(
            "Description",
            placeholder=(
                "Detect suspicious customer transactions "
                "using customer and transaction data."
            )
        )

        initiative_resources = st.text_input(
            "Resources",
            placeholder=(
                "Data Scientists, Backend Engineers"
            )
        )

        dependency_options = [
            item["name"]
            for item in items
        ]

        selected_dependencies = st.multiselect(
            "Known Dependencies",
            options=dependency_options
        )

        add_button = st.form_submit_button(
            "Add & Analyze Impact",
            type="primary"
        )

    if add_button:

        if not initiative_name.strip():

            st.error(
                "Please enter an initiative name."
            )

        elif not initiative_description.strip():

            st.error(
                "Please enter an initiative description."
            )

        else:

            # ------------------------------------------------
            # Generate unique ID
            # ------------------------------------------------

            existing_ids = []

            for item in items:

                try:

                    existing_ids.append(
                        int(
                            item["id"].replace(
                                "I",
                                ""
                            )
                        )
                    )

                except ValueError:

                    continue

            next_id = (
                max(
                    existing_ids,
                    default=0
                ) + 1
            )

            # ------------------------------------------------
            # Convert dependency names to IDs
            # ------------------------------------------------

            dependency_ids = []

            for item in items:

                if item["name"] in selected_dependencies:

                    dependency_ids.append(
                        item["id"]
                    )

            # ------------------------------------------------
            # Create new initiative
            # ------------------------------------------------

            new_initiative = {
                "id": f"I{next_id}",
                "name": initiative_name.strip(),
                "description": initiative_description.strip(),
                "resources": [
                    resource.strip()
                    for resource in initiative_resources.split(",")
                    if resource.strip()
                ],
                "depends_on": dependency_ids
            }

            # ------------------------------------------------
            # Add to session state
            # ------------------------------------------------

            st.session_state.initiatives.append(
                new_initiative
            )

            # ------------------------------------------------
            # Recalculate analysis
            # ------------------------------------------------

            updated_items = (
                st.session_state.initiatives
            )

            llm_result = try_llm_analysis(
                updated_items
            )

            if llm_result:

                st.session_state.latest_analysis = (
                    llm_result
                )

            else:

                st.session_state.latest_analysis = (
                    analyze_portfolio(
                        updated_items
                    )
                )

            # ------------------------------------------------
            # SUCCESS MESSAGE
            # ------------------------------------------------

            st.session_state.add_success_message = (
                f"✅ '{new_initiative['name']}' was added "
                f"successfully to the transformation portfolio."
            )

            # ------------------------------------------------
            # Refresh UI
            # ------------------------------------------------

            st.rerun()


# ============================================================
# ANALYSIS
# ============================================================

with analysis_tab:

    st.subheader(
        "🤖 Transformation Landscape Analysis"
    )

    st.write(
        "The application evaluates dependencies, conflicts, "
        "recommended sequencing, risks, resource collisions, "
        "and bottlenecks."
    )

    if st.button(
        "Analyze Current Landscape",
        type="primary"
    ):

        with st.spinner(
            "Analyzing transformation landscape..."
        ):

            # Try LLM first
            llm_result = try_llm_analysis(
                items
            )

        if llm_result:

            st.session_state.latest_analysis = (
                llm_result
            )

            st.success(
                "AI-assisted analysis completed."
            )

        else:

            st.session_state.latest_analysis = (
                analyze_portfolio(
                    items
                )
            )

            st.success(
                "Transformation dependency analysis completed."
            )

    if st.session_state.latest_analysis:

        st.markdown(
            st.session_state.latest_analysis
        )

    else:

        st.info(
            "Click 'Analyze Current Landscape' "
            "to generate the analysis."
        )


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header(
    "⚙️ Project Controls"
)


# ------------------------------------------------------------
# Reset
# ------------------------------------------------------------

if st.sidebar.button(
    "Reset to Original Portfolio"
):

    st.session_state.initiatives = copy.deepcopy(
        load_original_portfolio()
    )

    st.session_state.latest_analysis = None

    st.rerun()


st.sidebar.divider()


# ------------------------------------------------------------
# Interview Demo
# ------------------------------------------------------------

st.sidebar.subheader(
    "🎯 Interview Demo"
)

st.sidebar.markdown(
    """
**Step 1**

Show the six starting initiatives.

**Step 2**

Show the dependency network.

**Step 3**

Run the transformation analysis.

**Step 4**

Add **AI Fraud Detection**.

**Step 5**

Select:

- Customer Data Platform
- Digital Commerce Channel

**Step 6**

Analyze the updated landscape.

**Step 7**

Explain the new dependency and resource impact.
"""
)


st.sidebar.divider()

st.sidebar.caption(
    "The application includes an optional LLM integration "
    "and a reliable local dependency-intelligence engine."
)