# SANOR CONTROL CENTER

The backend publishes an integration catalog at `GET /v1/control/integrations`.
Actual device operations belong to the SANOR Android companion app.

Android access is permission-based:
- use the system file picker for files selected by the user;
- request runtime permissions only when a feature needs them;
- use explicit intents and Android Sharesheet for app-to-app actions;
- show the action and obtain confirmation before changing or sharing data.

Android does not provide ordinary apps with unrestricted access to every other
app's private data or controls. SANOR must not attempt to bypass that boundary.
