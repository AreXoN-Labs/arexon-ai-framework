# Architecture
Parcel is an immutable data record. DispatchService owns quote calculation and
currently stores records in a per-instance dict. Storage and calculation may be
separated, but quote callers must keep their current interface.
