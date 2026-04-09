import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

SPREADSHEET_ID = "1rVVBnMD8Okbl1H27d6SSMLADOGaZyfoIhXkYyizRTuQ"

SHEET_CONFIG = {
    "Jordan": {
        "names_range": "'Jordy's Rankings'!A2:A300",
        "ratings_range": "'Jordy's Rankings'!G2:G300",
    },
    "Lauren": {
        "names_range": "'Duncan Ratings'!A2:A300",
        "ratings_range": "'Duncan Ratings'!B2:B300",
    },
    "Carrie": {
        "names_range": "'Davis Rankings'!A1:A300",
        "ratings_range": "'Davis Rankings'!E1:E300",
    },
    "Adriana": {
        "names_range": "'Adriana Ratings'!A2:A300",
        "ratings_range": "'Adriana Ratings'!B2:B300",
    },
    "Katie": {
        "names_range": "'Katie Ratings'!A2:A300",
        "ratings_range": "'Katie Ratings'!B2:B300",
    },
    "Steph": {
        "names_range": "'Stephanie Ratings'!A2:A300",
        "ratings_range": "'Stephanie Ratings'!B2:B300",
    }
}


def main():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        service = build("sheets", "v4", credentials=creds)

        sheet = service.spreadsheets()

        ratings = {}

        for sheet_range in SHEET_CONFIG.values():
            names_range = sheet_range["names_range"]
            ratings_range = sheet_range["ratings_range"]

            names_result = (
                sheet.values()
                .get(spreadsheetId=SPREADSHEET_ID, range=names_range)
                .execute()
            )
            name_values = names_result.get("values", [])

            ratings_result = (
                sheet.values()
                .get(spreadsheetId=SPREADSHEET_ID, range=ratings_range)
                .execute()
            )
            rating_values = ratings_result.get("values", [])

            if not name_values or not rating_values:
                continue

            assert len(name_values) == len(rating_values)

            for i in range(len(name_values)):
                if not name_values[i] or not rating_values[i]:
                    continue
                name = name_values[i][0].strip()
                rating = rating_values[i][0]
                if rating is not None and str(rating).strip() not in ["", "N/A", "0", "?"]:
                    if name not in ratings:
                        ratings[name] = []
                    ratings[name].append(float(rating))

        ratings = dict(sorted(ratings.items()))
        final_ratings = {}
        for name in ratings:
            final_ratings[name] = {
                "average": sum(ratings[name]) / len(ratings[name]),
                "ratings": ratings[name],
            }
        
            print(name)
            print("  Ratings: ", end="")
            print(", ".join(str(r) for r in final_ratings[name]["ratings"]), end="")
            print(" Count: {}".format(len(final_ratings[name]["ratings"])))
            print("  Average: {:.2f}".format(final_ratings[name]["average"]))
    except HttpError as err:
        print(err)


if __name__ == "__main__":
    main()
