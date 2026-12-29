from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from load_data import load_csv

root_dir = Path(__file__).resolve().parent.parent
outputs_dir = root_dir / "outputs"

df = load_csv("formula1DataEngineeringDataset.csv")


def printing_info(df):
    # Basic information about the dataset
    print("Number of different races:", df["raceId"].nunique())
    print("Number of different drivers:", df["driverId"].nunique())
    print("Number of different constructors:", df["constructorId"].nunique())
    print("Different years in the dataset:", df["year"].unique())
    print("How many Grand Prix were held in each year:", df["name_x"].nunique())
    print(
        "How many nationalities are represented in the dataset:",
        df["nationality"].nunique(),
    )
    print("How many grids are there:", df["grid"].nunique())
    print("Most laps in a race:", df.groupby("raceId")["laps"].max().max())


def where_position_columns_differ(df):
    # Num of rows where three columns differ
    different_rows = df[
        (df["positionText"] != df["position"])
        | (df["position"] != df["positionOrder"].astype(str))
        | (df["positionText"] != df["positionOrder"].astype(str))
    ]
    print("Num of different rows:", len(different_rows))

    print(different_rows[["positionText", "position", "positionOrder"]].head(20))


def plot_laps_per_race(df):
    # How many laps are there in each race and plot the distribution of laps per race

    laps = df.groupby("raceId")["laps"].max()

    print("Number of unique races with fewer than 30 laps:", (laps < 30).sum())

    laps_count = laps.value_counts().sort_index()

    plt.figure(figsize=(10, 6))
    bars = plt.bar(laps_count.index, laps_count.values, edgecolor="black")

    plt.bar_label(bars, padding=3)

    plt.xlabel("Number of Laps")
    plt.ylabel("Number of Races")
    plt.title("Distribution of Laps per Race")
    plt.savefig(outputs_dir / "laps_per_race.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()


def plot_gps_per_year(df):
    # How many Grand Prix were held in each year
    gps_count = df.groupby("year")["raceId"].nunique()

    plt.figure(figsize=(14, 6))
    bars = plt.bar(gps_count.index, gps_count.values, edgecolor="black")

    plt.bar_label(bars, padding=3)

    plt.xlabel("Year")
    plt.ylabel("Number of Grand Prix")
    plt.title("Number of Grand Prix per Year")

    plt.xticks(gps_count.index, rotation=90)

    plt.tight_layout()
    plt.savefig(outputs_dir / "gps_per_year.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()


def max_speed_per_gp(df):
    # Find the maximum speed in each Grand Prix in each year and print the results in a table format
    df["fastestLapSpeed"] = pd.to_numeric(df["fastestLapSpeed"], errors="coerce")
    max_speed_per_gp = (
        df.groupby(["raceId", "year", "name_x"])["fastestLapSpeed"].max().reset_index()
    )

    print(max_speed_per_gp.to_string(index=False))

    return max_speed_per_gp


def plot_status_distribution(df, year):
    # Plot the distribution of status in the dataset within a specific year
    status_year = df[df["year"] == year]["status"]
    status_counts = status_year.value_counts()

    plt.figure(figsize=(10, 6))
    bars = plt.bar(status_counts.index, status_counts.values, edgecolor="black")

    plt.bar_label(bars, padding=3)

    plt.xlabel("Status")
    plt.xticks(fontsize=6)
    plt.ylabel("Number of Results")
    plt.title(f"Distribution of Status in {year}")

    plt.tight_layout()
    plt.savefig(
        outputs_dir / "status_distribution_2012.png", dpi=300, bbox_inches="tight"
    )
    plt.show()
    plt.close()


def plot_constructors_per_gp(df, year):
    year_df = df[df["year"] == year]

    constructors_count = (
        year_df.groupby(["raceId", "name_x"])["constructorId"]
        .nunique()
        .reset_index(name="number_of_constructors")
    )

    plt.figure(figsize=(14, 6))

    bars = plt.bar(
        constructors_count["name_x"],
        constructors_count["number_of_constructors"],
        edgecolor="black",
    )

    plt.bar_label(bars, padding=3)
    plt.xlabel("Grand Prix")
    plt.ylabel("Number of Constructors")
    plt.title(f"Number of Constructors per Grand Prix - {year}")
    plt.tight_layout()
    plt.savefig(
        outputs_dir / "constructors_per_gp_2012.png", dpi=300, bbox_inches="tight"
    )
    plt.show()
    plt.close()


def different_numbers_for_ricciardo(df):
    ricciardo_df = df[(df["surname"] == "Ricciardo") & (df["forename"] == "Daniel")]
    different_numbers = ricciardo_df["number"].nunique()
    print(f"Different numbers for Ricciardo: {different_numbers}")


if __name__ == "__main__":
    # printing_info(df)
    # where_position_columns_differ(df)
    # plot_gps_per_year(df)
    # plot_laps_per_race(df)
    # max_speed_per_gp(df)

    # plot_status_distribution(df, 2012)  #For example: Plot status distribution for the year 2012

    # plot_constructors_per_gp(df, 2012)  #For example: Plot number of constructors per Grand Prix for the year 2012

    different_numbers_for_ricciardo(df)
