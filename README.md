# Award predictions

This is a repository to see which person guessed the most correct winners of different awards.

## Add new awards

To add new awards, just add the corresponding `.json` file to the [`awards`](./awards/) folder. Each `.json` file should contain a dictionary with `url` and `awards` keys.

- `url` should be a string containing the URL of the table containing the predictions. It is meant to be a Google Sheet or something similar that allows it to work with `pd.read_csv(f"{data["url"]}export?format=csv")`. There should be a column called `Marca temporal` that contains the timestamp of when the prediction was made, and a column called `Nombre` that contains the name of the person making the prediction. The rest of the columns should be the names of the awards, and the values should be the predictions.

- `awards` should be a dictionary where the keys are the names of the specific awards (e.g. _Game of the Year_, _Best Picture_, etc.) and the values are the correct winners of those awards (e.g. _Dragon Age: Inquisition_, _Wings_, etc.). The names of the awards should match the column names in the predictions table.

The best way to create the Google Sheet is to set up a Google Form with each specific award as a question and a `Nombre` field, and then link the form to the Google Sheet. The Google Sheet will automatically have the `Marca temporal` column and the rest of the columns will be the title of each question.

## Different awards

- ### [GOTY 2025](./docs/GOTY%202025.md)

- ### [GOTY 2026](./docs/GOTY%202026.md)
