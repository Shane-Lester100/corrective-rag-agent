from pydantic import BaseModel

class VideoGame(BaseModel):
    Platform: str
    Name: str
    YearOfRelease: int
    Description: str
    Genre: str
    Publisher: str
    Score: float
    ID: str