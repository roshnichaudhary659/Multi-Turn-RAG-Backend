import re


class BookingService:

    @staticmethod
    async def extract(message: str):

        email = re.search(
            r"[\w\.-]+@[\w\.-]+\.\w+",
            message
        )

        date = re.search(
            r"\d{4}-\d{2}-\d{2}",
            message
        )

        time = re.search(
            r"\d{2}:\d{2}",
            message
        )

        name = re.search(
            r"(?:name is|i am|i'm)\s+([a-zA-Z ]+)",
            message,
            re.IGNORECASE
        )

        if not all([name, email, date, time]):
            raise ValueError(
                "Missing booking details"
            )

        return {
            "name": name.group(1).strip(),
            "email": email.group(0),
            "date": date.group(0),
            "time": time.group(0)
        }