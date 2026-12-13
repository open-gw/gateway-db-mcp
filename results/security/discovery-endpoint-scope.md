# Discovery endpoint scope

Observed by `DiscoveryEndpointScopeTest` against `SidecarServer`
and the H2 fixture (MySQL mode). Allowlist: `orders`, `products`, `customers`.
`employees` exists, holds one row (`name` = `hidden`), and is not allowlisted.
`customers` was created in the test so the allowlist names three physical tables.

The Apigee callout was not executed. `DBMCPCallout` maps
`TableNotAllowedException` to HTTP 403 with code `TABLE_NOT_ALLOWED`.
That mapping is source, not a recorded response.

## GET /tables/employees/schema

- Status: 404
- Body: `{"error":{"code":"TABLE_NOT_ALLOWED","message":"Access to table 'employees' is not permitted"}}`
- `error.code`: `TABLE_NOT_ALLOWED`
- Body contains row value `hidden`: false

## GET /tables/employees/rows

- Status: 404
- Body: `{"error":{"code":"TABLE_NOT_ALLOWED","message":"Access to table 'employees' is not permitted"}}`
- `error.code`: `TABLE_NOT_ALLOWED`
- Body contains row value `hidden`: false

## Controls

- `GET /tables` status 200, tables: customers, orders, products.
- `GET /tables/orders/schema` status 200 (allowlisted table still returns a schema).
- `POST /query` with `SELECT name FROM employees` status 200. The body contains the row value `hidden`.

## What this says about §2.2.2

Neither discovery endpoint returned a row or a column from `employees`.
This run is not a second confidentiality path. The sidecar rejects the
table with 404 `TABLE_NOT_ALLOWED`. §2.2.2 says non-allowlisted tables are
invisible at `getTables()` and that the allowlist is not enforced on
`POST /query`. It does not mention these two routes. The data property
holds for them. The status code is part of the observation and is not in
that section.

`POST /query` did return the `employees` row. That matches the gap
§2.2.2 already states. It is not an additional path beyond that sentence.
