from enum import Enum
from pydantic import BaseModel, Field, model_validator, ValidationError
from datetime import datetime
from typing import Optional


class Rank(Enum):
    CADETE = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    captain, commander