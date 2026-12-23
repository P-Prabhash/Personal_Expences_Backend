import re

class EntityExtractor:
    @staticmethod
    def extract_month_and_year(text: str) -> tuple[int | None, int | None]:
        text_lower = text.lower()
        months = {
            'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3,
            'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7,
            'august': 8, 'aug': 8, 'september': 9, 'sep': 9, 'october': 10, 'oct': 10,
            'november': 11, 'nov': 11, 'december': 12, 'dec': 12
        }
        found_m = None
        for name, num in months.items():
            if name in text_lower:
                found_m = num
                break

        years = re.findall(r'\b(20\d{2})\b', text)
        found_y = int(years[0]) if years else None

        return found_m, found_y
