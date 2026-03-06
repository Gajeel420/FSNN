"""Evaluates ending conditions and selects the correct ending."""

from src.settings import ENDING_A, ENDING_B, ENDING_C, ENDING_D, ENDING_E, ENDING_F


class EndingManager:
    def evaluate(self, trust_score, rebel_score, items_found_count,
                 liberation_chosen, power_out_on_night5):
        """Determine which ending to show. Priority: E > C > D > A > B > F"""

        # Ending E: The Collector (found all 5 items, any path)
        if items_found_count >= 5:
            return ENDING_E

        # Ending C: The Liberator (rebel >= 3, items >= 3, chose "Free Them")
        if rebel_score >= 3 and items_found_count >= 3 and liberation_chosen:
            return ENDING_C

        # Ending D: Power Out (power died on Night 5)
        if power_out_on_night5:
            return ENDING_D

        # Ending A: The Good Employee (trust >= 4)
        if trust_score >= 4:
            return ENDING_A

        # Ending B: The Whistleblower (rebel >= 4, items < 3)
        if rebel_score >= 4 and items_found_count < 3:
            return ENDING_B

        # Default: based on higher score
        if trust_score >= rebel_score:
            return ENDING_A
        else:
            return ENDING_B
