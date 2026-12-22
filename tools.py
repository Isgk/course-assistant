from datetime import date

def get_today() -> str:
    """ Use this function to get today's date in format YYYY-MM-DD
        Use it when you need to calculate or complete (for example, when the year is missing)
        users date or deadline """

    str_date = date.today().isoformat()
    return str_date


if __name__ == "__main__":
    print(get_today())