
import os

import pandas as pd
import sqlalchemy
import streamlit as st


# --------------------------------------------------
# 1. Configuration de la page
# --------------------------------------------------

st.set_page_config(
    page_title="Divvy - Analyse des trajets",
    page_icon="🚲",
    layout="wide"
)


# --------------------------------------------------
# 2. Connexion à PostgreSQL
# --------------------------------------------------

PG = (
    f"postgresql+psycopg2://"
    f"{os.getenv('PG_USER', 'divvy')}:"
    f"{os.getenv('PG_PASSWORD', 'divvy')}"
    f"@{os.getenv('PG_HOST', 'postgres')}:5432/"
    f"{os.getenv('PG_DB', 'divvy')}"
)


# --------------------------------------------------
# 3. Chargement des données Gold
# --------------------------------------------------

@st.cache_data(ttl=600)
def charger_donnees():
    moteur = sqlalchemy.create_engine(PG)

    station_period = pd.read_sql(
        "SELECT * FROM gold_station_period",
        moteur
    )

    monthly_overview = pd.read_sql(
        "SELECT * FROM gold_monthly_overview",
        moteur
    )

    station_ranking = pd.read_sql(
        "SELECT * FROM gold_station_ranking",
        moteur
    )

    moteur.dispose()

    return station_period, monthly_overview, station_ranking


# --------------------------------------------------
# 4. Calcul et affichage des KPI
# --------------------------------------------------

def afficher_kpi(monthly_overview):

    # Données des utilisateurs occasionnels
    casual_data = monthly_overview[
        monthly_overview["member_casual"] == "casual"
    ]

    # KPI 1 : Part des trajets occasionnels
    total_trajets = monthly_overview["total_trips"].sum()
    trajets_casual = casual_data["total_trips"].sum()

    part_casual = trajets_casual / total_trajets * 100

    # KPI 2 : Nombre de trajets occasionnels
    # KPI 3 : Durée moyenne des trajets occasionnels
    duree_moyenne_casual = (
        (casual_data["avg_duration_minutes"] * casual_data["total_trips"]).sum()
        / trajets_casual
    )

    # Affichage des trois premiers KPI
    col1, col2, col3 = st.columns(3)

    col1.metric(
        label="Part des trajets occasionnels",
        value=f"{part_casual:.1f}%"
    )

    col2.metric(
        label="Nombre de trajets occasionnels",
        value=f"{int(trajets_casual):,}".replace(",", " ")
    )

    col3.metric(
        label="Durée moyenne des trajets occasionnels",
        value=f"{duree_moyenne_casual:.1f} min"
    )

        # KPI 4 : Répartition des trajets occasionnels par véhicule
    repartition_vehicules = (
        casual_data.groupby("rideable_type")["total_trips"].sum()
    )

    part_vehicules = repartition_vehicules / trajets_casual * 100

    st.subheader("Répartition des trajets occasionnels par véhicule")

    # Ordre et libellés d'affichage
    ordre_vehicules = [
        ("classic_bike", "🚲 Vélo classique"),
        ("electric_bike", "⚡ Vélo électrique"),
        ("electric_scooter", "🛴 Scooter électrique"),
    ]

    colonnes = st.columns(3)

    for colonne, (vehicule, label) in zip(colonnes, ordre_vehicules):
        pourcentage = part_vehicules.get(vehicule, 0)
        nombre_trajets = repartition_vehicules.get(vehicule, 0)

        with colonne:
            st.metric(
                label=label,
                value=f"{pourcentage:.1f} %",
                help="Part du total des trajets occasionnels"
            )

            st.progress(min(int(round(pourcentage)), 100))

            st.caption(
                f"{nombre_trajets:,.0f} trajets".replace(",", " ")
            )


# --------------------------------------------------
# 5. Interface du tableau de bord
# --------------------------------------------------

st.title("Analyse des trajets Divvy")

st.write(
    "Tableau de bord consacré à l'analyse des utilisateurs "
    "occasionnels et abonnés du service Divvy."
)


# --------------------------------------------------
# 6. Exécution de l'application
# --------------------------------------------------

try:
    station_period, monthly_overview, station_ranking = charger_donnees()

    st.success("Connexion à PostgreSQL réussie.")

    afficher_kpi(monthly_overview)


    # --------------------------------------------------
    # 7. Évolution mensuelle des trajets occasionnels
    # --------------------------------------------------

    st.header("1. Quand concentrer les campagnes ?")

    
    st.markdown("### Contexte")
    st.write(
        "La fréquentation des utilisateurs occasionnels varie selon les "
        "saisons. Divvy doit identifier les périodes où ces utilisateurs "
        "sont les plus actifs afin de concentrer ses campagnes de conversion "
        "au moment où leur potentiel est le plus important."
    )

    st.markdown("### Constat")
    st.write(
        "Les résultats révèlent une forte saisonnalité. En 2024, le pic "
        "de fréquentation est atteint en septembre avec 346 494 trajets, "
        "tandis qu'en 2025, il intervient en août avec 337 878 trajets. "
        "Les mois de juillet à septembre constituent globalement la "
        "période la plus fréquentée. À l'inverse, janvier et décembre "
        "présentent les volumes les plus faibles. On observe également "
        "une diminution de 7,1 % du volume annuel entre 2024 et 2025."
    )

    st.markdown("### Recommandation")
    st.write(
        "Divvy devrait renforcer ses campagnes de conversion dès le "
        "printemps, notamment à partir de mai, afin de toucher les "
        "utilisateurs occasionnels avant la haute saison. Les actions "
        "commerciales pourraient être intensifiées en juillet et août, "
        "puis maintenues en septembre pour profiter de la fréquentation "
        "encore élevée. La baisse du volume annuel en 2025 justifie "
        "également de suivre régulièrement l'efficacité de ces campagnes."
    )


    # Filtrer les trajets occasionnels
    casual_monthly = monthly_overview[
        monthly_overview["member_casual"] == "casual"
    ].copy()

    # Filtre sur les années
    annees = sorted(casual_monthly["year"].unique())

    annees_selectionnees = st.multiselect(
        "Sélectionner les années",
        options=annees,
        default=annees
    )

    casual_monthly = casual_monthly[
        casual_monthly["year"].isin(annees_selectionnees)
    ]

    # Agrégation mensuelle de tous les types de véhicules
    evolution_mensuelle = (
        casual_monthly
        .groupby(["year", "month"], as_index=False)["total_trips"]
        .sum()
    )

    # Création du graphique
    import plotly.express as px

    fig_mensuel = px.line(
        evolution_mensuelle,
        x="month",
        y="total_trips",
        color="year",
        markers=True,
        title="Évolution mensuelle des trajets occasionnels",
        labels={
            "month": "Mois",
            "total_trips": "Nombre de trajets",
            "year": "Année"
        },
        category_orders={
            "month": list(range(1, 13))
        }
    )

    fig_mensuel.update_layout(
        xaxis=dict(
            tickmode="array",
            tickvals=list(range(1, 13)),
            ticktext=[
                "Janvier", "Février", "Mars", "Avril",
                "Mai", "Juin", "Juillet", "Août",
                "Septembre", "Octobre", "Novembre", "Décembre"
            ]
        ),
        legend_title="Année"
    )

    st.plotly_chart(fig_mensuel, use_container_width=True)


    # --------------------------------------------------
    # 8. Identification des stations prioritaires
    # --------------------------------------------------

    st.header("2. Où concentrer les campagnes ?")

    st.markdown("### Contexte")
    st.write(
        "Toutes les stations ne présentent pas le même potentiel de conversion. "
        "Il est donc nécessaire de repérer celles qui génèrent le plus de trajets "
        "occasionnels, mais aussi celles où ces utilisateurs représentent une "
        "part importante de la fréquentation."
    )

    st.markdown("### Constat")
    st.write(
        "Streeter Dr & Grand Ave arrive en tête avec 74 745 trajets occasionnels, "
        "suivie de DuSable Lake Shore Dr & Monroe St avec 65 432 trajets. "
        "Cette dernière présente également une part d'occasionnels élevée de "
        "78,27 %. Shedd Aquarium se distingue par la proportion la plus forte "
        "du classement : 81,76 % de ses 46 383 trajets sont effectués par des "
        "occasionnels. Navy Pier présente également une part élevée de 78,02 %."
    )

    st.markdown("### Recommandation")
    st.write(
        "Divvy devrait prioriser les campagnes autour de Streeter Dr & Grand Ave "
        "et de DuSable Lake Shore Dr & Monroe St pour toucher un grand nombre "
        "d'utilisateurs occasionnels. Shedd Aquarium et Navy Pier constituent "
        "des sites complémentaires intéressants, car les occasionnels y "
        "représentent une part particulièrement importante de la fréquentation. "
        "Les campagnes peuvent ainsi combiner des stations à fort volume et "
        "des stations à fort potentiel de conversion relatif."
    )

    # Agrégation des données par station
    stations_analyse = (
        station_period
        .groupby(["station_id_reference", "start_station_name"], as_index=False)
        .agg(
            total_trips=("total_trips", "sum"),
            casual_trips=("casual_trips", "sum")
        )
    )

    # Calcul de la part des trajets occasionnels
    stations_analyse["casual_share_pct"] = (
        stations_analyse["casual_trips"]
        / stations_analyse["total_trips"] * 100
    )

    # Sélection des 10 stations avec le plus de trajets occasionnels
    top_stations = (
        stations_analyse
        .nlargest(10, "casual_trips")
        .sort_values("casual_trips", ascending=True)
    )

    top_stations["station_label"] = (
        top_stations["start_station_name"]
        + " (" + top_stations["station_id_reference"].astype(str) + ")"
    )

    # Création du graphique
    fig_stations = px.bar(
        top_stations,
        x="casual_trips",
        y="station_label",
        orientation="h",
        color="casual_share_pct",
        color_continuous_scale="Blues",
        text="casual_share_pct",
        title="Top 10 des stations selon le volume de trajets occasionnels",
        labels={
            "casual_trips": "Nombre de trajets occasionnels",
            "station_label": "Station",
            "casual_share_pct": "Part des trajets occasionnels (%)"
        }
    )

    fig_stations.update_traces(
        texttemplate="%{text:.1f} %",
        textposition="outside"
    )

    fig_stations.update_layout(
        yaxis_title="Station de départ",
        xaxis_title="Nombre de trajets occasionnels",
        coloraxis_colorbar_title="Part occasionnelle (%)"
    )

    st.plotly_chart(fig_stations, use_container_width=True)


    # --------------------------------------------------
    # 9. Analyse des trajets occasionnels par véhicule
    # --------------------------------------------------

    st.header("3. Quels véhicules ciblent les campagnes ?")

    st.markdown("### Contexte")
    st.write(
        "Le type de véhicule utilisé peut aider Divvy à adapter ses campagnes "
        "de conversion aux habitudes des utilisateurs occasionnels. "
        "Il est donc intéressant de comparer l'évolution de la répartition "
        "entre vélos électriques, vélos classiques et trottinettes."
    )

    st.markdown("### Constat")
    st.write(
        "En 2024, les vélos électriques représentent 50,72 % des trajets "
        "occasionnels, contre 45,31 % pour les vélos classiques et 3,96 % "
        "pour les trottinettes électriques. En 2025, la part des vélos "
        "électriques atteint 66,36 %, soit une progression de 15,64 points. "
        "Les vélos classiques reculent parallèlement à 33,64 %. "
        "Aucune utilisation de trottinette électrique n'apparaît dans "
        "les données de 2025."
    )

    st.markdown("### Recommandation")
    st.write(
        "Divvy devrait privilégier des campagnes de conversion mettant "
        "en avant les vélos électriques, dont l'utilisation progresse "
        "fortement chez les occasionnels. Des offres d'abonnement associées "
        "à ce type de vélo pourraient être particulièrement pertinentes. "
        "Les vélos classiques peuvent rester présents dans les campagnes, "
        "mais avec une priorité moindre. L'absence de trajets en trottinette "
        "dans les données de 2025 doit être prise en compte avant toute "
        "action marketing sur ce véhicule."
    )

    # Filtrer les trajets occasionnels
    casual_vehicles = monthly_overview[
        monthly_overview["member_casual"] == "casual"
    ].copy()

    # Filtre interactif sur les années
    annees_vehicules = sorted(casual_vehicles["year"].unique())

    annees_vehicules_selectionnees = st.multiselect(
        "Comparer les années pour les types de véhicules",
        options=annees_vehicules,
        default=annees_vehicules,
        key="annees_vehicules"
    )

    casual_vehicles = casual_vehicles[
        casual_vehicles["year"].isin(annees_vehicules_selectionnees)
    ]

    # Agrégation des trajets par type de véhicule
    repartition_vehicules = (
        casual_vehicles
        .groupby("rideable_type", as_index=False)["total_trips"]
        .sum()
    )

    # Calcul de la proportion de chaque véhicule
    total_vehicules = repartition_vehicules["total_trips"].sum()

    repartition_vehicules["part_pct"] = (
        repartition_vehicules["total_trips"] / total_vehicules * 100
    )

    # Graphique en barres
    fig_vehicules = px.bar(
        repartition_vehicules,
        x="rideable_type",
        y="total_trips",
        color="rideable_type",
        text="part_pct",
        title="Répartition des trajets occasionnels par type de véhicule",
        labels={
            "rideable_type": "Type de véhicule",
            "total_trips": "Nombre de trajets",
            "part_pct": "Part des trajets (%)"
        }
    )

    fig_vehicules.update_traces(
        texttemplate="%{text:.1f} %",
        textposition="outside"
    )

    fig_vehicules.update_layout(
        showlegend=False,
        xaxis_title="Type de véhicule",
        yaxis_title="Nombre de trajets occasionnels"
    )

    st.plotly_chart(fig_vehicules, use_container_width=True)


    
    # --------------------------------------------------
    # 10. Comparaison des stations entre 2024 et 2025
    # --------------------------------------------------

    st.header("4. Les stations prioritaires évoluent-elles ?")

    st.markdown("### Contexte")
    st.write(
        "Comparer les stations entre 2024 et 2025 permet de vérifier "
        "si les lieux présentant le plus fort potentiel de conversion "
        "restent les mêmes d'une année à l'autre. Cette comparaison "
        "aide Divvy à adapter la localisation de ses campagnes."
    )

    st.markdown("### Constat")
    st.write(
        "La majorité des stations du classement enregistrent une baisse "
        "du nombre de trajets occasionnels en 2025. DuSable Lake Shore "
        "Dr & Monroe St reste une station majeure avec 31 326 trajets, "
        "contre 34 106 en 2024. Streeter Dr & Grand Ave conserve un "
        "volume important de 23 697 trajets, mais connaît une baisse "
        "marquée par rapport aux 51 048 trajets de 2024. À l'inverse, "
        "Navy Pier apparaît dans le classement 2025 avec 27 414 trajets, "
        "sans volume correspondant en 2024 dans cette comparaison."
    )

    st.markdown("### Recommandation")
    st.write(
        "Divvy devrait conserver DuSable Lake Shore Dr & Monroe St "
        "parmi ses stations prioritaires, car son volume de trajets "
        "occasionnels reste élevé sur les deux années. Streeter Dr & "
        "Grand Ave mérite également une attention particulière, mais "
        "sa forte baisse justifie d'analyser l'évolution de sa "
        "fréquentation avant d'y concentrer autant de moyens qu'en 2024. "
        "Navy Pier constitue une nouvelle opportunité à étudier pour "
        "les campagnes de conversion en 2025."
    )

    # Agrégation par nom de station et par année
    stations_annees = (
        station_period[
            station_period["start_station_name"].notna()
        ]
        .groupby(
            ["start_station_name", "year"],
            as_index=False
        )["casual_trips"]
        .sum()
    )

    # Sélection des 10 stations les plus fréquentées
    # sur les deux années cumulées
    top_stations_annees = (
        stations_annees
        .groupby("start_station_name", as_index=False)["casual_trips"]
        .sum()
        .nlargest(10, "casual_trips")
    )

    # Conserver uniquement les 10 stations sélectionnées
    comparaison_stations = stations_annees.merge(
        top_stations_annees[["start_station_name"]],
        on="start_station_name",
        how="inner"
    )

    # Définir l'ordre des stations
    ordre_stations = (
        top_stations_annees
        .sort_values("casual_trips", ascending=True)
        ["start_station_name"]
        .tolist()
    )

    # Créer le graphique
    fig_comparaison = px.bar(
        comparaison_stations,
        x="casual_trips",
        y="start_station_name",
        color="year",
        barmode="group",
        category_orders={
            "start_station_name": ordre_stations,
            "year": [2024, 2025]
        },
        title="Comparaison des trajets occasionnels par station entre 2024 et 2025",
        labels={
            "casual_trips": "Nombre de trajets occasionnels",
            "start_station_name": "Station de départ",
            "year": "Année"
        }
    )

    fig_comparaison.update_layout(
        xaxis_title="Nombre de trajets occasionnels",
        yaxis_title="Station de départ",
        legend_title="Année"
    )

    st.plotly_chart(fig_comparaison, use_container_width=True)


    
    # --------------------------------------------------
    # 11. Conclusion générale
    # --------------------------------------------------

    st.header("5. Conclusion générale")

    st.markdown("### Bilan de l'analyse")

    st.write(
        "L'analyse des données Divvy sur les années 2024 et 2025 "
        "a permis d'identifier les principales caractéristiques des "
        "utilisateurs occasionnels et de mettre en évidence plusieurs "
        "opportunités pour favoriser leur conversion en abonnés. "
        "Les résultats montrent que le potentiel de conversion varie "
        "selon les périodes de l'année, les stations fréquentées et "
        "les types de véhicules utilisés."
    )

    st.write(
        "La fréquentation occasionnelle présente une forte saisonnalité, "
        "avec une activité particulièrement importante entre mai et "
        "septembre et des pics observés en août et septembre. "
        "L'analyse géographique révèle également que certaines stations, "
        "comme Streeter Dr & Grand Ave et DuSable Lake Shore Dr & Monroe St, "
        "concentrent un nombre important de trajets occasionnels. "
        "D'autres emplacements, notamment Shedd Aquarium et Navy Pier, "
        "se distinguent par une proportion élevée d'utilisateurs occasionnels."
    )

    st.write(
        "Enfin, l'évolution des usages entre 2024 et 2025 met en évidence "
        "une progression importante de la part des vélos électriques dans "
        "les trajets occasionnels, qui passe de 50,72 % à 66,36 %. "
        "Cette évolution constitue un élément intéressant pour adapter "
        "les offres et les messages commerciaux aux habitudes des utilisateurs."
    )

    st.markdown("### Plan d'action recommandé")

    st.markdown("**1. Adapter le calendrier des campagnes**")

    st.write(
        "Débuter les actions marketing dès le mois de mai afin de toucher "
        "les utilisateurs avant la haute saison. Renforcer leur intensité "
        "en juillet et août, puis maintenir une présence en septembre "
        "pour profiter des derniers mois de forte fréquentation."
    )

    st.markdown("**2. Cibler les stations à fort potentiel**")

    st.write(
        "Concentrer prioritairement les actions autour de Streeter Dr & "
        "Grand Ave et de DuSable Lake Shore Dr & Monroe St, qui présentent "
        "des volumes importants de trajets occasionnels. Compléter ce "
        "dispositif avec Shedd Aquarium et Navy Pier, où la proportion "
        "d'utilisateurs occasionnels est particulièrement élevée."
    )

    st.markdown("**3. Adapter les offres aux habitudes de déplacement**")

    st.write(
        "Mettre davantage en avant les avantages de l'abonnement pour "
        "les utilisateurs de vélos électriques, dont l'utilisation "
        "progresse fortement. Les communications commerciales pourraient "
        "notamment valoriser les possibilités offertes par l'abonnement "
        "pour les déplacements réguliers."
    )

    st.markdown("### Réponse à la question décisionnelle")

    st.write(
        "Ainsi, pour répondre à notre problématique visant à identifier "
        "où et quand concentrer les campagnes de conversion des utilisateurs "
        "occasionnels en abonnés, Divvy devrait prioritairement cibler "
        "Streeter Dr & Grand Ave et DuSable Lake Shore Dr & Monroe St, "
        "ainsi que des stations touristiques comme Shedd Aquarium et Navy Pier, "
        "où la proportion d'utilisateurs occasionnels est particulièrement élevée. "
        "Les campagnes devraient être lancées dès le mois de mai, renforcées "
        "durant les mois de juillet et août, puis maintenues en septembre, "
        "en privilégiant les vélos électriques, qui représentent une part "
        "croissante des trajets occasionnels. Cette stratégie permettrait "
        "de maximiser les opportunités de conversion en abonnements."
    )

    st.success(
        "L'objectif final est de mettre en place une stratégie de conversion "
        "ciblée, saisonnière et adaptée aux comportements des utilisateurs "
        "occasionnels."
    )

except Exception as e:
    st.error(f"Erreur lors du chargement des données : {e}")
