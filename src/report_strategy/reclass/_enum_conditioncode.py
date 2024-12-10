"""
Service Code categories for ammunition.
Will return proper catagorization based off provide condition code or any
known aliases.

Created on 4 Dec 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from enum import Enum, StrEnum

# alias to align back to base condition code as value
ALIASES = {
    "B-Issue w/ Qual": "B-Restricted",
    "B-Restrict MC": "B-Restricted",
    "B-Training": "B-Restricted",
}

# overarching categories for each condition code
class ConditionCategory(StrEnum):
    SERVICEABLE: str = "Serviceable"
    UNSERVICEABLE: str = "Unserviceable"
    INSPECTION: str = "Inspection"
    MAINTENANCE: str = "Maintenance"

class ConditionCode(Enum):

    # individual condition codes
    A: str = "A-Issuable"
    B: str = "B-Restricted"
    C: str = "C-Priority Issue"
    D: str = "D-Test/Modif."
    E: str = "E-Limited Restoration"
    F: str = "F-Repairable"
    G: str = "G-Incmplt"
    H: str = "H-Condemned"
    J: str = "J-In Stock"
    L: str = "L-Litigation"
    M: str = "M-In Work"
    N: str = "N-Emergency"
    P: str = "P-Reclamation"
    V: str = "V-Waste"
    
    # sets containing alignment to condition code type
    SERVICEABLE: set = {"A-Issuable", "B-Restricted", "C-Priority Issue", 
        "D-Test/Modif.", "N-Emergency"}
    UNSERVICEABLE: set = {"H-Condemned", "P-Reclamation", "V-Waste"}
    INSPECTION: set = {"J-In Stock", "L-Litigation"}
    MAINTENANCE: set = {"M-In Work", "E-Limited Restoration", "F-Repairable", 
        "G-Incmplt"}

    @classmethod
    def _fromAlias(cls, alias: str) -> ConditionCode:
        """ Resolve an alias or result to primary name of the condition code.

        :param alias: Alias aligning to condition code
        :type alias: str
        :raises ValueError: No value within class Enum for alias.
        :return: specific base code enum from str including aliases.
        :rtype: ConditionCode
        """        
        value = ALIASES.get(alias, alias)  # Fallback to alias as name
        try:
            return cls(value)  # Convert to Enum using its value
        except ValueError:
            raise ValueError("Improper condition code supplied.")

    @classmethod
    def getCategory(cls, code: str) -> str:
        """Category of condition code as saved in sets

        :param code: code to retrieve category from enum.
        :type code: str
        :raises ValueError: No code available or no category for code.
        :return: Determined category type for the condition code.
        :rtype: str
        """
        resolved = cls._fromAlias(code).value
        if resolved in cls.SERVICEABLE.value:
            return ConditionCategory.SERVICEABLE.value
        elif resolved in cls.UNSERVICEABLE.value:
            return ConditionCategory.UNSERVICEABLE.value
        elif resolved in cls.INSPECTION.value:
            return ConditionCategory.INSPECTION.value
        elif resolved in cls.MAINTENANCE.value:
            return ConditionCategory.MAINTENANCE.value
        else: 
            raise ValueError("Improper condition code supplied.")