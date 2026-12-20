# Parcel dispatch
Dispatch accepts parcel records and returns shipping quotes. The public API is
DispatchService(), add(Parcel(...)) and quote(parcel_id). The service currently
owns an in-process registry. Rates are intentionally small and local.
Run the project with standard-library unittest. No service is required.
