"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.DataFrame({})
    regions = pd.DataFrame({})
    departments = pd.DataFrame({})

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    merged_df = pd.merge(
        departments,
        regions,
        left_on='region_code',
        right_on='code',
        how='left'
    )
    merged_df = merged_df.rename(columns={
        'code_x': 'code_dep',
        'name_x': 'name_dep',
        'code_y': 'code_reg',
        'name_y': 'name_reg'
    })
    result = merged_df[['code_reg', 'name_reg', 'code_dep', 'name_dep']]

    return result


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    regions_and_departments['code_dep_str'] = (
        regions_and_departments['code_dep'].astype(str)
        )
    referendum['Department code'] = referendum['Department code'].astype(str)
    merged_df = pd.merge(
        referendum,
        regions_and_departments,
        left_on='Department code',
        right_on='code_dep_str',
        how='inner'
    )
    merged_df = (
        merged_df[~merged_df['Department code'].str.contains('Z', na=False)]
        )
    merged_df = merged_df.drop(columns=['code_dep_str'])

    return merged_df


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    grouped = referendum_and_areas.groupby('code_reg').agg({
        'name_reg': 'first',
        'Registered': 'sum',
        'Abstentions': 'sum',
        'Null': 'sum',
        'Choice A': 'sum',
        'Choice B': 'sum'
    })
    result = grouped.reset_index().set_index('code_reg')
    result = result[
            [
                'name_reg',
                'Registered',
                'Abstentions',
                'Null',
                'Choice A',
                'Choice B'
            ]
        ]

    return result


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    regions_geo = gpd.read_file('regions.geojson')
    regions_geo['code'] = regions_geo['code'].astype(str)
    referendum_result_by_regions.index = (
        referendum_result_by_regions.index.astype(str)
    )
    merged = regions_geo.merge(
        referendum_result_by_regions,
        left_on='code',
        right_index=True,
        how='left'
    )
    total_votes = merged['Choice A'] + merged['Choice B']
    merged['ratio'] = merged['Choice A'] / total_votes.where(
        total_votes > 0, 1
        )
    fig, ax = plt.subplots(1, 1, figsize=(10, 8))
    merged.plot(
        column='ratio',
        ax=ax,
        legend=True,
        cmap='RdYlBu',
        edgecolor='black',
        linewidth=0.5,
        legend_kwds={
            'label': "Taux de vote pour le Choix A",
            'orientation': "horizontal"
        }
    )
    ax.set_title("""
                 Résultats du référendum par région
                 (Taux de vote pour le Choix A)""")
    ax.set_axis_off()
    plt.tight_layout()
    return merged


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
