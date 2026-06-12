import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# Configuration de la page
# =========================

st.set_page_config(
    page_title="Dashboard Interactif",
    layout="wide"
)

st.title("📊 Dashboard Interactif Automatique")

# =========================
# Fonctions
# =========================

def detect_variable_type(series):

    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"

    elif pd.api.types.is_numeric_dtype(series):
        return "quantitative"

    else:
        return "qualitative"


def suggest_chart(x_type, y_type=None):

    if y_type is None:

        if x_type == "qualitative":
            return "Bar Chart"

        elif x_type == "quantitative":
            return "Histogram"

    else:

        if (
            x_type == "quantitative"
            and y_type == "quantitative"
        ):
            return "Scatter Plot"

        elif (
            x_type == "qualitative"
            and y_type == "quantitative"
        ):
            return "Box Plot"

        elif (
            x_type == "date"
            and y_type == "quantitative"
        ):
            return "Line Chart"

    return "Bar Chart"


# =========================
# Upload CSV
# =========================

uploaded_file = st.file_uploader(
    "Importer un fichier CSV",
    type=["csv"]
)

if uploaded_file:

    try:
        df = pd.read_csv(uploaded_file)

        # Tentative de conversion des dates
        for col in df.columns:
            try:
                df[col] = pd.to_datetime(df[col])
            except:
                pass

        st.subheader("Aperçu des données")

        st.dataframe(df.head())

        columns = df.columns.tolist()

        # =========================
        # Sidebar
        # =========================

        st.sidebar.header("Configuration")

        x_var = st.sidebar.selectbox(
            "Variable X",
            columns
        )

        y_var = st.sidebar.selectbox(
            "Variable Y",
            ["Aucune"] + columns
        )

        # =========================
        # Détection automatique
        # =========================

        x_type = detect_variable_type(df[x_var])

        if y_var == "Aucune":
            recommended_chart = suggest_chart(x_type)
        else:
            y_type = detect_variable_type(df[y_var])
            recommended_chart = suggest_chart(
                x_type,
                y_type
            )

        st.sidebar.success(
            f"Graphique recommandé : {recommended_chart}"
        )

        # =========================
        # Choix du graphique
        # =========================

        chart_options = [
            "Bar Chart",
            "Histogram",
            "Scatter Plot",
            "Box Plot",
            "Line Chart"
        ]

        default_index = (
            chart_options.index(recommended_chart)
            if recommended_chart in chart_options
            else 0
        )

        chart_type = st.sidebar.selectbox(
            "Type de graphique",
            chart_options,
            index=default_index
        )

        # =========================
        # Filtre simple
        # =========================

        filter_column = st.sidebar.selectbox(
            "Filtre",
            columns
        )

        values = df[filter_column].dropna().unique()

        selected_values = st.sidebar.multiselect(
            "Valeurs",
            values,
            default=values
        )

        filtered_df = df[
            df[filter_column].isin(selected_values)
        ]

        # =========================
        # Titre dynamique
        # =========================

        dynamic_title = (
            f"{chart_type} : {x_var}"
            if y_var == "Aucune"
            else f"{chart_type} : {x_var} vs {y_var}"
        )

        st.subheader(dynamic_title)

        # =========================
        # Graphiques
        # =========================

        if chart_type == "Histogram":

            fig = px.histogram(
                filtered_df,
                x=x_var,
                title=dynamic_title
            )

        elif chart_type == "Bar Chart":

            counts = (
                filtered_df[x_var]
                .value_counts()
                .reset_index()
            )

            counts.columns = [x_var, "Count"]

            fig = px.bar(
                counts,
                x=x_var,
                y="Count",
                title=dynamic_title
            )

        elif chart_type == "Scatter Plot":

            if y_var == "Aucune":
                st.warning(
                    "Veuillez sélectionner une variable Y."
                )
                st.stop()

            fig = px.scatter(
                filtered_df,
                x=x_var,
                y=y_var,
                title=dynamic_title
            )

        elif chart_type == "Box Plot":

            if y_var == "Aucune":
                st.warning(
                    "Veuillez sélectionner une variable Y."
                )
                st.stop()

            fig = px.box(
                filtered_df,
                x=x_var,
                y=y_var,
                title=dynamic_title
            )

        elif chart_type == "Line Chart":

            if y_var == "Aucune":
                st.warning(
                    "Veuillez sélectionner une variable Y."
                )
                st.stop()

            fig = px.line(
                filtered_df.sort_values(x_var),
                x=x_var,
                y=y_var,
                title=dynamic_title
            )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    except Exception as e:
        st.error(f"Erreur : {e}")

else:
    st.info("Importer un fichier CSV pour commencer.")
