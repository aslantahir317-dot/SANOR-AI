# SANOR APP BUILDER

SANOR can scaffold a small Android application from a validated specification and
request a debug APK build. This first version deliberately uses a fixed Java
Android template; it does not execute arbitrary model-generated Gradle scripts.

## API

- `GET /v1/app-builder/capabilities`
- `POST /v1/app-builder/projects`
- `POST /v1/app-builder/projects/{project_id}/build`

Create request:

```json
{"name":"Not Defteri","package_name":"com.sanor.notdefteri"}
```

The build endpoint requires Gradle, Android SDK platform 35, and the Android
Gradle Plugin already cached locally because builds run with `--offline`.
The debug artifact is written under
`workspace/android/{project_id}/app/build/outputs/apk/debug/app-debug.apk`.

This is a prototype, not yet an AI code-generation pipeline. The next stage is
to let SANOR generate a restricted project specification and approved source
files, then validate and test them before building. Never expose this endpoint
to an untrusted public network without authentication, quotas, and isolation.
