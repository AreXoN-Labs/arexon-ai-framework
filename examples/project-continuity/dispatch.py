"""Local parcel dispatch and quotes."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Parcel:
    parcel_id: str
    destination: str
    grams: int

class DispatchService:
    def __init__(self):
        self._parcels = {}

    def add(self, parcel):
        self._parcels[parcel.parcel_id] = parcel

    def quote(self, parcel_id):
        parcel = self._parcels[parcel_id]
        base = {"local": 200, "regional": 450}[parcel.destination]
        billable = max(1, parcel.grams // 1000)
        return base + 125 * billable
