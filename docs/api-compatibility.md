# API Compatibility (Phase 1)

| API | Path | Status |
|-----|------|--------|
| Table API | `/api/now/table/{table}` | Supported |
| Attachment API | `/api/now/attachment` | Supported |
| CMDB Instance API | `/api/now/cmdb/instance/{class}` | Supported |
| Service Catalog API | `/api/sn_sc/servicecatalog` | Minimal stubs |
| OAuth | `/oauth_token.do` | Supported |
| Basic Auth | `Authorization: Basic` | Supported |
| API Key | `x-sn-apikey` header | Supported |

## Supported Tables

`incident`, `problem`, `problem_task`, `change_request`, `change_task`, `cmdb_ci`, `sys_user`, `sys_user_group`, `sys_user_grmember`, `sc_request`, `sc_task`, `cmdb_rel_type`, `cmdb_rel_ci`, `std_change_producer_version`, `sys_attachment`, `record_access_grant`, `sys_comment`, `sys_role`, `sys_group_role`

Subclass table URLs such as `cmdb_ci_server` or `cmdb_ci_linux_server` resolve to the physical `cmdb_ci` table with class-aware filtering. See [CMDB class hierarchy](cmdb-class-hierarchy.md).

## CMDB schema API

| Endpoint | Description |
|----------|-------------|
| `GET /api/now/schema/cmdb/classes` | Class tree |
| `GET /api/now/schema/cmdb/{class}` | Merged field definitions for a registered class |

## Query Limitations

`sysparm_query` supports field equality, `!=`, `LIKE`, `IN`, `NOTIN`, `ISEMPTY`, `ISNOTEMPTY`, the comparison operators `>`, `>=`, `<`, `<=`, `^` (AND), `^OR`, and `ORDERBY`/`ORDERBYDESC`. Dot-walking is deferred to Phase 2.

Date/time fields accept `YYYY-MM-DD HH:MM:SS`, ISO-8601, or `javascript:gs.dateGenerate('YYYY-MM-DD','HH:MM:SS')`. All values are interpreted as **UTC** (OpenFlake has no per-user timezone). Other `javascript:` expressions (for example `gs.getUserName()`) are not evaluated.

Records returned by `/api/now/table/*` format date/time fields as `YYYY-MM-DD HH:MM:SS` in UTC, matching ServiceNow.

## Audit fields

`sys_created_by` and `sys_updated_by` store the creator/updater **username** (for example `admin`), matching ServiceNow. Filter with encoded queries such as `sysparm_query=sys_created_by=admin`.

## Deferred (Phase 2)

- Problem scoped state API (`/api/x_rhtpp_ansible/problem/...`)
- TinyURL API
- mTLS authentication

## See also

- [CMDB class hierarchy](cmdb-class-hierarchy.md) — class inheritance, field validation, unregistered classes
- [Ansible integration](ansible-integration.md) — collection setup and examples
- [RBAC](rbac.md) — permissions for Table API and UI API
