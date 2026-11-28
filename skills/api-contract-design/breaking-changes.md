# Breaking-change check

A change is breaking if an existing, correctly written consumer can fail after it.

| Change | Breaking? |
|---|---|
| Add an optional request field | No |
| Add a response field | No, if consumers ignore unknown fields (state this in the contract) |
| Add a new operation or event type | No |
| Add an enumeration value | No, only if the contract says enumerations are extensible; otherwise yes |
| Add a required request field | Yes |
| Make an optional request field required | Yes |
| Remove or rename a field, operation, or event | Yes |
| Change a field's type or format | Yes |
| Change the meaning of a field or status code | Yes, even when the shape is unchanged |
| Tighten validation (shorter maximum, narrower range) | Yes |
| Change a default value | Yes |
| Change error codes or the error envelope | Yes |
| Change pagination style or ordering guarantees | Yes |
| Change authentication or required scopes | Yes |
| Change an event's key, partitioning, or ordering guarantee | Yes |

For each breaking change, record: affected consumers, migration path, deprecation dates, and who signed off.
