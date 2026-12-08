from scipy.stats import entropy
from urllib.parse import quote
import markdownFunctions
import pandas as pd
import json
import os

if __name__ == "__main__":

    currentDirectory = os.path.dirname(os.path.abspath(__file__))
    awardsDirectory = os.path.join(currentDirectory, "awards")
    docsFolder = os.path.join(currentDirectory, "docs")

    os.makedirs(awardsDirectory, exist_ok=True)
    os.makedirs(docsFolder, exist_ok=True)

    premade = markdownFunctions.loadMarkdownParts()
    mainREADME = premade["main"]

    files = os.listdir(awardsDirectory)
    files.sort()

    for file in files:
        completePath = os.path.join(awardsDirectory, file)

        # Remove .json
        file = file[: -len(".json")]

        # The file with the winners info
        with open(completePath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Read the CSV from the Google Sheets URL
        guesses = pd.read_csv(f"{data["url"]}export?format=csv")

        # Change the columns that have newline
        guesses.columns = [col.split("\n")[0] for col in guesses.columns]

        # Change Marca temporal to datetime
        guesses["Marca temporal"] = pd.to_datetime(
            guesses["Marca temporal"], dayfirst=True
        )

        # Create dataframe with winners
        winners = pd.DataFrame(data["awards"], index=[0])

        # Create a category dataframe
        categories = winners.melt(var_name="Award", value_name="Winner")
        categories["CorrectCount"] = categories.apply(
            lambda row: (guesses[row["Award"]] == row["Winner"]).sum(), axis=1
        )
        categories["PercentageCorrect"] = categories["CorrectCount"] / len(guesses)
        categories["Entropy"] = categories.apply(
            lambda row: entropy(guesses[row["Award"]].value_counts(normalize=True)),
            axis=1,
        )

        # Get the amount that each Nombre guessed correctly
        guesses["Correct"] = guesses[winners.columns].eq(winners.iloc[0]).sum(axis=1)

        # Get the ponderated score for each participant
        categories["Ponderation"] = 1 - (categories["CorrectCount"] - 1).clip(
            lower=0
        ) / len(guesses)
        guesses["CorrectPonderated"] = (
            guesses[winners.columns]
            .eq(winners.iloc[0])
            .dot(categories.set_index("Award")["Ponderation"])
            * 10
            / categories["Ponderation"].sum()
        )

        # Load the different premade Markdown parts
        mainMarkdown = [premade["beginning"].replace("{award}", file)]

        # Sort and show the Correct for each participant
        guesses = guesses.sort_values(
            by=["Correct", "Marca temporal", "Nombre"], ascending=False
        )
        mainMarkdown.append(premade["guesses"])
        mainMarkdown.append(
            markdownFunctions.markdownTable(
                {
                    "Participant": guesses["Nombre"].tolist(),
                    "Correct Guesses": [
                        f"{x} / {len(winners.columns)}"
                        for x in guesses["Correct"].tolist()
                    ],
                    "Ponderated Score": [
                        f"{x:.2f}" for x in guesses["CorrectPonderated"].tolist()
                    ],
                }
            )
        )

        # Sort and show the PercentageCorrect for each category
        groupedCorrect = (
            categories.groupby("PercentageCorrect")["Award"].apply(list).reset_index()
        )
        groupedCorrect = groupedCorrect.sort_values(
            by="PercentageCorrect", ascending=True
        )
        mainMarkdown.append(premade["questionDifficulty"])
        mainMarkdown.append(
            markdownFunctions.markdownTable(
                {
                    "Category": [
                        " ".join([f"`{x}`" for x in cats])
                        for cats in groupedCorrect["Award"].tolist()
                    ],
                    "Percentage Correct": [
                        f"{x:.2%}" for x in groupedCorrect["PercentageCorrect"].tolist()
                    ],
                }
            )
        )

        # Sort and show the Entropy for each category
        groupedEntropy = (
            categories.groupby("Entropy")["Award"].apply(list).reset_index()
        )
        groupedEntropy = groupedEntropy.sort_values(by="Entropy", ascending=False)
        mainMarkdown.append(premade["controversial"])
        mainMarkdown.append(
            markdownFunctions.markdownTable(
                {
                    "Category": [
                        " ".join([f"`{x}`" for x in cats])
                        for cats in groupedEntropy["Award"].tolist()
                    ],
                    "Entropy": [f"{x:.4f}" for x in groupedEntropy["Entropy"].tolist()],
                }
            )
        )

        # Save the Markdown to a file
        with open(os.path.join(docsFolder, f"{file}.md"), "w") as f:
            f.write("\n".join(mainMarkdown))

        url = f"./docs/{quote(file)}.md"
        mainREADME += f"\n- ### [{file}]({url})\n"

    # Save the main README
    with open(os.path.join(currentDirectory, "README.md"), "w") as f:
        f.write(mainREADME)
