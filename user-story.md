# User Story

- **As a** customer accounts administrator,
- **I want** to create, view, update, and delete customer account records,
- **So that** I can keep customer contact and account-status information accurate.

## Acceptance criteria

- Account records contain a name and email address, and may include a phone
  number and disabled status.
- Account creation and updates validate submitted data.
- Clients can list accounts and retrieve an account by ID.
- Missing accounts return `404`; duplicate email addresses return `409`.
