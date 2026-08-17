import streamlit as st
import numpy as np
import sympy as sp
import pandas as pd
import matplotlib.pyplot as plt

from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# ==========================================================
# CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="PolySolve",
    page_icon="📐",
    layout="wide"
)

x = sp.symbols("x")


# ==========================================================
# STYLE
# ==========================================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 0;
}

.subtitle {
    color: #8a8a8a;
    margin-top: -8px;
    margin-bottom: 25px;
}

.result-card {
    padding: 15px;
    border-radius: 12px;
    border: 1px solid rgba(128,128,128,0.25);
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# SESSION
# ==========================================================

if "historique" not in st.session_state:
    st.session_state.historique = []


# ==========================================================
# OUTILS
# ==========================================================

def nombre_propre(nombre):

    nombre = float(nombre)

    if abs(nombre - round(nombre)) < 1e-10:
        return str(int(round(nombre)))

    return f"{nombre:.8g}"


def construire_polynome(coefficients):

    degre = len(coefficients) - 1

    polynome = 0

    for i, coefficient in enumerate(coefficients):

        puissance = degre - i

        polynome += coefficient * x**puissance

    return sp.expand(polynome)


def calculer_racines(coefficients):

    return np.roots(coefficients)


def creer_graphique(coefficients, racines):

    racines_reelles = [
        r.real
        for r in racines
        if abs(r.imag) < 1e-9
    ]

    if racines_reelles:

        minimum = min(racines_reelles)
        maximum = max(racines_reelles)

        largeur = maximum - minimum

        if largeur < 3:
            largeur = 6

        marge = largeur * 0.7

        xmin = minimum - marge
        xmax = maximum + marge

    else:

        xmin = -10
        xmax = 10


    X = np.linspace(
        xmin,
        xmax,
        1500
    )

    Y = np.polyval(
        coefficients,
        X
    )


    fig, ax = plt.subplots(
        figsize=(9, 5)
    )


    ax.plot(
        X,
        Y,
        linewidth=2,
        label="P(x)"
    )


    ax.axhline(
        0,
        linewidth=1
    )

    ax.axvline(
        0,
        linewidth=1
    )


    for racine in racines_reelles:

        ax.scatter(
            racine,
            0,
            s=70
        )

        ax.annotate(
            f"x = {nombre_propre(racine)}",
            (racine, 0),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center"
        )


    ax.set_title(
        "Représentation graphique"
    )

    ax.set_xlabel(
        "x"
    )

    ax.set_ylabel(
        "P(x)"
    )

    ax.grid(
        True,
        alpha=0.3
    )

    ax.legend()

    fig.tight_layout()

    return fig


# ==========================================================
# PDF
# ==========================================================

def generer_pdf(
    polynome,
    degre,
    coefficients,
    racines,
    factorisation,
    derivee,
    delta,
    figure
):

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    largeur, hauteur = A4

    y = hauteur - 55


    pdf.setFont(
        "Helvetica-Bold",
        21
    )

    pdf.drawString(
        45,
        y,
        "PolySolve Engineering"
    )


    y -= 25

    pdf.setFont(
        "Helvetica",
        10
    )

    pdf.drawString(
        45,
        y,
        datetime.now().strftime(
            "%d/%m/%Y - %H:%M"
        )
    )


    y -= 45

    pdf.setFont(
        "Helvetica-Bold",
        14
    )

    pdf.drawString(
        45,
        y,
        "Equation polynomiale"
    )


    y -= 25

    pdf.setFont(
        "Helvetica",
        11
    )

    pdf.drawString(
        45,
        y,
        f"P(x) = {str(polynome)}"
    )


    y -= 35

    pdf.setFont(
        "Helvetica-Bold",
        14
    )

    pdf.drawString(
        45,
        y,
        "Informations"
    )


    y -= 22

    pdf.setFont(
        "Helvetica",
        11
    )

    pdf.drawString(
        45,
        y,
        f"Degre : {degre}"
    )

    y -= 18

    pdf.drawString(
        45,
        y,
        f"Coefficient dominant : {coefficients[0]}"
    )

    y -= 18

    pdf.drawString(
        45,
        y,
        f"Constante : {coefficients[-1]}"
    )


    if delta is not None:

        y -= 18

        pdf.drawString(
            45,
            y,
            f"Discriminant : {delta}"
        )


    y -= 35

    pdf.setFont(
        "Helvetica-Bold",
        14
    )

    pdf.drawString(
        45,
        y,
        "Solutions"
    )


    y -= 22

    pdf.setFont(
        "Helvetica",
        11
    )


    for i, racine in enumerate(
        racines,
        start=1
    ):

        pdf.drawString(
            55,
            y,
            f"x{i} = {racine}"
        )

        y -= 18


    y -= 15

    pdf.setFont(
        "Helvetica-Bold",
        14
    )

    pdf.drawString(
        45,
        y,
        "Analyse symbolique"
    )


    y -= 22

    pdf.setFont(
        "Helvetica",
        11
    )

    pdf.drawString(
        45,
        y,
        f"Factorisation : {factorisation}"
    )

    y -= 18

    pdf.drawString(
        45,
        y,
        f"Derivee : {derivee}"
    )


    graphique = BytesIO()

    figure.savefig(
        graphique,
        format="png",
        dpi=180,
        bbox_inches="tight"
    )

    graphique.seek(0)


    from reportlab.lib.utils import ImageReader

    image = ImageReader(
        graphique
    )


    pdf.drawImage(
        image,
        55,
        60,
        width=480,
        height=250,
        preserveAspectRatio=True
    )


    pdf.save()

    buffer.seek(0)

    return buffer


# ==========================================================
# TITRE
# ==========================================================

st.markdown(
    '<p class="main-title">POLYSOLVE</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Engineering Polynomial Solver</p>',
    unsafe_allow_html=True
)


# ==========================================================
# INTERFACE
# ==========================================================

col_param, col_resultats = st.columns(
    [1, 2]
)


# ==========================================================
# PARAMÈTRES
# ==========================================================

with col_param:

    st.subheader(
        "⚙️ Paramètres"
    )

    degre = st.number_input(
        "Degré du polynôme",
        min_value=1,
        max_value=15,
        value=2,
        step=1
    )


    st.markdown(
        "### Coefficients"
    )


    coefficients = []


    for puissance in range(
        int(degre),
        -1,
        -1
    ):

        if puissance == 0:

            label = "Constante"

        elif puissance == 1:

            label = "Coefficient de x"

        else:

            label = (
                f"Coefficient de x^{puissance}"
            )


        valeur = st.number_input(

            label,

            value=0.0,

            step=1.0,

            key=f"coef_{puissance}"
        )


        coefficients.append(
            valeur
        )


    bouton = st.button(
        "🔎 Résoudre le polynôme",
        type="primary",
        use_container_width=True
    )


# ==========================================================
# RÉSULTATS
# ==========================================================

with col_resultats:

    if bouton:

        if abs(coefficients[0]) < 1e-12:

            st.error(
                "Le coefficient du terme de plus haut degré ne peut pas être nul."
            )

        else:

            polynome = construire_polynome(
                coefficients
            )


            racines = calculer_racines(
                coefficients
            )


            factorisation = sp.factor(
                polynome
            )


            derivee = sp.diff(
                polynome,
                x
            )


            delta = None

            if int(degre) == 2:

                a, b, c = coefficients

                delta = (
                    b**2
                    - 4*a*c
                )


            # ==================================================
            # EQUATION
            # ==================================================

            st.subheader(
                "📐 Polynôme"
            )


            st.latex(
                "P(x)="
                + sp.latex(polynome)
            )


            # ==================================================
            # CARTES
            # ==================================================

            c1, c2, c3, c4 = st.columns(4)


            c1.metric(
                "Degré",
                int(degre)
            )


            c2.metric(
                "Coefficient dominant",
                nombre_propre(
                    coefficients[0]
                )
            )


            c3.metric(
                "Constante",
                nombre_propre(
                    coefficients[-1]
                )
            )


            c4.metric(
                "Discriminant",
                (
                    nombre_propre(delta)
                    if delta is not None
                    else "—"
                )
            )


            # ==================================================
            # RACINES
            # ==================================================

            st.subheader(
                "🎯 Solutions"
            )


            lignes = []


            for i, racine in enumerate(
                racines,
                start=1
            ):

                if abs(
                    racine.imag
                ) < 1e-9:

                    valeur = nombre_propre(
                        racine.real
                    )

                    nature = "Réelle"

                else:

                    signe = (
                        "+"
                        if racine.imag >= 0
                        else "-"
                    )

                    valeur = (
                        f"{nombre_propre(racine.real)} "
                        f"{signe} "
                        f"{nombre_propre(abs(racine.imag))}i"
                    )

                    nature = "Complexe"


                lignes.append({

                    "Racine": f"x{i}",

                    "Valeur": valeur,

                    "Nature": nature

                })


            dataframe = pd.DataFrame(
                lignes
            )


            st.dataframe(
                dataframe,
                use_container_width=True,
                hide_index=True
            )


            # ==================================================
            # ANALYSE
            # ==================================================

            st.subheader(
                "📊 Analyse"
            )


            st.write(
                "**Factorisation :**"
            )

            st.latex(
                sp.latex(
                    factorisation
                )
            )


            st.write(
                "**Dérivée :**"
            )

            st.latex(
                "P'(x)="
                + sp.latex(
                    derivee
                )
            )


            if delta is not None:

                if delta > 0:

                    st.success(
                        "Le polynôme possède deux racines réelles distinctes."
                    )

                elif abs(delta) < 1e-12:

                    st.info(
                        "Le polynôme possède une racine réelle double."
                    )

                else:

                    st.warning(
                        "Le polynôme possède deux racines complexes conjuguées."
                    )


            # ==================================================
            # GRAPHIQUE
            # ==================================================

            st.subheader(
                "📈 Graphique"
            )


            fig = creer_graphique(
                coefficients,
                racines
            )


            st.pyplot(
                fig,
                use_container_width=True
            )


            # ==================================================
            # HISTORIQUE
            # ==================================================

            st.session_state.historique.append({

                "Date": datetime.now().strftime(
                    "%d/%m/%Y %H:%M"
                ),

                "Polynôme": str(
                    polynome
                ),

                "Degré": int(
                    degre
                )

            })


            # ==================================================
            # EXPORTS
            # ==================================================

            st.subheader(
                "💾 Export"
            )


            col_pdf, col_csv, col_png = st.columns(
                3
            )


            pdf = generer_pdf(
                polynome,
                int(degre),
                coefficients,
                racines,
                factorisation,
                derivee,
                delta,
                fig
            )


            with col_pdf:

                st.download_button(

                    "📄 Télécharger PDF",

                    data=pdf,

                    file_name="polysolve_rapport.pdf",

                    mime="application/pdf",

                    use_container_width=True
                )


            csv_data = dataframe.to_csv(
                index=False,
                sep=";"
            )


            with col_csv:

                st.download_button(

                    "📊 Télécharger CSV",

                    data=csv_data,

                    file_name="polysolve_solutions.csv",

                    mime="text/csv",

                    use_container_width=True
                )


            image_buffer = BytesIO()

            fig.savefig(
                image_buffer,
                format="png",
                dpi=300,
                bbox_inches="tight"
            )

            image_buffer.seek(0)


            with col_png:

                st.download_button(

                    "🖼️ Télécharger graphique",

                    data=image_buffer,

                    file_name="polysolve_graphique.png",

                    mime="image/png",

                    use_container_width=True
                )


# ==========================================================
# HISTORIQUE
# ==========================================================

st.divider()

st.subheader(
    "🕘 Historique des calculs"
)


if st.session_state.historique:

    historique_df = pd.DataFrame(
        st.session_state.historique
    )


    st.dataframe(
        historique_df,
        use_container_width=True,
        hide_index=True
    )


    if st.button(
        "🗑️ Vider l'historique"
    ):

        st.session_state.historique = []

        st.rerun()

else:

    st.info(
        "Aucun calcul effectué pour le moment."
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.caption(
    "PolySolve Engineering • Solveur d'équations polynomiales"
)