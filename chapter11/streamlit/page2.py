import streamlit as st
import pandas as pd
import logging
import nfl_data_py as nfl
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__) 

st.header("SportsWorldCentral Data App")
st.subheader("Team Touchdown Totals")

if 'flat_team_df_ordered' not in st.session_state or 'unique_leagues' not in st.session_state:
    st.warning("Data not loaded yet. Please visit the Team Rosters page first.")
else:
    try:
        flat_team_df_ordered = st.session_state['flat_team_df_ordered']
        unique_leagues = st.session_state['unique_leagues']

        selected_league = st.sidebar.selectbox('Pick league ID', unique_leagues)

        st.sidebar.divider()
        st.sidebar.subheader(":blue[Data sources]")
        st.sidebar.text("SportsWorldCentral")
        st.sidebar.text("NFLDataPy")

        flat_team_df_ordered['league_id'] = flat_team_df_ordered['league_id'].astype(str)
        filtered_df = flat_team_df_ordered[flat_team_df_ordered['league_id'] == selected_league]

        if filtered_df.empty:
            st.info("No teams found for selected league.")
        else:
            nfl_data_2023_df = nfl.import_seasonal_data([2023], 'REG')
            columns_to_select = ['player_id', 'passing_tds', 'rushing_tds', 'receiving_tds']
            nfl_data_2023_subset_df = nfl_data_2023_df[columns_to_select].copy()

            nfl_data_2023_subset_df['total_tds'] = (
                nfl_data_2023_subset_df['passing_tds'] +
                nfl_data_2023_subset_df['rushing_tds'] +
                nfl_data_2023_subset_df['receiving_tds']
            )

            merged_df = pd.merge(
                filtered_df,
                nfl_data_2023_subset_df,
                how='left',
                left_on='gsis_id',
                right_on='player_id'
            )

            grouped_df = merged_df.groupby('team_name')['total_tds'].sum().sort_values(ascending=True)
            fig, ax = plt.subplots()
            grouped_df.plot(kind="barh", xlabel='Total TDs', ylabel="Team Name", title="Total TDs - 2023", ax=ax)
            st.pyplot(fig)

    except Exception as e:
        st.error("An error occurred while generating team stats.")
        st.exception(e)
        logger.exception("Error in page2")
